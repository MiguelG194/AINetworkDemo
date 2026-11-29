import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class ModelsTab(ttk.Frame):
    def __init__(self, parent, db, on_model_changed):
        super().__init__(parent, padding=20)
        self.db = db
        self.on_model_changed = on_model_changed

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ttk.Label(self, text="Configured AI Models", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        # Table
        tree_frame = ttk.Frame(self)
        tree_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("id", "active", "name", "provider", "model_id", "api_base")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        for col, text, width in [
            ("id", "ID", 45),
            ("active", "Status", 80),
            ("name", "Friendly Name", 170),
            ("provider", "Provider", 80),
            ("model_id", "Model ID", 190),
            ("api_base", "API Base", 170),
        ]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center" if col in ("id", "active", "provider") else "w")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        # Actions
        action_frame = ttk.Frame(self)
        action_frame.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        ttk.Button(action_frame, text="Set Active Model", command=self.activate_selected_model).pack(
            side="left", padx=(0, 10)
        )
        ttk.Button(action_frame, text="Delete Selected", command=self.delete_selected_model).pack(
            side="left"
        )

        self.key_status_label = ttk.Label(action_frame, text="")
        self.key_status_label.pack(side="right")

        # Add Model Form
        form_frame = ttk.LabelFrame(self, text="Add New Model", padding=15)
        form_frame.grid(row=3, column=0, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)
        form_frame.grid_columnconfigure(3, weight=1)

        ttk.Label(form_frame, text="Friendly Name:").grid(row=0, column=0, sticky="w", pady=5, padx=(0, 8))
        self.name_entry = ttk.Entry(form_frame)
        self.name_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(0, 15))

        ttk.Label(form_frame, text="Provider:").grid(row=0, column=2, sticky="w", pady=5, padx=(0, 8))
        self.provider_var = tk.StringVar(value="ollama")
        provider_box = ttk.Frame(form_frame)
        provider_box.grid(row=0, column=3, sticky="w", pady=5)
        ttk.Radiobutton(
            provider_box, text="Ollama (Local)", value="ollama",
            variable=self.provider_var, command=self._on_provider_toggle
        ).pack(side="left", padx=(0, 12))
        ttk.Radiobutton(
            provider_box, text="Gemini (API Key Env)", value="gemini",
            variable=self.provider_var, command=self._on_provider_toggle
        ).pack(side="left")

        ttk.Label(form_frame, text="Model ID:").grid(row=1, column=0, sticky="w", pady=5, padx=(0, 8))
        self.model_id_entry = ttk.Entry(form_frame)
        self.model_id_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(0, 15))

        ttk.Label(form_frame, text="API Base (Ollama):").grid(row=1, column=2, sticky="w", pady=5, padx=(0, 8))
        self.api_base_entry = ttk.Entry(form_frame)
        self.api_base_entry.insert(0, "http://localhost:11434")
        self.api_base_entry.grid(row=1, column=3, sticky="ew", pady=5)

        self.make_active_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            form_frame, text="Set as active immediately", variable=self.make_active_var
        ).grid(row=2, column=1, sticky="w", pady=(10, 0))

        ttk.Button(form_frame, text="Add Model", command=self.add_model).grid(
            row=2, column=3, sticky="e", pady=(10, 0)
        )

        self._on_provider_toggle()
        self.refresh_model_list()

    def _on_provider_toggle(self):
        provider = self.provider_var.get()
        if provider == "ollama":
            self.api_base_entry.configure(state="normal")
            if not self.api_base_entry.get().strip():
                self.api_base_entry.insert(0, "http://localhost:11434")
        else:
            self.api_base_entry.delete(0, tk.END)
            self.api_base_entry.configure(state="disabled")

    def _refresh_env_status(self):
        has_key = bool(os.getenv("GEMINI_API_KEY"))
        status_text = "GEMINI_API_KEY: Set" if has_key else "GEMINI_API_KEY: Not set"
        self.key_status_label.configure(text=status_text)

    def refresh_model_list(self):
        self._refresh_env_status()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for mod_id, name, provider, model_id, api_base, is_active in self.db.get_all_models():
            status = "Active" if is_active else ""
            self.tree.insert("", tk.END, values=(mod_id, status, name, provider, model_id, api_base or "-"))

    def _normalize_model_id(self, provider: str, raw_model_id: str) -> str:
        if provider == "ollama" and not raw_model_id.startswith("ollama"):
            return f"ollama_chat/{raw_model_id}"
        if provider == "gemini" and not raw_model_id.startswith("gemini/"):
            return f"gemini/{raw_model_id}"
        return raw_model_id

    def add_model(self):
        name = self.name_entry.get().strip()
        provider = self.provider_var.get()
        raw_model_id = self.model_id_entry.get().strip()
        api_base = self.api_base_entry.get().strip() if provider == "ollama" else ""
        make_active = self.make_active_var.get()

        if not name or not raw_model_id:
            messagebox.showwarning("Missing Information", "Please enter a Friendly Name and Model ID.")
            return

        model_id = self._normalize_model_id(provider, raw_model_id)
        prev_active = self.db.get_active_model()

        try:
            new_id = self.db.add_model(name, provider, model_id, api_base, make_active=make_active)
            if make_active:
                try:
                    self.on_model_changed()
                except Exception as exc:
                    if prev_active:
                        self.db.set_active_model(prev_active["id"])
                    self.db.delete_model(new_id)
                    messagebox.showerror("Activation Failed", str(exc))
                    return

            self.name_entry.delete(0, tk.END)
            self.model_id_entry.delete(0, tk.END)
            self.refresh_model_list()
            messagebox.showinfo("Success", f"Model '{name}' saved ({model_id}).")
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Name", f"A model named '{name}' already exists.")

    def activate_selected_model(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a model to activate.")
            return

        model_db_id, _, name = self.tree.item(selected[0], "values")[:3]
        prev_active = self.db.get_active_model()

        self.db.set_active_model(int(model_db_id))
        try:
            self.on_model_changed()
            self.refresh_model_list()
            messagebox.showinfo("Active Model Updated", f"Now using '{name}'.")
        except Exception as exc:
            if prev_active:
                self.db.set_active_model(prev_active["id"])
            self.refresh_model_list()
            messagebox.showerror("Cannot Activate Model", str(exc))

    def delete_selected_model(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a model to delete.")
            return

        if len(self.db.get_all_models()) <= 1:
            messagebox.showwarning("Cannot Delete", "You must keep at least one configured model.")
            return

        model_db_id, status, name = self.tree.item(selected[0], "values")[:3]
        if messagebox.askyesno("Confirm Delete", f"Delete model '{name}'?"):
            self.db.delete_model(int(model_db_id))
            if status == "Active":
                try:
                    self.on_model_changed()
                except Exception as exc:
                    messagebox.showwarning("Fallback Model Warning", str(exc))
            self.refresh_model_list()