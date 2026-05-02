import discord
import os
import sqlite3
from datetime import datetime, UTC
from discord.ext import tasks, commands

import config
import embed
import serv

from dotenv import load_dotenv
load_dotenv()

from logger import Logger
logger = Logger("TC-Core")

database = sqlite3.connect("bot.db", check_same_thread=False)

bot = discord.Bot()

group = bot.create_group("pts")

def serverembed(st:str, ip: str, players: int, maxPlayers: int, ping: float):
    return embed._buildEmbed(discord.Colour.brand_green(), f"{st} Server Status", f"IP: {ip}", fields=[
        embed.createField("Players", str(players), True),  embed.createField("Max players", str(maxPlayers), True),
        embed.createField("Latency", f"{'🟢' if ping < 0.5 else '🟡' if ping < 1 else '🔴'} {ping} ms",True),
        embed.createField("Checked at", f"<t:{round(datetime.now(UTC).timestamp())}:R>")
    ])

checkJava, checkBedrock = True, True
maintenance, maintenanceTime = True, "Daily at 5:00 AM UTC"

def checkServerEmbeds(javaip: str, bedrockip: str):
    embeds = []
    if checkJava:
        java = serv.lookJava(javaip)
        javaPlayers, javaPing, javaError = None, 0, None
        if isinstance(java, serv.Server):
            javaPlayers = java.players
            javaPing = java.latency
        elif isinstance(java, serv.Error):
            javaError = java.name
            logger.error(java.more)
        else:
            logger.warning(f"serv.lookJava() returned something unexpected: {java}")
            javaError = "Unknown"

        embeds.append(embed.errorEmbed(f"Could not get Java server status: {javaError}") if javaError else serverembed("Java", javaip, javaPlayers.online, javaPlayers.limit, javaPing)) # type: ignore

    if checkBedrock:
        bedrock = serv.lookBedrock(bedrockip)
        bedrockPlayers, bedrockPing, bedrockError = None, 0, None
        if isinstance(bedrock, serv.Server):
            bedrockPlayers = bedrock.players
            bedrockPing = bedrock.latency
        elif isinstance(bedrock, serv.Error):
            bedrockError = bedrock.name
            logger.error(bedrock.more)
        else:
            logger.warning(f"serv.lookBedrock() returned something unexpected: {java}")
            bedrockError = "Unknown"

        embeds.append(embed.errorEmbed(f"Could not get Bedrock server status: {bedrockError}") if bedrockError else serverembed("Bedrock", bedrockip, bedrockPlayers.online, bedrockPlayers.limit, bedrockPing)) # type: ignore

    if maintenance:
        embeds.append(embed._buildEmbed(discord.Colour.blurple(), "Maintenance", maintenanceTime))

    return embeds

def makecheckserver():
    @tasks.loop(seconds=60)
    async def checkServer(guildid: int, channelid: int, messageid: int):
        cfg = config.load()

        guild = await bot.fetch_guild(guildid)
        if not guild:
            logger.error("could not get guild ID %d", guildid)
            return

        channel = await guild.fetch_channel(channelid)
        if not channel or not isinstance(channel, discord.TextChannel):
            logger.error("could not get channel ID %d in guild ID %d", channelid, guildid)
            return

        embeds = checkServerEmbeds(cfg["IP"]["java"], cfg["IP"]["bedrock"])
        try:
            message = await channel.fetch_message(messageid)
            await message.edit(embeds=embeds)
        except discord.NotFound:
            logger.warning("did not find message %d, creating a new message", exc_info=True)
            try:
                message = await channel.send(embeds=embeds)
                cursor = database.cursor()
                cursor.execute("UPDATE guilds SET messageId = ? WHERE guildId = ?", (message.id, guildid,))
                cursor.close()
                database.commit()
            except discord.Forbidden:
                logger.error("the bot doesnt have enough permissions to send messages in the channel", exc_info=True)
            except:
                logger.error("an unknown error occured", exc_info=True)
        except discord.Forbidden:
            logger.error("the bot doesnt have enough permissions to fetch the message", exc_info=True)
        except:
            logger.error("an unknown error occured", exc_info=True)

    return checkServer

# Method = 0 -> check by ID
# Method = 1 -> check by admin perms
method = 0
def check(member: discord.Member | discord.User):
    if method == 0:
        return member.id != os.environ.get("OWNERID")
    if method == 1:
        if not hasattr(member, "guild_permissions"):
            logger.warning("Member ID %d does not have the guild_permissions attribute, cant check him using method 1")
            return False
        
        return member.guild_permissions.administrator # type: ignore

    logger.warning("unknown perm check method")
    return False

global guildtasks
guildtasks: dict[int, tasks.Loop] = {}

@bot.event
async def on_ready():
    global guildtasks
    logger.info("creating table in the database")
    cursor = database.cursor()

    cursor.execute("""CREATE TABLE IF NOT EXISTS guilds (
                    guildId INTEGER,
                    channelId INTEGER,
                    messageId INTEGER
                   )""")

    try:
        logger.info("fetching all guilds")
        guilds = cursor.execute("SELECT * FROM guilds").fetchall()
        for guild in guilds:
            guildId, channelId, messageId = guild
            logger.debug("start loop for guild ID %d in channel ID %d messageId: %d", guildId, channelId, messageId)

            task = makecheckserver()
            await task.start(guildId, channelId, messageId)
            guildtasks[guildId] = task
    except:
        logger.error("an error occured while trying to fetch all guilds", exc_info=True)

    logger.info(f"{bot.user} is up!")
    database.commit()
    cursor.close()

@bot.event
async def on_application_command_error(ctx: discord.ApplicationContext, error: discord.DiscordException):
    if not ctx.command:
        return await ctx.respond("Command object not in context", ephemeral=True)

    if isinstance(error, commands.CommandOnCooldown):
        return await ctx.respond(f"Cooldown: {error.retry_after:.2f}s.", ephemeral=True)
    
    logger.error(f"Error in command {ctx.command.name}: {error}", exc_info=True)

    if not ctx.interaction.response.is_done():
        await ctx.respond(embed.errorEmbed("An unexpected error occured :(", fields=[embed.createField("Command name", ctx.command.name), embed.createField("Error", type(error).__name__)]), ephemeral=True)

@group.command(description="Link the bot to a channel where the status will be sent")
async def link(ctx: discord.ApplicationContext, channel: discord.TextChannel):
    await ctx.defer()

    if not ctx.guild_id:
        await ctx.followup.send("This command cant be used in a non-guild environment.", ephemeral=True)
        return

    if not check(ctx.user):
        await ctx.followup.send("You dont have enough permissions to use this command.", ephemeral=True)
        return

    if ctx.guild_id in guildtasks:
        await ctx.followup.send("Guild already has a server stat checker linked. Unlink your guild first.", ephemeral=True)
        return

    perms = channel.permissions_for(channel.guild.me)
    if not perms.send_messages:
        await ctx.followup.send(embed=embed.errorEmbed("I don't have enough permissions.", fields=[
            embed.createField("Channel", f"<#{channel.id}>"),
            embed.createField("Permission required", f"Send Messages"),
        ]), ephemeral=True)
        return

    try:
        cfg = config.load()
        embeds = checkServerEmbeds(cfg["IP"]["java"], cfg["IP"]["bedrock"])
        message = await channel.send(embeds=embeds)

        cursor = database.cursor()
        cursor.execute("INSERT OR IGNORE INTO guilds(guildId, channelId, messageId) VALUES(?,?,?)", (ctx.guild_id, channel.id, message.id,))
        cursor.close()
        database.commit()

        task = makecheckserver()
        await task.start(ctx.guild_id, channel.id, message.id)
        guildtasks[ctx.guild_id] = task
    except Exception as e:
        logger.error("an unknown error occured", exc_info=True)
        raise e

@group.command(description="Unlink the server stat checker from this guild")
async def unlink(ctx: discord.ApplicationContext):
    await ctx.defer()

    if not ctx.guild_id:
        await ctx.followup.send("This command cant be used in a non-guild environment.", ephemeral=True)
        return

    if not check(ctx.user):
        await ctx.followup.send("You dont have enough permissions to use this command.", ephemeral=True)
        return

    if not ctx.guild_id in guildtasks:
        await ctx.followup.send("Guild doesnt have a server stat checker linked. ", ephemeral=True)
        return

    cursor = database.cursor()
    cursor.execute("DELETE FROM guilds WHERE guildId=?", (ctx.guild_id,))
    cursor.close()
    database.commit()

    await ctx.followup.send(embed=embed.okEmbed("Server stat checker unlinked"), ephemeral=True)
    
bot.run(os.getenv("TOKEN"))