import json

from logger import Logger
logger = Logger("TC-Config")

def load() -> dict:
    try:
        with open("config.json") as f:
            return json.load(f)
    except Exception as e:
        logger.error("Could not load config: %s", str(e), exc_info=True)
        return {}
    
def dump(obj) -> None:
    try:
        with open("config.json", "w") as f:
            return json.dump(obj, f, indent=4)
    except Exception as e:
        logger.error("Could not dump config: %s", str(e), exc_info=True)
    finally:
        return None