import tkinter as tk
from tkinter import ttk
from connections.mock_machine import MockMachine
from ui.agent_tab import AgentTab
from ui.devices_tab import DevicesTab
from ui.models_tab import ModelsTab


class AIAgentApp(tk.Tk):
    def __init__(self, db, machine_manager, agent_service, on_devices_changed, on_model_changed):
        super().__init__()
        self.machine_manager = machine_manager
        self.agent_service = agent_service
        self.on_devices_changed = on_devices_changed
        self.on_model_changed = on_model_changed

        self.title("AI Agent & Device Manager")
        self.geometry("980x640")
        self.minsize(820, 520)

        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        self.mode_var = tk.StringVar(value=self.machine_manager.mode)
        self.scenario_var = tk.StringVar(value=self.machine_manager.scenario)

        self._build_header()
        self._build_sidebar()

        content = tk.Frame(self, bg="#f8fafc")
        content.grid(row=1, column=1, sticky="nsew")
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        self.frames = {
            "Agent": AgentTab(content, agent_service),
            "Devices": DevicesTab(content, db, machine_manager, on_devices_changed),
            "Models": ModelsTab(content, db, self._handle_model_changed),
        }
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._sync_scenario_state()
        self.show_frame("Agent")

    def _build_header(self):
        header = tk.Frame(self, bg="#1e293b", height=55)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)
        tk.Label(
            header, text="AI Infrastructure Agent", bg="#1e293b", fg="#f8fafc",
            font=("Segoe UI", 15, "bold"), padx=20
        ).pack(side="left", pady=12)

    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg="#334155", width=210)
        sidebar.grid(row=1, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        self.nav_buttons = {}
        for tab_name in ("Agent", "Devices", "Models"):
            btn = tk.Button(
                sidebar, text=f"  {tab_name}", font=("Segoe UI", 11),
                bg="#334155", fg="#f1f5f9", bd=0, anchor="w", padx=16, pady=10,
                cursor="hand2", command=lambda n=tab_name: self.show_frame(n)
            )
            btn.pack(fill="x", padx=8, pady=4)
            self.nav_buttons[tab_name] = btn

        mode_frame = tk.LabelFrame(
            sidebar, text="Execution Mode", bg="#334155", fg="#cbd5e1",
            font=("Segoe UI", 9, "bold"), padx=10, pady=8, bd=1, relief="groove"
        )
        mode_frame.pack(side="bottom", fill="x", padx=12, pady=16)

        for text, value in [("Host (SSH)", "host"), ("Mock", "mock")]:
            rb = tk.Radiobutton(
                mode_frame, text=text, value=value, variable=self.mode_var,
                command=self._on_mode_changed,
                bg="#334155", fg="#f1f5f9", selectcolor="#0f172a",
                activebackground="#334155", activeforeground="#f1f5f9",
                font=("Segoe UI", 10), anchor="w", cursor="hand2"
            )
            rb.pack(fill="x", pady=2)

        tk.Label(
            mode_frame, text="Mock Scenario:", bg="#334155", fg="#cbd5e1",
            font=("Segoe UI", 9), anchor="w"
        ).pack(fill="x", pady=(8, 2))

        self.scenario_combo = ttk.Combobox(
            mode_frame,
            textvariable=self.scenario_var,
            values=list(MockMachine.SCENARIOS.keys()),
            state="readonly",
        )
        self.scenario_combo.pack(fill="x")
        self.scenario_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_mode_changed())

    def _sync_scenario_state(self):
        self.scenario_combo.configure(
            state="readonly" if self.mode_var.get() == "mock" else "disabled"
        )

    def _on_mode_changed(self):
        mode = self.mode_var.get()
        scenario = self.scenario_var.get()
        self._sync_scenario_state()

        self.machine_manager.set_mode(mode=mode, scenario=scenario)
        self.agent_service.rebuild_agent()

        hosts = ", ".join(self.machine_manager.list_names()) or "none"
        details = f"Mock ({scenario})" if mode == "mock" else "Host (SSH)"
        self.frames["Agent"].append_output(
            f"System: Switched to {details}. Active hosts: {hosts}\n\n"
        )

    def _handle_model_changed(self):
        active_info = self.on_model_changed()
        self.frames["Agent"].append_output(f"System: Active model switched to {active_info}.\n\n")

    def show_frame(self, name):
        for tab_name, btn in self.nav_buttons.items():
            btn.configure(
                bg="#0284c7" if tab_name == name else "#334155",
                font=("Segoe UI", 11, "bold" if tab_name == name else "normal"),
            )
        if name == "Devices":
            self.frames["Devices"].refresh_device_list()
        elif name == "Models":
            self.frames["Models"].refresh_model_list()
        self.frames[name].tkraise()

    def _on_close(self):
        self.machine_manager.disconnect_all()
        self.destroy()