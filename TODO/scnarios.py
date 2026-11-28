
scenarios = {
    "normal_configs": {
        "host-a": {
            "interfaces": {
                "enp0s8": {
                    "state": "UP",
                    "ip": "192.168.1.10",
                    "prefix": 24,
                    "mac": "08:00:27:AA:AA:01",
                }
            },
            "routes": [
                {
                    "destination": "192.168.1.0/24",
                    "interface": "enp0s8",
                }
            ],
            "neighbors": [],
        },

        "host-b": {
            "interfaces": {
                "enp0s8": {
                    "state": "UP",
                    "ip": "192.168.1.20",
                    "prefix": 24,
                    "mac": "08:00:27:BB:BB:01",
                }
            },
            "routes": [
                {
                    "destination": "192.168.1.0/24",
                    "interface": "enp0s8",
                }
            ],
            "neighbors": [],
        },
    },

    "interface_down": {
        "host-a": {
            "interfaces": {
                "enp0s8": {
                    "state": "DOWN",
                    "ip": "192.168.1.10",
                    "prefix": 24,
                    "mac": "08:00:27:AA:AA:01",
                }
            },
            "routes": [],
            "neighbors": [],
        },

        "host-b": {
            "interfaces": {
                "enp0s8": {
                    "state": "UP",
                    "ip": "192.168.1.20",
                    "prefix": 24,
                    "mac": "08:00:27:BB:BB:01",
                }
            },
            "routes": [
                {
                    "destination": "192.168.1.0/24",
                    "interface": "enp0s8",
                }
            ],
            "neighbors": [],
        },
    },

    "misconfigured_ip": {
        "host-a": {
            "interfaces": {
                "enp0s8": {
                    "state": "UP",
                    "ip": "192.168.1.10",
                    "prefix": 24,
                    "mac": "08:00:27:AA:AA:01",
                }
            },
            "routes": [
                {
                    "destination": "192.168.1.0/24",
                    "interface": "enp0s8",
                }
            ],
            "neighbors": [],
        },

        "host-b": {
            "interfaces": {
                "enp0s8": {
                    "state": "UP",
                    "ip": "192.168.2.20",
                    "prefix": 24,
                    "mac": "08:00:27:BB:BB:01",
                }
            },
            "routes": [
                {
                    "destination": "192.168.2.0/24",
                    "interface": "enp0s8",
                }
            ],
            "neighbors": [],
        },
    },
}
