from dataclasses import dataclass


@dataclass
class VMConfig:
    name: str
    host: str
    username: str
    password: str