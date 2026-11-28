import sqlite3
import threading
import tkinter as tk
from tkinter import ttk, messagebox


class DevicesTab(ttk.Frame):
    def __init__(self, parent, db, machine_manager, on_devices_changed):
        super().__init__(parent, padding=20)
        self.db = db
        self.machine_manager = machine_manager
        self.on_devices_changed = on_devices_changed

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ttk.Label(self, text="Configured Devices", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        tree_frame = ttk.Frame(self)
        tree_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        columns = ("id", "name", "username", "host")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="browse")
        for col, text, width in [
            ("id", "ID", 50),
            ("name", "Friendly Name", 180),
            ("username", "Username", 150),
            ("host", "IP / Host", 150),
        ]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center" if col == "id" else "w")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        action_frame = ttk.Frame(self)
        action_frame.grid(row=2, column=0, sticky="w", pady=(0, 20))
        ttk.Button(action_frame, text="Test SSH Connection", command=self.test_selected_ssh).pack(
            side="left", padx=(0, 10)
        )
        ttk.Button(action_frame, text="Delete Selected", command=self.delete_selected_device).pack(
            side="left"
        )

        form_frame = ttk.LabelFrame(self, text="Add New Device", padding=15)
        form_frame.grid(row=3, column=0, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)
        form_frame.grid_columnconfigure(3, weight=1)

        ttk.Label(form_frame, text="Friendly Name:").grid(row=0, column=0, sticky="w", pady=5, padx=(0, 8))
        self.name_entry = ttk.Entry(form_frame)
        self.name_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(0, 15))

        ttk.Label(form_frame, text="IP / Host:").grid(row=0, column=2, sticky="w", pady=5, padx=(0, 8))
        self.host_entry = ttk.Entry(form_frame)
        self.host_entry.grid(row=0, column=3, sticky="ew", pady=5)

        ttk.Label(form_frame, text="Username:").grid(row=1, column=0, sticky="w", pady=5, padx=(0, 8))
        self.user_entry = ttk.Entry(form_frame)
        self.user_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(0, 15))

        ttk.Label(form_frame, text="Password:").grid(row=1, column=2, sticky="w", pady=5, padx=(0, 8))
        self.pass_entry = ttk.Entry(form_frame, show="*")
        self.pass_entry.grid(row=1, column=3, sticky="ew", pady=5)

        ttk.Button(form_frame, text="Add Device", command=self.add_device).grid(
            row=2, column=3, sticky="e", pady=(10, 0)
        )

        self.refresh_device_list()

    def refresh_device_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for dev_id, name, host, user, _ in self.db.get_all_devices():
            self.tree.insert("", tk.END, values=(dev_id, name, user, host))

    def add_device(self):
        name = self.name_entry.get().strip()
        host = self.host_entry.get().strip()
        user = self.user_entry.get().strip()
        password = self.pass_entry.get()

        if not all([name, host, user, password]):
            messagebox.showwarning("Missing Information", "Please fill in all fields.")
            return

        try:
            self.db.add_device(name, host, user, password)
            for entry in (self.name_entry, self.host_entry, self.user_entry, self.pass_entry):
                entry.delete(0, tk.END)
            self.refresh_device_list()
            self.on_devices_changed()
            messagebox.showinfo("Success", f"Device '{name}' added.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate Name", f"A device named '{name}' already exists.")

    def delete_selected_device(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to delete.")
            return
        device_id, name = self.tree.item(selected[0], "values")[:2]
        if messagebox.askyesno("Confirm Delete", f"Delete device '{name}'?"):
            self.db.delete_device(int(device_id))
            self.refresh_device_list()
            self.on_devices_changed()

    def test_selected_ssh(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to test.")
            return
        name = self.tree.item(selected[0], "values")[1]

        def _test():
            try:
                msg = self.machine_manager.test_connection(name)
                self.after(0, lambda: messagebox.showinfo("SSH Success", f"[{name}]\n{msg}"))
            except Exception as e:
                self.after(0, lambda err=e: messagebox.showerror("SSH Failed", f"[{name}] {err}"))

        threading.Thread(target=_test, daemon=True).start()