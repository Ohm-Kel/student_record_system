"""
interfaces/gui.py
-----------------
Tkinter-based graphical interface for the Student Record System.

Features:
  • Dark-themed, modern colour palette
  • Sortable table (Treeview) with colour-coded CWA rows
  • Add / Update / Delete / Search / Sort panels
  • Real-time search-as-you-type on the student table
  • Statistics dashboard panel
  • CSV export from the menu bar
  • Keyboard shortcuts (Del = delete selected, Ctrl+N = add, Ctrl+F = search)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import services.student_service as svc
from algorithms.sort import SORT_ALGORITHMS

# ---------------------------------------------------------------------------
# Colour Palette  (dark professional theme)
# ---------------------------------------------------------------------------
BG_DARK       = "#0f1117"     # Main window background
BG_PANEL      = "#1a1d27"     # Panel / sidebar background
BG_CARD       = "#22263a"     # Card / input area
ACCENT        = "#4e8ef7"     # Primary blue accent
ACCENT_HOVER  = "#6aa3ff"
SUCCESS       = "#2ecc71"
WARNING       = "#f39c12"
DANGER        = "#e74c3c"
TEXT_PRIMARY  = "#e8eaf6"
TEXT_MUTED    = "#7b82a0"
BORDER        = "#2e3250"
ROW_ALT       = "#1e2235"
ROW_PASS      = "#1a2b1f"     # CWA ≥ 60
ROW_WARN      = "#2b2a18"     # CWA 50–59
ROW_FAIL      = "#2b1a1a"     # CWA < 50

FONT_FAMILY   = "Segoe UI"
FONT_BODY     = (FONT_FAMILY, 10)
FONT_BODY_B   = (FONT_FAMILY, 10, "bold")
FONT_SMALL    = (FONT_FAMILY, 9)
FONT_HEADING  = (FONT_FAMILY, 13, "bold")
FONT_TITLE    = (FONT_FAMILY, 16, "bold")
FONT_MONO     = ("Consolas", 10)


# ---------------------------------------------------------------------------
# Reusable Widget Helpers
# ---------------------------------------------------------------------------

def _styled_button(parent, text: str, command, bg: str = ACCENT,
                   fg: str = "white", width: int = 14) -> tk.Button:
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, font=FONT_BODY_B,
        relief="flat", cursor="hand2",
        padx=10, pady=6, width=width,
        activebackground=ACCENT_HOVER, activeforeground="white",
        bd=0,
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT_HOVER))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def _entry(parent, textvariable=None, width: int = 28, **kwargs) -> tk.Entry:
    return tk.Entry(
        parent, textvariable=textvariable, width=width,
        font=FONT_BODY, bg=BG_CARD, fg=TEXT_PRIMARY,
        insertbackground=ACCENT, relief="flat",
        highlightthickness=1, highlightcolor=ACCENT,
        highlightbackground=BORDER, **kwargs
    )


# ---------------------------------------------------------------------------
# Main Application Window
# ---------------------------------------------------------------------------

class StudentRecordApp(tk.Tk):

    def __init__(self):
        super().__init__()

        # Window setup
        self.title("🎓 Student Record Management System")
        self.geometry("1100x680")
        self.minsize(900, 580)
        self.configure(bg=BG_DARK)
        self._center_window()

        # Configure Treeview style
        self._setup_styles()

        # Build UI
        self._build_menu_bar()
        self._build_layout()

        # Keyboard shortcuts
        self.bind("<Delete>",    lambda e: self._delete_selected())
        self.bind("<Control-n>", lambda e: self._open_add_dialog())
        self.bind("<Control-f>", lambda e: self._focus_search())

        # Load data
        loaded = svc.initialise()
        self._refresh_table()
        self._set_status(f"✔  Loaded {loaded} record(s) from storage.")

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------

    def _center_window(self):
        self.update_idletasks()
        w, h = 1100, 680
        x = (self.winfo_screenwidth()  - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Treeview",
                        background=BG_PANEL,
                        foreground=TEXT_PRIMARY,
                        rowheight=30,
                        fieldbackground=BG_PANEL,
                        font=FONT_BODY)
        style.configure("Treeview.Heading",
                        background=BG_CARD,
                        foreground=ACCENT,
                        font=FONT_BODY_B,
                        relief="flat")
        style.map("Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])
        style.configure("Vertical.TScrollbar",
                        background=BG_CARD, troughcolor=BG_DARK,
                        arrowcolor=TEXT_MUTED)

    def _build_menu_bar(self):
        menu = tk.Menu(self, bg=BG_PANEL, fg=TEXT_PRIMARY,
                       activebackground=ACCENT, activeforeground="white")
        self.config(menu=menu)

        file_menu = tk.Menu(menu, tearoff=0, bg=BG_PANEL, fg=TEXT_PRIMARY,
                            activebackground=ACCENT, activeforeground="white")
        file_menu.add_command(label="Export to CSV…", command=self._export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit)
        menu.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(menu, tearoff=0, bg=BG_PANEL, fg=TEXT_PRIMARY,
                            activebackground=ACCENT, activeforeground="white")
        help_menu.add_command(label="Keyboard Shortcuts", command=self._show_help)
        menu.add_cascade(label="Help", menu=help_menu)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build_layout(self):
        # Title bar
        title_bar = tk.Frame(self, bg=BG_PANEL, height=56)
        title_bar.pack(fill="x", side="top")
        tk.Label(title_bar, text="🎓  Student Record Management System",
                 font=FONT_TITLE, fg=ACCENT, bg=BG_PANEL,
                 pady=12).pack(side="left", padx=20)

        # Main content area
        content = tk.Frame(self, bg=BG_DARK)
        content.pack(fill="both", expand=True, padx=0, pady=0)

        # Left sidebar (actions)
        self._build_sidebar(content)

        # Right area: search bar + table + stats strip
        right = tk.Frame(content, bg=BG_DARK)
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        self._build_search_bar(right)
        self._build_table(right)
        self._build_stats_strip(right)

        # Status bar
        self._build_status_bar()

    def _build_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg=BG_PANEL, width=200)
        sidebar.pack(side="left", fill="y", padx=(10, 8), pady=10)
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="ACTIONS", font=FONT_SMALL,
                 fg=TEXT_MUTED, bg=BG_PANEL).pack(pady=(18, 8))

        actions = [
            ("＋  Add Student",    self._open_add_dialog,    ACCENT),
            ("✎  Edit Selected",   self._open_edit_dialog,   BG_CARD),
            ("✖  Delete Selected", self._delete_selected,     DANGER),
            ("↕  Sort Records",    self._open_sort_dialog,   BG_CARD),
            ("📊  Statistics",      self._open_stats_dialog,  BG_CARD),
        ]
        for text, cmd, bg in actions:
            fg = "white" if bg != BG_CARD else TEXT_PRIMARY
            btn = tk.Button(sidebar, text=text, command=cmd,
                            bg=bg, fg=fg, font=FONT_BODY,
                            relief="flat", cursor="hand2",
                            anchor="w", padx=14, pady=8,
                            width=20, bd=0,
                            activebackground=ACCENT_HOVER,
                            activeforeground="white")
            btn.pack(fill="x", pady=2, padx=8)
            _h_bg = ACCENT_HOVER if bg == ACCENT else ACCENT
            btn.bind("<Enter>", lambda e, b=btn, c=_h_bg: b.config(bg=c))
            btn.bind("<Leave>", lambda e, b=btn, c=bg:    b.config(bg=c))

        # Record counter badge
        self._record_count_var = tk.StringVar(value="0 records")
        tk.Label(sidebar, textvariable=self._record_count_var,
                 font=FONT_SMALL, fg=TEXT_MUTED, bg=BG_PANEL
                 ).pack(side="bottom", pady=12)

    def _build_search_bar(self, parent):
        bar = tk.Frame(parent, bg=BG_DARK)
        bar.pack(fill="x", pady=(0, 6))

        tk.Label(bar, text="🔍", font=(FONT_FAMILY, 13),
                 fg=TEXT_MUTED, bg=BG_DARK).pack(side="left", padx=(0, 6))

        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", self._on_search_change)
        search_entry = _entry(bar, textvariable=self._search_var, width=36)
        search_entry.pack(side="left")
        self._search_entry = search_entry

        tk.Label(bar, text="  Field:", font=FONT_SMALL,
                 fg=TEXT_MUTED, bg=BG_DARK).pack(side="left", padx=(10, 4))

        self._search_field_var = tk.StringVar(value="name")
        field_cb = ttk.Combobox(bar, textvariable=self._search_field_var,
                                values=["name", "id", "course"],
                                width=9, state="readonly", font=FONT_SMALL)
        field_cb.pack(side="left")
        field_cb.bind("<<ComboboxSelected>>", self._on_search_change)

        # Clear button
        tk.Button(bar, text="✕", command=self._clear_search,
                  bg=BG_DARK, fg=TEXT_MUTED, font=FONT_SMALL,
                  relief="flat", cursor="hand2", bd=0
                  ).pack(side="left", padx=4)

    def _build_table(self, parent):
        frame = tk.Frame(parent, bg=BG_PANEL, bd=0)
        frame.pack(fill="both", expand=True)

        columns = ("id", "name", "course", "cwa")
        self._tree = ttk.Treeview(frame, columns=columns, show="headings",
                                  selectmode="browse")

        col_config = [
            ("id",     "ID",             70,  "center"),
            ("name",   "Full Name",      220, "w"),
            ("course", "Programme",      260, "w"),
            ("cwa",    "CWA / GPA",      90,  "center"),
        ]
        for col, heading, width, anchor in col_config:
            self._tree.heading(col, text=heading,
                               command=lambda c=col: self._sort_by_column(c))
            self._tree.column(col, width=width, anchor=anchor, minwidth=60)

        # Colour tags for CWA bands
        self._tree.tag_configure("pass", background=ROW_PASS)
        self._tree.tag_configure("warn", background=ROW_WARN)
        self._tree.tag_configure("fail", background=ROW_FAIL)
        self._tree.tag_configure("alt",  background=ROW_ALT)

        # Scrollbar
        scroll = ttk.Scrollbar(frame, orient="vertical",
                               command=self._tree.yview)
        self._tree.configure(yscrollcommand=scroll.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Double-click to edit
        self._tree.bind("<Double-1>", lambda e: self._open_edit_dialog())

        # Column sort state tracker
        self._sort_col  = None
        self._sort_asc  = True

    def _build_stats_strip(self, parent):
        strip = tk.Frame(parent, bg=BG_CARD, height=38)
        strip.pack(fill="x", pady=(6, 0))
        strip.pack_propagate(False)

        self._stat_vars = {
            k: tk.StringVar(value="–")
            for k in ("count", "avg", "high", "low", "fail")
        }
        labels = [
            ("Students:",   "count", TEXT_PRIMARY),
            ("Avg CWA:",    "avg",   ACCENT),
            ("Highest:",    "high",  SUCCESS),
            ("Lowest:",     "low",   DANGER),
            ("Failing:",    "fail",  WARNING),
        ]
        for text, key, colour in labels:
            tk.Label(strip, text=text, font=FONT_SMALL,
                     fg=TEXT_MUTED, bg=BG_CARD).pack(side="left", padx=(14, 2))
            tk.Label(strip, textvariable=self._stat_vars[key],
                     font=FONT_BODY_B, fg=colour, bg=BG_CARD
                     ).pack(side="left", padx=(0, 12))

    def _build_status_bar(self):
        bar = tk.Frame(self, bg=BG_CARD, height=28)
        bar.pack(fill="x", side="bottom")
        self._status_var = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self._status_var, font=FONT_SMALL,
                 fg=TEXT_MUTED, bg=BG_CARD, anchor="w"
                 ).pack(side="left", padx=14, pady=4)

    # ------------------------------------------------------------------
    # Table Management
    # ------------------------------------------------------------------

    def _refresh_table(self, students: list = None):
        """Clear and repopulate the Treeview."""
        for item in self._tree.get_children():
            self._tree.delete(item)

        if students is None:
            students = svc.get_all_students()

        for i, s in enumerate(students):
            cwa = s["cwa"]
            if cwa >= 60:
                tag = "pass"
            elif cwa >= 50:
                tag = "warn"
            else:
                tag = "fail"

            self._tree.insert(
                "", "end",
                iid=str(s["id"]),
                values=(s["id"], s["name"], s["course"], f"{cwa:.2f}"),
                tags=(tag,),
            )

        self._update_stats_strip()
        self._record_count_var.set(f"{len(students)} record(s)")

    def _update_stats_strip(self):
        stats = svc.get_statistics()
        self._stat_vars["count"].set(stats["count"])
        self._stat_vars["avg"].set(
            f"{stats['average_cwa']:.2f}" if stats["average_cwa"] is not None else "–")
        self._stat_vars["high"].set(
            f"{stats['highest_cwa']:.2f}" if stats["highest_cwa"] is not None else "–")
        self._stat_vars["low"].set(
            f"{stats['lowest_cwa']:.2f}"  if stats["lowest_cwa"]  is not None else "–")
        self._stat_vars["fail"].set(stats["failing_count"])

    def _get_selected_id(self) -> int | None:
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a student first.")
            return None
        return int(sel[0])

    def _sort_by_column(self, col: str):
        """Sort table by clicking a column header (toggles asc/desc)."""
        if self._sort_col == col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col = col
            self._sort_asc = True
        order  = "asc" if self._sort_asc else "desc"
        sorted_data = svc.sort(algorithm="3", field=col, order=order)
        self._refresh_table(sorted_data)
        arrow = " ↑" if self._sort_asc else " ↓"
        for c in ("id", "name", "course", "cwa"):
            self._tree.heading(c, text=c.upper().replace("_", " ") +
                               (arrow if c == col else ""))

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def _on_search_change(self, *args):
        query = self._search_var.get().strip()
        if not query:
            self._refresh_table()
            self._set_status("Showing all records.")
            return

        field   = self._search_field_var.get()
        results = svc.search(query=query, method="linear", field=field)
        self._refresh_table(results)
        self._set_status(
            f'Found {len(results)} result(s) for "{query}" in [{field}].')

    def _clear_search(self):
        self._search_var.set("")
        self._search_entry.focus()

    def _focus_search(self):
        self._search_entry.focus()

    # ------------------------------------------------------------------
    # Dialogs
    # ------------------------------------------------------------------

    def _open_add_dialog(self):
        _AddEditDialog(self, mode="add")

    def _open_edit_dialog(self):
        sid = self._get_selected_id()
        if sid is None:
            return
        student = svc.get_student_by_id(sid)
        if student:
            _AddEditDialog(self, mode="edit", student=student)

    def _delete_selected(self):
        sid = self._get_selected_id()
        if sid is None:
            return
        student = svc.get_student_by_id(sid)
        name    = student["name"] if student else f"ID {sid}"
        if messagebox.askyesno("Confirm Delete",
                               f"Permanently delete '{name}'?"):
            ok, msg = svc.delete_student(sid)
            self._set_status(msg)
            self._refresh_table()

    def _open_sort_dialog(self):
        _SortDialog(self)

    def _open_stats_dialog(self):
        _StatsDialog(self)

    def _export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            title="Export Records to CSV",
        )
        if path:
            ok, msg = svc.export_csv(path)
            self._set_status(msg)

    def _show_help(self):
        help_text = (
            "Keyboard Shortcuts\n"
            "──────────────────\n"
            "Ctrl + N   →  Add new student\n"
            "Ctrl + F   →  Focus search bar\n"
            "Delete     →  Delete selected student\n"
            "Double-click a row  →  Edit student\n"
            "Click column header →  Sort by that column\n"
        )
        messagebox.showinfo("Keyboard Shortcuts", help_text)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _set_status(self, msg: str):
        self._status_var.set(f"  {msg}")


# ---------------------------------------------------------------------------
# Add / Edit Dialog
# ---------------------------------------------------------------------------

class _AddEditDialog(tk.Toplevel):

    def __init__(self, parent: StudentRecordApp, mode: str = "add",
                 student: dict = None):
        super().__init__(parent)
        self._parent  = parent
        self._mode    = mode
        self._student = student or {}

        title = "Add New Student" if mode == "add" else "Edit Student Record"
        self.title(title)
        self.geometry("420x360")
        self.resizable(False, False)
        self.configure(bg=BG_PANEL)
        self.grab_set()
        self._center()
        self._build()

    def _center(self):
        self.update_idletasks()
        px = self._parent.winfo_x() + (self._parent.winfo_width()  - 420) // 2
        py = self._parent.winfo_y() + (self._parent.winfo_height() - 360) // 2
        self.geometry(f"420x360+{px}+{py}")

    def _build(self):
        pad = {"padx": 24, "pady": 6}

        tk.Label(self,
                 text="Add New Student" if self._mode == "add" else "Edit Record",
                 font=FONT_HEADING, fg=ACCENT, bg=BG_PANEL
                 ).pack(pady=(20, 4))

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", **pad)

        fields = [
            ("Student ID",     "id",     self._student.get("id",     "")),
            ("Full Name",      "name",   self._student.get("name",   "")),
            ("Programme",      "course", self._student.get("course", "")),
            ("CWA / GPA",      "cwa",    self._student.get("cwa",    "")),
        ]

        self._vars = {}
        for label, key, default in fields:
            row = tk.Frame(self, bg=BG_PANEL)
            row.pack(fill="x", **pad)
            tk.Label(row, text=label, font=FONT_SMALL, fg=TEXT_MUTED,
                     bg=BG_PANEL, width=12, anchor="w").pack(side="left")
            var = tk.StringVar(value=str(default))
            entry = _entry(row, textvariable=var, width=24)
            entry.pack(side="left")
            self._vars[key] = var
            if self._mode == "edit" and key == "id":
                entry.config(state="disabled")  # ID cannot be changed

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=24, pady=10)

        btn_row = tk.Frame(self, bg=BG_PANEL)
        btn_row.pack()

        btn_text = "Add Student" if self._mode == "add" else "Save Changes"
        _styled_button(btn_row, btn_text, self._submit).pack(side="left", padx=6)
        _styled_button(btn_row, "Cancel",  self.destroy, bg=BG_CARD).pack(side="left")

        self._error_var = tk.StringVar()
        tk.Label(self, textvariable=self._error_var, font=FONT_SMALL,
                 fg=DANGER, bg=BG_PANEL, wraplength=370
                 ).pack(pady=4)

    def _submit(self):
        sid    = self._vars["id"].get().strip()
        name   = self._vars["name"].get().strip()
        course = self._vars["course"].get().strip()
        cwa    = self._vars["cwa"].get().strip()

        if self._mode == "add":
            ok, msg = svc.add_student(sid, name, course, cwa)
        else:
            ok, msg = svc.update_student(
                self._student["id"],
                name   = name   or None,
                course = course or None,
                cwa    = cwa    or None,
            )

        if ok:
            self._parent._refresh_table()
            self._parent._set_status(msg)
            self.destroy()
        else:
            self._error_var.set(f"⚠  {msg}")


# ---------------------------------------------------------------------------
# Sort Dialog
# ---------------------------------------------------------------------------

class _SortDialog(tk.Toplevel):

    def __init__(self, parent: StudentRecordApp):
        super().__init__(parent)
        self._parent = parent
        self.title("Sort Students")
        self.geometry("340x300")
        self.resizable(False, False)
        self.configure(bg=BG_PANEL)
        self.grab_set()
        self._build()

    def _build(self):
        pad = {"padx": 24, "pady": 8}
        tk.Label(self, text="Sort Options", font=FONT_HEADING,
                 fg=ACCENT, bg=BG_PANEL).pack(pady=(20, 4))
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=24)

        # Algorithm
        tk.Label(self, text="Algorithm", font=FONT_SMALL,
                 fg=TEXT_MUTED, bg=BG_PANEL).pack(anchor="w", **pad)
        self._algo_var = tk.StringVar(value="3")
        algo_names = {k: v[0] for k, v in SORT_ALGORITHMS.items()}
        algo_cb = ttk.Combobox(
            self, textvariable=self._algo_var, state="readonly",
            values=[f"{k} – {v}" for k, v in algo_names.items()], width=26)
        algo_cb.set("3 – Merge Sort")
        algo_cb.pack(padx=24)
        self._algo_cb = algo_cb

        # Field
        tk.Label(self, text="Sort By", font=FONT_SMALL,
                 fg=TEXT_MUTED, bg=BG_PANEL).pack(anchor="w", **pad)
        self._field_var = tk.StringVar(value="cwa")
        ttk.Combobox(self, textvariable=self._field_var, state="readonly",
                     values=["cwa", "name", "id", "course"], width=26
                     ).pack(padx=24)

        # Order
        tk.Label(self, text="Order", font=FONT_SMALL,
                 fg=TEXT_MUTED, bg=BG_PANEL).pack(anchor="w", **pad)
        self._order_var = tk.StringVar(value="asc")
        ttk.Combobox(self, textvariable=self._order_var, state="readonly",
                     values=["asc", "desc"], width=26
                     ).pack(padx=24)

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=24, pady=12)
        _styled_button(self, "Apply Sort", self._apply).pack()

    def _apply(self):
        raw  = self._algo_var.get()
        algo = raw[0] if raw else "3"
        field = self._field_var.get()
        order = self._order_var.get()

        try:
            sorted_data = svc.sort(algorithm=algo, field=field, order=order)
            self._parent._refresh_table(sorted_data)
            self._parent._set_status(
                f"Sorted by '{field}' ({order}) using Algorithm {algo}.")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Sort Error", str(e))


# ---------------------------------------------------------------------------
# Statistics Dialog
# ---------------------------------------------------------------------------

class _StatsDialog(tk.Toplevel):

    def __init__(self, parent: StudentRecordApp):
        super().__init__(parent)
        self._parent = parent
        self.title("Class Statistics")
        self.geometry("360x340")
        self.resizable(False, False)
        self.configure(bg=BG_PANEL)
        self.grab_set()
        self._build()

    def _build(self):
        stats = svc.get_statistics()
        tp    = stats.get("top_student")

        tk.Label(self, text="📊 Class Statistics", font=FONT_HEADING,
                 fg=ACCENT, bg=BG_PANEL).pack(pady=(20, 8))
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=24)

        rows = [
            ("Total Students",  str(stats["count"]),                    TEXT_PRIMARY),
            ("Average CWA",     f"{stats['average_cwa']:.2f}" if stats["average_cwa"] else "–", ACCENT),
            ("Highest CWA",     f"{stats['highest_cwa']:.2f}" if stats["highest_cwa"] else "–", SUCCESS),
            ("Lowest CWA",      f"{stats['lowest_cwa']:.2f}"  if stats["lowest_cwa"]  else "–", DANGER),
            ("Failing (<50)",   str(stats["failing_count"]),            WARNING),
            ("Top Student",     tp["name"] if tp else "–",             SUCCESS),
            ("Top CWA",         f"{tp['cwa']:.2f}" if tp else "–",     SUCCESS),
        ]

        for label, value, colour in rows:
            row = tk.Frame(self, bg=BG_PANEL)
            row.pack(fill="x", padx=28, pady=4)
            tk.Label(row, text=label + ":", font=FONT_BODY,
                     fg=TEXT_MUTED, bg=BG_PANEL, width=18, anchor="w"
                     ).pack(side="left")
            tk.Label(row, text=value, font=FONT_BODY_B,
                     fg=colour, bg=BG_PANEL).pack(side="left")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=24, pady=10)
        _styled_button(self, "Close", self.destroy, bg=BG_CARD,
                       fg=TEXT_PRIMARY).pack()


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def run_gui():
    """Launch the Tkinter GUI application."""
    app = StudentRecordApp()
    app.mainloop()
