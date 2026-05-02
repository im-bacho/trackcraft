from dataclasses import dataclass, field
from mcstatus import JavaServer, BedrockServer
from typing import Union

from logger import Logger
logger = Logger("TC-Server")

@dataclass
class Players:
    online: int = 0
    limit: int = 20

@dataclass
class Server:
    players: Players = field(default_factory=Players)
    latency: float = 0

@dataclass
class Error:
    name: str
    more: str

def lookJava(ip: str) -> Union[Server, Error]:
    try:
        st = JavaServer.lookup(ip).status()
        return Server(Players(st.players.online, st.players.max), round(st.latency, 2))
    except Exception as e:
        logger.error(str(e), exc_info=True)
        return Error(type(e).__name__, str(e))
    
def lookBedrock(ip: str) -> Union[Server, Error]:
    try:
        st = BedrockServer.lookup(ip).status()
        return Server(Players(st.players.online, st.players.max), round(st.latency, 2))
    except Exception as e:
        logger.error(str(e), exc_info=True)
        return Error(type(e).__name__, str(e))