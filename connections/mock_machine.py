import ipaddress
import json
from connections.base_machine import BaseMachine


class MockMachine(BaseMachine):

    SCENARIOS = {
        "normal": {
            "host-a": {
                "ifname": "enp0s8",
                "mtu": 1500,
                "operstate": "UP",
                "address": "08:00:27:AA:AA:01",
                "ip": "192.168.1.10",
                "prefix": 24,
            },
            "host-b": {
                "ifname": "enp0s8",
                "mtu": 1500,
                "operstate": "UP",
                "address": "08:00:27:AA:AA:02",
                "ip": "192.168.1.11",
                "prefix": 24,
            },
        },
        "interfaces_down": {
            "host-a": {
                "ifname": "enp0s8",
                "mtu": 1500,
                "operstate": "DOWN",
                "address": "08:00:27:AA:AA:01",
                "ip": "192.168.1.10",
                "prefix": 24,
            },
            "host-b": {
                "ifname": "enp0s8",
                "mtu": 1500,
                "operstate": "DOWN",
                "address": "08:00:27:AA:AA:02",
                "ip": "192.168.1.11",
                "prefix": 24,
            },
        },
        "different_subnets": {
            "host-a": {
                "ifname": "enp0s8",
                "mtu": 1500,
                "operstate": "UP",
                "address": "08:00:27:AA:AA:01",
                "ip": "192.168.1.10",
                "prefix": 24,
            },
            "host-b": {
                "ifname": "enp0s8",
                "mtu": 1500,
                "operstate": "UP",
                "address": "08:00:27:AA:AA:02",
                "ip": "192.168.2.11",
                "prefix": 24,
            },
        },
    }

    def __init__(self, host_name: str, scenario: str = "normal"):
        self.host_name = host_name
        self.connected = True

        if scenario not in self.SCENARIOS:
            raise ValueError(f"Unknown scenario: {scenario}")

        if host_name not in self.SCENARIOS[scenario]:
            raise ValueError(f"Unknown host: {host_name}")

        self.config = self.SCENARIOS[scenario][host_name]

        self.links = [
            {
                "ifname": self.config["ifname"],
                "mtu": self.config["mtu"],
                "operstate": self.config["operstate"],
                "address": self.config["address"],
            }
        ]

        self.interfaces = [
            {
                **self.links[0],
                "addr_info": [
                    {
                        "family": "inet",
                        "local": self.config["ip"],
                        "prefixlen": self.config["prefix"],
                    }
                ],
            }
        ]

    def connect(self):
        self.connected = True

    def disconnect(self):
        self.connected = False

    def execute_command(self, command: str) -> dict:
        if not self.connected:
            self.connect()

        if command == "ip -j link show":
            return {"output": json.dumps(self.links), "error": "", "exit_code": 0}

        if command == "ip -j addr show":
            return {"output": json.dumps(self.interfaces), "error": "", "exit_code": 0}

        if command == "ip -j -4 route show":
            if self.config["operstate"] != "UP":
                return {"output": "[]", "error": "", "exit_code": 0}
            source = ipaddress.IPv4Interface(f'{self.config["ip"]}/{self.config["prefix"]}')
            routes = [
                {
                    "dst": str(source.network),
                    "dev": self.config["ifname"],
                    "protocol": "kernel",
                    "scope": "link",
                    "prefsrc": self.config["ip"],
                }
            ]
            return {"output": json.dumps(routes), "error": "", "exit_code": 0}

        if command == "ip -j -4 neigh show":
            return {"output": "[]", "error": "", "exit_code": 0}

        if command.startswith("ping -4"):
            if self.config["operstate"] != "UP":
                return {
                    "output": "3 packets transmitted, 0 received, 100% packet loss",
                    "error": "",
                    "exit_code": 1,
                }

            source = ipaddress.IPv4Interface(f'{self.config["ip"]}/{self.config["prefix"]}')
            destination = command.split()[-1]
            destination_ip = ipaddress.IPv4Address(destination)

            if destination_ip not in source.network:
                return {
                    "output": "3 packets transmitted, 0 received, 100% packet loss",
                    "error": "",
                    "exit_code": 1,
                }

            return {
                "output": f"PING {destination}: 3 packets transmitted, 3 received, 0% packet loss",
                "error": "",
                "exit_code": 0,
            }

        return {
            "output": "",
            "error": f"Unsupported command: {command}",
            "exit_code": 1,
        }