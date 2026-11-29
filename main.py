from agent.agent_service import AgentService
from agent.model_config import create_model
from connections.machine_manager import MachineFactory, MachineManager
from connections.ssh_machine import SSHMachine
from database.db_manager import DatabaseManager
from ui.app import AIAgentApp


def build_active_model(db: DatabaseManager):
    active = db.get_active_model()
    if not active:
        return create_model(), "Default Ollama (ollama_chat/qwen2.5-coder:3b)"

    model = create_model(
        model_id=active["model_id"],
        api_base=active["api_base"] or None,
    )
    return model, f"{active['name']} ({active['model_id']})"


def main():
    db = DatabaseManager("devices.db")
    factory = MachineFactory(ssh_cls=SSHMachine)
    machine_manager = MachineManager(db=db, factory=factory, mode="host", scenario="normal")

    startup_warning = None
    try:
        initial_model, initial_label = build_active_model(db)
    except Exception as exc:
        # Don't crash UI startup if e.g. saved model is Gemini and GEMINI_API_KEY isn't set yet
        initial_model = create_model()
        initial_label = "Default Ollama (fallback)"
        startup_warning = f"Warning: Saved active model failed to load ({exc}). Using default Ollama."

    agent_service = AgentService(machine_manager, model=initial_model)

    def on_devices_changed():
        machine_manager.reload()
        agent_service.rebuild_agent()

    def on_model_changed() -> str:
        new_model, label = build_active_model(db)
        agent_service.set_model(new_model)
        return label

    app = AIAgentApp(
        db=db,
        machine_manager=machine_manager,
        agent_service=agent_service,
        on_devices_changed=on_devices_changed,
        on_model_changed=on_model_changed,
    )

    if startup_warning:
        app.frames["Agent"].append_output(f"{startup_warning}\n\n")
    else:
        app.frames["Agent"].append_output(f"System: Active model: {initial_label}\n\n")

    app.mainloop()


if __name__ == "__main__":
    main()