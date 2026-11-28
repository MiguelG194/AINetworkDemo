from connections.base_machine import BaseMachine
from connections.mock_machine import MockMachine
from connections.vm_config import VMConfig


class MachineFactory:
    def __init__(self, ssh_cls):
        """
        Args:
            ssh_cls: Your SSH class from connections/ssh_machine.py (inherits BaseMachine).
        """
        self.ssh_cls = ssh_cls

    def create(
        self,
        mode: str,
        config: VMConfig | None = None,
        host_name: str | None = None,
        scenario: str = "normal",
    ) -> BaseMachine:
        if mode == "mock":
            target_name = host_name or (config.name if config else None)
            if not target_name:
                raise ValueError("host_name or VMConfig is required in mock mode.")
            return MockMachine(host_name=target_name, scenario=scenario)

        if mode == "host":
            if config is None:
                raise ValueError("VMConfig is required in host mode.")
            return self.ssh_cls(config.host, config.username, config.password)

        raise ValueError(f"Unsupported mode: {mode}")


class MachineManager:
    def __init__(self, db, factory: MachineFactory, mode: str = "host", scenario: str = "normal"):
        self.db = db
        self.factory = factory
        self.mode = mode
        self.scenario = scenario
        self._machines: dict[str, BaseMachine] = {}
        self.reload()

    def set_mode(self, mode: str, scenario: str | None = None) -> None:
        self.mode = mode
        if scenario is not None:
            self.scenario = scenario
        self.reload()

    def reload(self) -> None:
        self.disconnect_all()

        if self.mode == "mock":
            host_names = MockMachine.SCENARIOS[self.scenario].keys()
            self._machines = {
                name: self.factory.create(mode="mock", host_name=name, scenario=self.scenario)
                for name in host_names
            }
        else:
            configs = self.db.get_vm_configs()
            self._machines = {
                name: self.factory.create(mode="host", config=config)
                for name, config in configs.items()
            }

    def get(self, host_name: str) -> BaseMachine | None:
        return self._machines.get(host_name)

    def list_names(self) -> list[str]:
        return list(self._machines.keys())

    def test_connection(self, host_name: str) -> str:
        config = self.db.get_vm_config(host_name)
        if config is None:
            raise ValueError(f"Device '{host_name}' not found in database.")

        machine = self.factory.create(mode="host", config=config)
        try:
            machine.connect()
            result = machine.execute_command("hostname")
            return result.get("output", "").strip() or "Connected successfully."
        finally:
            machine.disconnect()

    def disconnect_all(self) -> None:
        for machine in self._machines.values():
            try:
                machine.disconnect()
            except Exception:
                pass
        self._machines.clear()