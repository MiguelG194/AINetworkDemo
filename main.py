from agent.agent_service import AgentService
from connections.machine_manager import MachineFactory, MachineManager
from connections.ssh_machine import SSHMachine
from database.db_manager import DatabaseManager
from ui.app import AIAgentApp


def main():
    db = DatabaseManager("devices.db")
    factory = MachineFactory(ssh_cls=SSHMachine)
    machine_manager = MachineManager(db=db, factory=factory, mode="host", scenario="normal")
    agent_service = AgentService(machine_manager)

    def on_devices_changed():
        machine_manager.reload()
        agent_service.rebuild_agent()

    app = AIAgentApp(
        db=db,
        machine_manager=machine_manager,
        agent_service=agent_service,
        on_devices_changed=on_devices_changed,
    )
    app.mainloop()


if __name__ == "__main__":
    main()