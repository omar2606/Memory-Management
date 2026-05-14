from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from memory_core import MemoryManager, Process, Segment


class MemoryAllocatorApp(tk.Tk):
    """Modern desktop GUI for the memory segmentation simulator."""

    def __init__(self) -> None:
        super().__init__()

        self.title("Segmented Memory Manager")
        self.geometry("1180x760")
        self.minsize(980, 640)

        self.manager: MemoryManager | None = None
        self.segment_rows: list[tuple[ttk.Entry, ttk.Entry, ttk.Button]] = []

        self._configure_style()
        self._build_menu()
        self._build_layout()
        self._set_status("Configure total memory and holes to begin.")

    def _configure_style(self) -> None:
        self.colors = {
            "bg": "#f5f7fb",
            "panel": "#ffffff",
            "text": "#172033",
            "muted": "#64748b",
            "border": "#d8dee9",
            "primary": "#2563eb",
            "primary_dark": "#1d4ed8",
            "success": "#16a34a",
            "warning": "#f59e0b",
            "danger": "#dc2626",
            "hole": "#f8fafc",
            "segment": "#dbeafe",
        }

        self.configure(bg=self.colors["bg"])

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background=self.colors["bg"], foreground=self.colors["text"])
        style.configure("TFrame", background=self.colors["bg"])
        style.configure("Panel.TFrame", background=self.colors["panel"], relief="flat")
        style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["text"])
        style.configure("Panel.TLabel", background=self.colors["panel"], foreground=self.colors["text"])
        style.configure("Muted.TLabel", background=self.colors["panel"], foreground=self.colors["muted"])
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 18), background=self.colors["bg"])
        style.configure("Section.TLabel", font=("Segoe UI Semibold", 12), background=self.colors["panel"])
        style.configure("Metric.TLabel", font=("Segoe UI Semibold", 16), background=self.colors["panel"])
        style.configure("TButton", padding=(12, 8), borderwidth=0)
        style.configure("Primary.TButton", background=self.colors["primary"], foreground="#ffffff")
        style.map("Primary.TButton", background=[("active", self.colors["primary_dark"])])
        style.configure("Danger.TButton", background=self.colors["danger"], foreground="#ffffff")
        style.configure("Treeview", rowheight=28, fieldbackground="#ffffff", background="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 10), background="#edf2f7")
        style.configure("TEntry", padding=6)
        style.configure("TRadiobutton", background=self.colors["panel"])
        style.configure("TCombobox", padding=6)

    def _build_menu(self) -> None:
        menu_bar = tk.Menu(self)
        operations_menu = tk.Menu(menu_bar, tearoff=False)
        operations_menu.add_command(label="Add Process", command=self._open_add_process_dialog)
        operations_menu.add_command(label="Deallocate Process", command=self._open_deallocate_process_dialog)
        operations_menu.add_separator()
        operations_menu.add_command(label="Exit", command=self.destroy)
        menu_bar.add_cascade(label="Operations", menu=operations_menu)
        self.configure(menu=menu_bar)

    def _build_layout(self) -> None:
        header = ttk.Frame(self, padding=(24, 18, 24, 10))
        header.pack(fill="x")
        ttk.Label(header, text="Segmented Memory Manager", style="Title.TLabel").pack(side="left")
        ttk.Button(header, text="Add Process", style="Primary.TButton", command=self._open_add_process_dialog).pack(
            side="left", padx=(18, 0)
        )
        ttk.Button(header, text="Deallocate Process", style="Danger.TButton", command=self._open_deallocate_process_dialog).pack(
            side="left", padx=(8, 0)
        )
        self.status_label = ttk.Label(header, text="", foreground=self.colors["muted"])
        self.status_label.pack(side="right")

        root = ttk.Frame(self, padding=(24, 8, 24, 20))
        root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=0, minsize=360)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(root, style="Panel.TFrame", padding=18)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        sidebar.columnconfigure(0, weight=1)

        workspace = ttk.Frame(root)
        workspace.grid(row=0, column=1, sticky="nsew")
        workspace.columnconfigure(0, weight=1)
        workspace.rowconfigure(1, weight=1)

        self._build_setup_panel(sidebar)
        self._build_process_panel(sidebar)
        self._build_deallocation_panel(sidebar)
        self._build_metrics(workspace)
        self._build_tabs(workspace)

    def _build_setup_panel(self, parent: ttk.Frame) -> None:
        setup = ttk.Frame(parent, style="Panel.TFrame")
        setup.grid(row=0, column=0, sticky="ew")
        setup.columnconfigure(1, weight=1)

        ttk.Label(setup, text="Memory Setup", style="Section.TLabel").grid(row=0, column=0, columnspan=3, sticky="w")
        ttk.Label(setup, text="Total memory", style="Panel.TLabel").grid(row=1, column=0, sticky="w", pady=(14, 6))
        self.total_memory_var = tk.StringVar(value="1024")
        ttk.Entry(setup, textvariable=self.total_memory_var).grid(row=1, column=1, columnspan=2, sticky="ew", pady=(14, 6))

        ttk.Label(setup, text="Initial holes", style="Panel.TLabel").grid(row=2, column=0, sticky="w", pady=(10, 6))
        self.hole_start_var = tk.StringVar()
        self.hole_size_var = tk.StringVar()
        ttk.Entry(setup, textvariable=self.hole_start_var, width=10).grid(row=2, column=1, sticky="ew", padx=(0, 6), pady=(10, 6))
        ttk.Entry(setup, textvariable=self.hole_size_var, width=10).grid(row=2, column=2, sticky="ew", pady=(10, 6))
        ttk.Label(setup, text="Start", style="Muted.TLabel").grid(row=3, column=1, sticky="w")
        ttk.Label(setup, text="Size", style="Muted.TLabel").grid(row=3, column=2, sticky="w")

        ttk.Button(setup, text="Add Hole", command=self._add_initial_hole).grid(row=4, column=0, columnspan=3, sticky="ew", pady=(10, 4))
        ttk.Button(setup, text="Start / Reset Simulation", style="Primary.TButton", command=self._initialize_manager).grid(
            row=5, column=0, columnspan=3, sticky="ew", pady=(6, 4)
        )

        self.pending_holes = ttk.Treeview(setup, columns=("start", "size"), show="headings", height=4)
        self.pending_holes.heading("start", text="Start")
        self.pending_holes.heading("size", text="Size")
        self.pending_holes.column("start", width=90, anchor="center")
        self.pending_holes.column("size", width=90, anchor="center")
        self.pending_holes.grid(row=6, column=0, columnspan=3, sticky="ew", pady=(10, 0))
        self.pending_holes.bind("<Delete>", lambda _event: self._remove_selected_pending_hole())
        ttk.Button(setup, text="Remove Selected Hole", command=self._remove_selected_pending_hole).grid(
            row=7, column=0, columnspan=3, sticky="ew", pady=(8, 16)
        )

    def _build_process_panel(self, parent: ttk.Frame) -> None:
        process_panel = ttk.Frame(parent, style="Panel.TFrame")
        process_panel.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        process_panel.columnconfigure(0, weight=1)
        process_panel.columnconfigure(1, weight=1)

        ttk.Label(process_panel, text="Add Process", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(process_panel, text="Process name", style="Panel.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", pady=(14, 6))
        self.process_name_var = tk.StringVar()
        ttk.Entry(process_panel, textvariable=self.process_name_var).grid(row=2, column=0, columnspan=2, sticky="ew")

        self.method_var = tk.StringVar(value="First Fit")
        method_row = ttk.Frame(process_panel, style="Panel.TFrame")
        method_row.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 8))
        ttk.Radiobutton(method_row, text="First Fit", value="First Fit", variable=self.method_var).pack(side="left")
        ttk.Radiobutton(method_row, text="Best Fit", value="Best Fit", variable=self.method_var).pack(side="left", padx=(14, 0))

        self.segments_frame = ttk.Frame(process_panel, style="Panel.TFrame")
        self.segments_frame.grid(row=4, column=0, columnspan=2, sticky="ew")
        self.segments_frame.columnconfigure(0, weight=1)
        self.segments_frame.columnconfigure(1, weight=1)

        segment_actions = ttk.Frame(process_panel, style="Panel.TFrame")
        segment_actions.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 8))
        ttk.Button(segment_actions, text="Add Segment", command=self._add_segment_row).pack(side="left", fill="x", expand=True)
        ttk.Button(segment_actions, text="Clear", command=self._clear_segments).pack(side="left", fill="x", expand=True, padx=(8, 0))

        ttk.Button(process_panel, text="Add Process to Memory", style="Primary.TButton", command=self._allocate_process).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(2, 0)
        )
        self._add_segment_row()

    def _open_add_process_dialog(self) -> None:
        if self.manager is None:
            messagebox.showwarning("Simulation not started", "Start the simulation before adding a process.")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Add Process")
        dialog.geometry("520x520")
        dialog.minsize(460, 420)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg=self.colors["bg"])

        container = ttk.Frame(dialog, style="Panel.TFrame", padding=18)
        container.pack(fill="both", expand=True, padx=16, pady=16)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(4, weight=1)

        ttk.Label(container, text="Add Process", style="Section.TLabel").grid(row=0, column=0, sticky="w")

        fields = ttk.Frame(container, style="Panel.TFrame")
        fields.grid(row=1, column=0, sticky="ew", pady=(14, 8))
        fields.columnconfigure(1, weight=1)

        ttk.Label(fields, text="Process", style="Panel.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 10))
        process_var = tk.StringVar()
        process_entry = ttk.Entry(fields, textvariable=process_var)
        process_entry.grid(row=0, column=1, sticky="ew")

        method_var = tk.StringVar(value=self.method_var.get())
        method_frame = ttk.Frame(container, style="Panel.TFrame")
        method_frame.grid(row=2, column=0, sticky="ew", pady=(4, 8))
        ttk.Radiobutton(method_frame, text="First Fit", value="First Fit", variable=method_var).pack(side="left")
        ttk.Radiobutton(method_frame, text="Best Fit", value="Best Fit", variable=method_var).pack(side="left", padx=(14, 0))

        header = ttk.Frame(container, style="Panel.TFrame")
        header.grid(row=3, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=1)
        ttk.Label(header, text="Segment", style="Muted.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Label(header, text="Size", style="Muted.TLabel").grid(row=0, column=1, sticky="w", padx=(0, 8))

        rows_frame = ttk.Frame(container, style="Panel.TFrame")
        rows_frame.grid(row=4, column=0, sticky="nsew")
        rows_frame.columnconfigure(0, weight=1)
        rows_frame.columnconfigure(1, weight=1)
        dialog_rows: list[tuple[ttk.Entry, ttk.Entry, ttk.Button]] = []

        def repack_dialog_rows() -> None:
            for widget in rows_frame.winfo_children():
                widget.grid_forget()

            for row_index, (name_entry, size_entry, remove_button) in enumerate(dialog_rows):
                name_entry.grid(row=row_index, column=0, sticky="ew", padx=(0, 8), pady=(6, 0))
                size_entry.grid(row=row_index, column=1, sticky="ew", padx=(0, 8), pady=(6, 0))
                remove_button.grid(row=row_index, column=2, sticky="ew", pady=(6, 0))

        def remove_dialog_row(name_entry: ttk.Entry) -> None:
            if len(dialog_rows) == 1:
                messagebox.showinfo("Segment required", "A process must contain at least one segment.", parent=dialog)
                return

            for widgets in dialog_rows:
                if widgets[0] == name_entry:
                    for widget in widgets:
                        widget.destroy()
                    dialog_rows.remove(widgets)
                    repack_dialog_rows()
                    return

        def add_dialog_row(name: str = "", size: str = "") -> None:
            name_entry = ttk.Entry(rows_frame)
            size_entry = ttk.Entry(rows_frame)
            remove_button = ttk.Button(rows_frame, text="Remove", command=lambda: remove_dialog_row(name_entry))
            name_entry.insert(0, name)
            size_entry.insert(0, size)
            dialog_rows.append((name_entry, size_entry, remove_button))
            repack_dialog_rows()

        def load_example() -> None:
            for widgets in dialog_rows:
                for widget in widgets:
                    widget.destroy()
            dialog_rows.clear()
            process_var.set("P1")
            add_dialog_row("Code", "100")
            add_dialog_row("Data", "120")
            add_dialog_row("Stack", "90")

        def allocate_from_dialog() -> None:
            try:
                segments = []
                for name_entry, size_entry, _button in dialog_rows:
                    name = name_entry.get().strip()
                    size = self._read_positive_int(size_entry.get(), f"Size for segment '{name or 'unnamed'}'")
                    segments.append((name, size))

                self._allocate_process_values(process_var.get().strip(), segments, method_var.get())
                dialog.destroy()
            except ValueError as exc:
                messagebox.showerror("Invalid process", str(exc), parent=dialog)

        actions = ttk.Frame(container, style="Panel.TFrame")
        actions.grid(row=5, column=0, sticky="ew", pady=(14, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        actions.columnconfigure(2, weight=1)
        ttk.Button(actions, text="Add Segment", command=add_dialog_row).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(actions, text="Load P1 Example", command=load_example).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        ttk.Button(actions, text="Allocate", style="Primary.TButton", command=allocate_from_dialog).grid(row=0, column=2, sticky="ew")

        add_dialog_row()
        process_entry.focus_set()

    def _build_deallocation_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Panel.TFrame")
        panel.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="Deallocate", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.deallocate_var = tk.StringVar()
        self.process_combo = ttk.Combobox(panel, textvariable=self.deallocate_var, state="readonly", values=[])
        self.process_combo.grid(row=1, column=0, sticky="ew", pady=(12, 8))
        ttk.Button(panel, text="Deallocate Selected Process", style="Danger.TButton", command=self._deallocate_process).grid(
            row=2, column=0, sticky="ew"
        )
        ttk.Button(panel, text="Open Deallocation Dialog", command=self._open_deallocate_process_dialog).grid(
            row=3, column=0, sticky="ew", pady=(8, 0)
        )

    def _open_deallocate_process_dialog(self) -> None:
        if self.manager is None:
            messagebox.showwarning("Simulation not started", "Start the simulation before deallocating a process.")
            return

        process_names = self.manager.process_names()
        if not process_names:
            messagebox.showinfo("No allocated processes", "There are no allocated processes to deallocate.")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Deallocate Process")
        dialog.geometry("460x360")
        dialog.minsize(420, 320)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg=self.colors["bg"])

        container = ttk.Frame(dialog, style="Panel.TFrame", padding=18)
        container.pack(fill="both", expand=True, padx=16, pady=16)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(2, weight=1)

        ttk.Label(container, text="Deallocate Process", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            container,
            text="Select an allocated process. Its segments will be released and adjacent holes will be merged.",
            style="Muted.TLabel",
            wraplength=390,
        ).grid(row=1, column=0, sticky="ew", pady=(8, 12))

        process_tree = ttk.Treeview(container, columns=("process", "segments", "size"), show="headings", height=7)
        process_tree.heading("process", text="Process")
        process_tree.heading("segments", text="Segments")
        process_tree.heading("size", text="Total Size")
        process_tree.column("process", anchor="center", width=120)
        process_tree.column("segments", anchor="center", width=100)
        process_tree.column("size", anchor="center", width=100)
        process_tree.grid(row=2, column=0, sticky="nsew")

        for process in self.manager.allocated_processes:
            segment_count = len(process.segments)
            total_size = sum(segment.size for segment in process.segments)
            process_tree.insert("", "end", iid=process.process_name, values=(process.process_name, segment_count, total_size))

        process_tree.selection_set(process_names[0])
        process_tree.focus(process_names[0])

        def deallocate_selected() -> None:
            selected = process_tree.selection()
            if not selected:
                messagebox.showwarning("No process selected", "Select a process to deallocate.", parent=dialog)
                return

            process_name = selected[0]
            if self._deallocate_process_name(process_name):
                dialog.destroy()

        actions = ttk.Frame(container, style="Panel.TFrame")
        actions.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        ttk.Button(actions, text="Cancel", command=dialog.destroy).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(actions, text="Deallocate", style="Danger.TButton", command=deallocate_selected).grid(row=0, column=1, sticky="ew")

        process_tree.bind("<Double-1>", lambda _event: deallocate_selected())
        process_tree.focus_set()

    def _build_metrics(self, parent: ttk.Frame) -> None:
        metrics = ttk.Frame(parent)
        metrics.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        for column in range(4):
            metrics.columnconfigure(column, weight=1)

        self.metric_vars = {
            "total": tk.StringVar(value="0"),
            "used": tk.StringVar(value="0"),
            "free": tk.StringVar(value="0"),
            "processes": tk.StringVar(value="0"),
        }

        labels = [("Total", "total"), ("Used", "used"), ("Free Holes", "free"), ("Processes", "processes")]
        for index, (label, key) in enumerate(labels):
            card = ttk.Frame(metrics, style="Panel.TFrame", padding=16)
            card.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 8, 0))
            ttk.Label(card, text=label, style="Muted.TLabel").pack(anchor="w")
            ttk.Label(card, textvariable=self.metric_vars[key], style="Metric.TLabel").pack(anchor="w", pady=(4, 0))

    def _build_tabs(self, parent: ttk.Frame) -> None:
        tabs = ttk.Notebook(parent)
        tabs.grid(row=1, column=0, sticky="nsew")

        visual_tab = ttk.Frame(tabs, padding=16)
        tables_tab = ttk.Frame(tabs, padding=16)
        tabs.add(visual_tab, text="Memory Layout")
        tabs.add(tables_tab, text="Tables")

        visual_tab.columnconfigure(0, weight=1)
        visual_tab.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(visual_tab, bg="#ffffff", highlightthickness=1, highlightbackground=self.colors["border"])
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda _event: self._draw_memory())

        tables_tab.columnconfigure(0, weight=1)
        tables_tab.rowconfigure(0, weight=1)
        tables_tab.rowconfigure(1, weight=1)

        ttk.Label(tables_tab, text="Segment Tables", font=("Segoe UI Semibold", 11)).grid(row=0, column=0, sticky="nw")
        self.segment_table = ttk.Treeview(
            tables_tab,
            columns=("process", "segment", "base", "limit"),
            show="headings",
            height=8,
        )
        for key, label in [("process", "Process"), ("segment", "Segment"), ("base", "Base"), ("limit", "Limit")]:
            self.segment_table.heading(key, text=label)
            self.segment_table.column(key, anchor="center", width=120)
        self.segment_table.grid(row=0, column=0, sticky="nsew", pady=(26, 16))

        ttk.Label(tables_tab, text="Holes Table", font=("Segoe UI Semibold", 11)).grid(row=1, column=0, sticky="nw")
        self.holes_table = ttk.Treeview(tables_tab, columns=("start", "size"), show="headings", height=6)
        self.holes_table.heading("start", text="Start")
        self.holes_table.heading("size", text="Size")
        self.holes_table.column("start", anchor="center")
        self.holes_table.column("size", anchor="center")
        self.holes_table.grid(row=1, column=0, sticky="nsew", pady=(26, 0))

    def _initialize_manager(self) -> None:
        try:
            total_memory = self._read_positive_int(self.total_memory_var.get(), "Total memory")
            manager = MemoryManager(total_memory)

            for item_id in self.pending_holes.get_children():
                start, size = self.pending_holes.item(item_id, "values")
                manager.add_hole(int(start), int(size))

            self.manager = manager
            self._refresh()
            self._set_status("Simulation ready.")
        except ValueError as exc:
            messagebox.showerror("Invalid memory setup", str(exc))

    def _add_initial_hole(self) -> None:
        try:
            total_memory = self._read_positive_int(self.total_memory_var.get(), "Total memory")
            start = self._read_non_negative_int(self.hole_start_var.get(), "Hole start")
            size = self._read_positive_int(self.hole_size_var.get(), "Hole size")
            temp_manager = MemoryManager(total_memory)

            for item_id in self.pending_holes.get_children():
                existing_start, existing_size = self.pending_holes.item(item_id, "values")
                temp_manager.add_hole(int(existing_start), int(existing_size))

            temp_manager.add_hole(start, size)
            self.pending_holes.insert("", "end", values=(start, size))
            self.hole_start_var.set("")
            self.hole_size_var.set("")
            self._set_status("Hole queued for simulation setup.")
        except ValueError as exc:
            messagebox.showerror("Invalid hole", str(exc))

    def _remove_selected_pending_hole(self) -> None:
        for item_id in self.pending_holes.selection():
            self.pending_holes.delete(item_id)

    def _add_segment_row(self) -> None:
        row = len(self.segment_rows)
        name_entry = ttk.Entry(self.segments_frame)
        size_entry = ttk.Entry(self.segments_frame)
        remove_button = ttk.Button(self.segments_frame, text="Remove", command=lambda: self._remove_segment_row(name_entry))

        name_entry.grid(row=row * 2, column=0, sticky="ew", padx=(0, 6), pady=(8, 0))
        size_entry.grid(row=row * 2, column=1, sticky="ew", padx=(0, 6), pady=(8, 0))
        remove_button.grid(row=row * 2, column=2, sticky="ew", pady=(8, 0))
        ttk.Label(self.segments_frame, text="Name", style="Muted.TLabel").grid(row=row * 2 + 1, column=0, sticky="w")
        ttk.Label(self.segments_frame, text="Size", style="Muted.TLabel").grid(row=row * 2 + 1, column=1, sticky="w")

        self.segment_rows.append((name_entry, size_entry, remove_button))

    def _remove_segment_row(self, row_entry: ttk.Entry) -> None:
        if len(self.segment_rows) == 1:
            messagebox.showinfo("Segment required", "A process must contain at least one segment.")
            return

        for widgets in self.segment_rows:
            if widgets[0] == row_entry:
                for widget in widgets:
                    widget.destroy()
                self.segment_rows.remove(widgets)
                self._repack_segment_rows()
                return

    def _repack_segment_rows(self) -> None:
        for widget in self.segments_frame.winfo_children():
            widget.grid_forget()

        for row, (name_entry, size_entry, remove_button) in enumerate(self.segment_rows):
            name_entry.grid(row=row * 2, column=0, sticky="ew", padx=(0, 6), pady=(8, 0))
            size_entry.grid(row=row * 2, column=1, sticky="ew", padx=(0, 6), pady=(8, 0))
            remove_button.grid(row=row * 2, column=2, sticky="ew", pady=(8, 0))
            ttk.Label(self.segments_frame, text="Name", style="Muted.TLabel").grid(row=row * 2 + 1, column=0, sticky="w")
            ttk.Label(self.segments_frame, text="Size", style="Muted.TLabel").grid(row=row * 2 + 1, column=1, sticky="w")

    def _clear_segments(self) -> None:
        for widgets in self.segment_rows:
            for widget in widgets:
                widget.destroy()
        self.segment_rows.clear()
        for widget in self.segments_frame.winfo_children():
            widget.destroy()
        self._add_segment_row()

    def _allocate_process(self) -> None:
        if self.manager is None:
            messagebox.showwarning("Simulation not started", "Start the simulation before allocating processes.")
            return

        try:
            segments = []
            for name_entry, size_entry, _button in self.segment_rows:
                name = name_entry.get().strip()
                size = self._read_positive_int(size_entry.get(), f"Size for segment '{name or 'unnamed'}'")
                segments.append((name, size))

            if self._allocate_process_values(self.process_name_var.get().strip(), segments, self.method_var.get()):
                self._clear_segments()
        except ValueError as exc:
            messagebox.showerror("Invalid process", str(exc))

    def _allocate_process_values(self, process_name: str, segments: list[tuple[str, int]], method: str) -> bool:
        if self.manager is None:
            raise ValueError("Start the simulation before adding a process.")

        process = Process(process_name)
        for segment_name, segment_size in segments:
            process.segments.append(Segment(segment_name, segment_size))

        if method == "First Fit":
            allocated = self.manager.first_fit(process)
        else:
            allocated = self.manager.best_fit(process)

        if allocated:
            self.process_name_var.set("")
            self._refresh()
            self._set_status(f"Process {process.process_name} allocated with {method}.")
            messagebox.showinfo("Allocation complete", f"Process {process.process_name} allocated successfully.")
            return True

        self._refresh()
        messagebox.showerror("Allocation failed", f"Process {process.process_name} cannot be allocated.")
        return False

    def _deallocate_process(self) -> None:
        if self.manager is None:
            messagebox.showwarning("Simulation not started", "Start the simulation before deallocating processes.")
            return

        process_name = self.deallocate_var.get().strip()
        if not process_name:
            messagebox.showwarning("No process selected", "Select a process to deallocate.")
            return

        self._deallocate_process_name(process_name)

    def _deallocate_process_name(self, process_name: str) -> bool:
        if self.manager is None:
            messagebox.showwarning("Simulation not started", "Start the simulation before deallocating processes.")
            return False

        if self.manager.deallocate_process(process_name):
            self._refresh()
            self._set_status(f"Process {process_name} deallocated.")
            messagebox.showinfo("Deallocated", f"Process {process_name} deallocated successfully.")
            return True

        messagebox.showerror("Process not found", "Process not found.")
        return False

    def _refresh(self) -> None:
        manager = self.manager

        self.metric_vars["total"].set(str(manager.total_memory if manager else 0))
        self.metric_vars["used"].set(str(manager.used_memory() if manager else 0))
        self.metric_vars["free"].set(str(manager.free_memory() if manager else 0))
        self.metric_vars["processes"].set(str(len(manager.allocated_processes) if manager else 0))

        self._refresh_tree(self.segment_table, manager.segment_tables() if manager else [])
        self._refresh_tree(self.holes_table, manager.holes_table() if manager else [])

        process_names = manager.process_names() if manager else []
        self.process_combo.configure(values=process_names)
        if self.deallocate_var.get() not in process_names:
            self.deallocate_var.set(process_names[0] if process_names else "")

        self._draw_memory()

    def _refresh_tree(self, tree: ttk.Treeview, rows: list[tuple]) -> None:
        for item_id in tree.get_children():
            tree.delete(item_id)

        for row in rows:
            tree.insert("", "end", values=row)

    def _draw_memory(self) -> None:
        self.canvas.delete("all")

        if self.manager is None:
            self._draw_empty_canvas("Start the simulation to visualize memory.")
            return

        blocks = self.manager.memory_blocks()
        if not blocks:
            self._draw_empty_canvas("No holes or allocated segments to display.")
            return

        width = max(self.canvas.winfo_width(), 400)
        height = max(self.canvas.winfo_height(), 300)
        left = 70
        right = width - 30
        top = 28
        bottom = height - 28
        usable_height = bottom - top

        self.canvas.create_rectangle(left, top, right, bottom, outline=self.colors["border"], width=2)

        for block in blocks:
            y1 = top + int((int(block["start"]) / self.manager.total_memory) * usable_height)
            y2 = top + int(((int(block["end"]) + 1) / self.manager.total_memory) * usable_height)
            y2 = max(y2, y1 + 22)

            fill = self.colors["hole"] if block["kind"] == "hole" else self.colors["segment"]
            outline = self.colors["border"] if block["kind"] == "hole" else self.colors["primary"]
            self.canvas.create_rectangle(left, y1, right, min(y2, bottom), fill=fill, outline=outline, width=1)

            label = f"{block['label']} | {block['size']} KB"
            self.canvas.create_text(left + 14, y1 + 12, anchor="w", text=label, fill=self.colors["text"], font=("Segoe UI", 10))
            self.canvas.create_text(left - 10, y1, anchor="e", text=str(block["start"]), fill=self.colors["muted"], font=("Segoe UI", 9))

        self.canvas.create_text(left - 10, bottom, anchor="e", text=str(self.manager.total_memory), fill=self.colors["muted"], font=("Segoe UI", 9))

    def _draw_empty_canvas(self, message: str) -> None:
        width = max(self.canvas.winfo_width(), 400)
        height = max(self.canvas.winfo_height(), 300)
        self.canvas.create_text(width // 2, height // 2, text=message, fill=self.colors["muted"], font=("Segoe UI", 12))

    def _set_status(self, message: str) -> None:
        self.status_label.configure(text=message)

    @staticmethod
    def _read_positive_int(value: str, label: str) -> int:
        try:
            number = int(value)
        except ValueError as exc:
            raise ValueError(f"{label} must be a whole number.") from exc

        if number <= 0:
            raise ValueError(f"{label} must be greater than zero.")

        return number

    @staticmethod
    def _read_non_negative_int(value: str, label: str) -> int:
        try:
            number = int(value)
        except ValueError as exc:
            raise ValueError(f"{label} must be a whole number.") from exc

        if number < 0:
            raise ValueError(f"{label} cannot be negative.")

        return number


def run_gui() -> None:
    app = MemoryAllocatorApp()
    app.mainloop()
