# trackcraft
Discord bot for tracking your Minecraft servers ping and player count

This bot was made for a specific server, but if you want, you can use it and/or modify it however you want :)


# Step 1. Environment and configuration

### 1.1. .env

Create an .env file with a TOKEN field and set it to your bot token
Optionally, set an OWNERID field to your (or someone elses) Discord ID if you will use permission check through an ID and not through Administrator permission

### 1.2. config.json

Create a config.json file and paste this:
```json
{
    "IP": {
        "bedrock": "your bedrock ip",
        "java": "your java"
    }
}
```

You can leave either blank, as-is or set it to anything other than your server's IP, but make sure you apply it in main.py.
For example, if your Java server doesn't have GeyserMC and an dedicated IP for it, leave the bedrock field as-is or empty and
set 'checkBedrock' field in main.py to False.

# Step 2. Installation

Run these two commands in a terminal:
```batch
python3 -m venv venv :: or 'py -m venv venv'
cd venv\Scripts\
activate
cd ..\..
python3 -m pip install -r requirements.txt
```

This will install the required dependencies

# Step 3. Profit

Run the bot using this:
```py
python3 main.py # or py main.py
```