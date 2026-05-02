import discord
import datetime

AUTHOR = discord.EmbedAuthor(name="Powered by trackCraft", url="https://github.com/im-bacho/trackCraft", icon_url="https://cdn.discordapp.com/emojis/1494019239634407464.png")

def createField(name: str, value: str, inline: bool | None = False):
    return discord.EmbedField(name, value, inline)

def _buildEmbed(color: discord.Colour, title: str, description: str | None = None, fields: list[discord.EmbedField] | None = None, image: discord.EmbedMedia | None = None, 
                thumbnail: discord.EmbedMedia | None = None, timestamp: datetime.datetime | None = None, footer: discord.EmbedFooter | None = None) -> discord.Embed:
    return discord.Embed(color=color, title=title, description=description, timestamp=timestamp,fields=fields,
                         author=AUTHOR, footer=footer, image=image, thumbnail=thumbnail)

def okEmbed(description: str | None = None, fields: list[discord.EmbedField] | None = None, image: discord.EmbedMedia | None = None, thumbnail: discord.EmbedMedia | None = None, **kwargs) -> discord.Embed:
    return _buildEmbed(color=discord.Colour.brand_green(),
                       title="Success",
                       description=description,
                       fields=fields,
                       image=image,
                       thumbnail=thumbnail,
                       **kwargs)

def neutralEmbed(description: str | None = None, fields: list[discord.EmbedField] | None = None, image: discord.EmbedMedia | None = None, thumbnail: discord.EmbedMedia | None = None, **kwargs) -> discord.Embed:
    return _buildEmbed(color=discord.Colour.blurple(),
                       title="Waiting...",
                       description=description,
                       fields=fields,
                       image=image,
                       thumbnail=thumbnail,
                       **kwargs)

def errorEmbed(description: str | None = None, fields: list[discord.EmbedField] | None = None, image: discord.EmbedMedia | None = None, thumbnail: discord.EmbedMedia | None = None, **kwargs) -> discord.Embed:
    return _buildEmbed(color=discord.Colour.brand_red(),
                       title="An error occured.",
                       description=description,
                       fields=fields,
                       image=image,
                       thumbnail=thumbnail,
                       **kwargs)