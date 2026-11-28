import threading
import tkinter as tk
from tkinter import ttk, scrolledtext


class AgentTab(ttk.Frame):
    def __init__(self, parent, agent_service):
        super().__init__(parent, padding=20)
        self.agent_service = agent_service

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ttk.Label(self, text="AI Agent Workspace", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        self.output_box = scrolledtext.ScrolledText(
            self, wrap=tk.WORD, font=("Consolas", 10), state="disabled", bg="#ffffff"
        )
        self.output_box.grid(row=1, column=0, sticky="nsew", pady=(0, 15))

        prompt_frame = ttk.Frame(self)
        prompt_frame.grid(row=2, column=0, sticky="ew")
        prompt_frame.grid_columnconfigure(0, weight=1)

        self.prompt_entry = ttk.Entry(prompt_frame, font=("Segoe UI", 11))
        self.prompt_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10), ipady=5)
        self.prompt_entry.bind("<Return>", lambda event: self.send_prompt())

        self.send_btn = ttk.Button(prompt_frame, text="Send Prompt", command=self.send_prompt)
        self.send_btn.grid(row=0, column=1, ipady=4, ipadx=10)

        self.append_output("System: Agent ready. Configure devices in the Devices tab, then ask a question.\n\n")

    def append_output(self, text: str):
        self.output_box.configure(state="normal")
        self.output_box.insert(tk.END, text)
        self.output_box.see(tk.END)
        self.output_box.configure(state="disabled")

    def send_prompt(self):
        prompt = self.prompt_entry.get().strip()
        if not prompt:
            return

        self.prompt_entry.delete(0, tk.END)
        self.append_output(f"You: {prompt}\n")
        self.send_btn.configure(state="disabled")

        threading.Thread(target=self._worker, args=(prompt,), daemon=True).start()

    def _worker(self, prompt: str):
        try:
            answer = self.agent_service.run_prompt(prompt)
            self.after(0, lambda: self.append_output(f"Agent: {answer}\n\n"))
        except Exception as e:
            self.after(0, lambda err=e: self.append_output(f"Error: {err}\n\n"))
        finally:
            self.after(0, lambda: self.send_btn.configure(state="normal"))