import ttkbootstrap as ttkb
# hostel_manager_extended_fields_dark_licensed.py
# Tkinter + SQLite hostel manager (dark by default, live time, no animations)
# - Offline "one-time use" license gate (per-copy / per-DB), 40 keys provided
# - Admin login (admin/admin)
# - Dashboard (Search/Add/Edit/Delete/Add Payment/View Payments)
# - Monthly charge rolling on billing day, next due date tracking
# - Correct totals: Total Paid = Advance + sum(payments); Due = sum(charges) - TotalPaid
# - Extended fields: police_registered, occupation  (Father Name/Contact & Working removed)
# - Starts maximized; full responsive layouts; default DARK theme (persisted)
# - CSV export & DB backup

import os, sys, sqlite3, datetime as dt, calendar, shutil, hashlib, uuid, platform, time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, Toplevel, StringVar, END, Menu

# --------------------------- helpers for PyInstaller --------------------------
def resource_path(rel):
    try:
        base = sys._MEIPASS  # type: ignore
    except Exception:
        base = os.path.abspath(".")
    return os.path.join(base, rel)

DB_PATH = resource_path("hostel_students.db")

# --------------------------- Licensing ---------------------------------------
LICENSE_SALT = "BOLT#Hostel@2025!salt"

# These are SHA-256 hashes of (PLAINTEXT_KEY + LICENSE_SALT)
VALID_LICENSE_HASHES = [
    'c587014c8df12826594dacb26bb1d1c6179ce882a9e9e12d63e267e82bd92fb3',
    '2b809a3f8db2f43c531d1e1b85b992c9ef30bdc50434fed3b56359eb8b7bbf63',
    '36e9184d18d93b65f9d9070b8ad3006bd77e7ca3be13d369ee883a838e8b923d',
    '9584a31c2e1b6ca8702c2d704b0b9ca29137e9bed99a7257777690e4e1c0e4bf',
    '971af64c68c1110104ddfe862b2ba44d9fc7f3ae71dd0531633f2f9ebd940556',
    'ca34a3bf377c2134301ca9be2411aaf7434ccace1f701c45940cf7f2f0b37b1d',
    'd061677a5961ee92390fb2425ac0cafc5c45cc153d9230627e59468571cfe94a',
    '5da32cec2675d14a23c8c7ee30ccf52232de753e5a8c24d25d13b010fd5d7818',
    'c06a867f0d06ee9c807f0b154312c99abc7bca39884ae1389ac6887d29f8cdd4',
    '156355a4cbde0d74ae603864ac0d5fcb0e14d1d89e4a10c6c5ec72f415c38291',
    'eaba9b40aeda086e927b8c4647638be233ea1ee90ea1add1ad4240223f5112dc',
    '44f2e198812baed3fefd35fb79a08cfc59447259ae7f10122216fecc8ba99b24',
    'f37924fb0238f26b24fe3179293f5dc2f6f5a97750004b115ea85b6fb8144848',
    '2e8615d52b4ab346d120e02b3b026870d9314f04f358ba05442204e473c02956',
    '8f022153f7f116789c111a5869c586d33f5c76c99eaebc8c9d9e165a944e96ca',
    '38b2a3f817a58cce8ab0036f2d651e647da9e39ef596b5535a4ab30cac949865',
    '56d2155b29ed6fa9c34e87fa7d5f957c04d22fe7c89925f09bbfb47f80f0d92c',
    '059f0bd84dbf6a59072226b010892d4dec4ae7f09763c08eb1fdfd172298ba38',
    'e586c97b3ac4b6c1ed76f7c6e93b2ddf1e9bde500495c332d35d0b98fe29795f',
    'e7aab21012129e42e1faa32fe211a10d7d0c159402eb753507c5c5b3a07641e3',
    '735200e36b5deaa9e91f94da2455652084c3844bcb69752b239605bbc33920b5',
    '36bb888f2ee9c2fd78630fbfd5d462885ed9f3e033b8a6f9fdfbcd37ca18c7c3',
    '02e600ca54791770f3b1ddc3049782ec893070135f649f722ac2d1a6932e400d',
    'cd00d1229306c358e7d5637ef9cde3aa398e3cb99438da46a24458f566c5b532',
    '2f928f6354eb86822a7fe42f5698310116c8bc4171c0049d63e4afa1b9782b5b',
    'ef81d704a40937be12cd73aab97136b590d043b382c4210e473cfcbf19a7c77d',
    '3b32c2edfb1104499c1af7b15283ebdf90b3d7df1ce5284c2e376464a751f9be',
    '513da7f6198b18f934b716201870f9cced8e191e27dd198d6f366a340265e1bf',
    '6f8b10079b754a216cc7a22ed7942de21c93bf81d5cbb4444d041a58fa965023',
    '6f553853a07fd22ee11c3a1ff5252166c7123e9a303701f8218693b1ddb62aaa',
    'ce7869aa34bb095ec78313dd34cd631437ccc5697942d62b97baa4f412219d15',
    '652ca0f11d96ed8fe0e50821ce9b643d5e815328c5fc7cc293b64ee5fa5cd42e',
    'ae70b4934a8f3eb4de5f8c29b5dc87e6e40afe6aeb86bf7f213e0c27a2a102f1',
    '7ec646e4c880ff72c4b15f3d53f0a89b806cca557ad83f8487becc092130f01b',
    '5ebbf5a0a63dae25e4ec4ebdbccddfa826168c0cff68b6eaefa8189cb74b3bbd',
    '3153dd84d229b4549b0bb60ef19c4efefccea39ea804196bfa06ea6c2d648f61',
    'f65f0188ab3b3cba33a82d436fcc10617ad8c45d9bef80c76b36e9bf84b9d7a7',
    'c15c6fe2103b9217d6aaa55cf49b1f1810e1919d347a1e09118ea5559b311a6e',
    '5a5cd2247fcb55a2003fb891876ff5298e55c5c666bb484bf4b7a79f0c2515e6',
    '18d5264065018609208d72497874f869158185f2052706ec0f7ffcbd968d0f31',
]

def license_hash(key: str) -> str:
    return hashlib.sha256((key.strip() + LICENSE_SALT).encode()).hexdigest()

def machine_fingerprint() -> str:
    # short, non-PII-ish fingerprint (still just local convenience)
    base = f"{uuid.getnode()}-{platform.node()}"
    return hashlib.sha256(base.encode()).hexdigest()[:16]

# --------------------------- DB setup & migration -----------------------------
def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll TEXT NOT NULL UNIQUE,
            room TEXT NOT NULL,
            contact TEXT NOT NULL,
            fee_status TEXT NOT NULL DEFAULT 'Unpaid' CHECK(fee_status IN ('Paid','Unpaid','Partial')),
            total_fee REAL DEFAULT 0,
            advance_paid REAL DEFAULT 0,
            cnic TEXT DEFAULT '',
            address TEXT DEFAULT '',
            fee_due_date TEXT DEFAULT '',
            billing_day INTEGER DEFAULT 5
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            paid_on TEXT NOT NULL,   -- YYYY-MM-DD
            amount REAL NOT NULL,
            method TEXT DEFAULT 'Cash',
            note TEXT DEFAULT '',
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS charges(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            period_ym TEXT NOT NULL,   -- YYYY-MM
            charge_on TEXT NOT NULL,   -- YYYY-MM-DD
            amount REAL NOT NULL,
            description TEXT DEFAULT 'Monthly Fee',
            UNIQUE(student_id, period_ym),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings(
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    # Licensing ledger (local, offline)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS licenses(
            hash TEXT PRIMARY KEY,
            used INTEGER NOT NULL DEFAULT 0,
            used_on TEXT DEFAULT '',
            machine_id TEXT DEFAULT ''
        )
    """)

    # default theme = DARK
    cur.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('theme','dark')")

    # migrations for extra fields
    cur.execute("PRAGMA table_info(students)")
    have = {c[1] for c in cur.fetchall()}
    migs = {
        "police_registered": "ALTER TABLE students ADD COLUMN police_registered INTEGER DEFAULT 0",
        "occupation":        "ALTER TABLE students ADD COLUMN occupation TEXT DEFAULT 'Student'",
        # Removed father_name, father_contact, is_working
    }
    for col, ddl in migs.items():
        if col not in have:
            try: cur.execute(ddl)
            except Exception: pass

    # seed license hashes into local ledger (so we can track used=1)
    for hv in VALID_LICENSE_HASHES:
        cur.execute("INSERT OR IGNORE INTO licenses(hash, used) VALUES(?, 0)", (hv,))

    conn.commit(); conn.close()

# --------------------------- date & money utils -------------------------------
def fm(x):
    try: return f"{float(x):,.2f}"
    except Exception: return "0.00"

def parse_date(s):
    try: return dt.datetime.strptime(s, "%Y-%m-%d").date()
    except Exception: return None

def weekday(s):
    d = parse_date(s);  return d.strftime("%A") if d else "—"

def today_iso():
    return dt.date.today().isoformat()

def month_last_day(y, m):
    return calendar.monthrange(y, m)[1]

def next_billing_date(after_date: dt.date, billing_day: int):
    d = max(1, min(int(billing_day or 1), 31))
    y, m = after_date.year, after_date.month
    last = month_last_day(y, m)
    if after_date.day <= min(d, last):
        return dt.date(y, m, min(d, last))
    m2, y2 = (m+1, y) if m < 12 else (1, y+1)
    return dt.date(y2, m2, min(d, month_last_day(y2, m2)))

def add_month(d: dt.date, billing_day: int):
    m2, y2 = (d.month+1, d.year) if d.month < 12 else (1, d.year+1)
    day = max(1, min(int(billing_day or d.day), 31))
    return dt.date(y2, m2, min(day, month_last_day(y2, m2)))

# --------------------------- theme (DARK by default) --------------------------
class Theme:
    DARK = {
        "bg":"#0B1220","card":"#151B2E","fg":"#E5E7EB","muted":"#A3B1C6",
        "accent":"#60A5FA","accent_hover":"#93C5FD","danger":"#FF6B6B",
        "outline":"#1F2937",
        "tree_bg":"#0F172A","tree_alt":"#111827",
        "tree_sel_bg":"#1D4ED8","tree_sel_fg":"#F9FAFB",
        "heading_bg":"#12182A","heading_fg":"#E5E7EB"
    }
    LIGHT = {
        "bg":"#F7FAFC","card":"#FFFFFF","fg":"#0F172A","muted":"#6B7280",
        "accent":"#2563EB","accent_hover":"#1D4ED8","danger":"#E11D48",
        "outline":"#E5E7EB",
        "tree_bg":"#FFFFFF","tree_alt":"#F3F4F6",
        "tree_sel_bg":"#DBEAFE","tree_sel_fg":"#111827",
        "heading_bg":"#F3F4F6","heading_fg":"#111827"
    }

    def __init__(self, root: tk.Tk, default="dark"):
        self.root = root
        self.style = ttk.Style(root)
        # Avoid forcing 'clam' when using ttkbootstrap's dark theme
        try:
            current = self.style.theme_use()
            if "bootstrap" not in (current or "").lower():
                self.style.theme_use("clam")
        except Exception:
            pass
        self.mode = default
        root.option_add("*Font", "{Segoe UI} 12")
        self.style.configure(".", font=("Segoe UI", 12))
        self.style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"))

    def apply(self, mode=None):
        if mode: self.mode = mode
        p = self.DARK if self.mode=="dark" else self.LIGHT
        self.root.configure(bg=p["bg"])
        self.style.configure("TFrame", background=p["bg"])
        self.style.configure("Card.TFrame", background=p["card"])
        self.style.configure("TLabel", background=p["bg"], foreground=p["fg"])
        self.style.configure("Header.TLabel", background=p["bg"], foreground=p["fg"])
        self.style.configure("TEntry", fieldbackground=p["card"], foreground=p["fg"])
        self.style.configure("TCombobox", fieldbackground=p["card"], foreground=p["fg"])
        self.style.configure("TButton", padding=(12,8))
        self.style.map("TButton", background=[("active", p["accent_hover"])])
        self.style.configure("Accent.TButton", background=p["accent"], foreground="#FFFFFF")
        self.style.configure("Danger.TButton", foreground=p["danger"])
        self.style.configure("Treeview",
                             background=p["tree_bg"], fieldbackground=p["tree_bg"],
                             foreground=p["fg"], rowheight=32)
        self.style.configure("Treeview.Heading",
                             background=p["heading_bg"], foreground=p["heading_fg"],
                             font=("Segoe UI", 13, "bold"))
        # Ensure LabelFrames also take dark colors
        self.style.configure("TLabelframe", background=p["bg"], foreground=p["fg"])
        self.style.configure("TLabelframe.Label", background=p["bg"], foreground=p["fg"])
        self.palette = p

# --------------------------- License Gate UI ----------------------------------
class LicenseGate:
    def __init__(self, root, on_ok):
        self.on_ok = on_ok
        self.top = Toplevel(root)
        self.top.title("License Activation")
        self.top.transient(root)
        self.top.grab_set()
        self.top.configure(bg="#0B1220")
        self.top.resizable(False, False)

        wrap = ttk.Frame(self.top, style="Card.TFrame", padding=16)
        wrap.grid(row=0, column=0, sticky="nsew")
        self.top.rowconfigure(0, weight=1); self.top.columnconfigure(0, weight=1)

        ttk.Label(wrap, text="Activate BOLT Hostel Student Manager", style="Header.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0,6))
        ttk.Label(wrap, text="Enter your license key to activate. It will be remembered on this PC.").grid(row=1, column=0, columnspan=2, sticky="w", pady=(0,8))

        ttk.Label(wrap, text="License Key").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        self.kvar = StringVar()
        ttk.Entry(wrap, textvariable=self.kvar, width=40).grid(row=2, column=1, sticky="w", padx=6, pady=6)

        btns = ttk.Frame(wrap, style="Card.TFrame")
        btns.grid(row=3, column=0, columnspan=2, sticky="e", pady=(8,0))
        ttk.Button(btns, text="Activate", style="Accent.TButton", command=self._activate).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Exit", command=self._exit).grid(row=0, column=1, padx=6)

        # center
        self.top.update_idletasks()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        W, H = 640, 220; x, y = (sw-W)//2, (sh-H)//2
        self.top.geometry(f"{W}x{H}+{x}+{y}")

    def _exit(self):
        self.top.destroy()
        sys.exit(0)

    def _activate(self):
        key = (self.kvar.get() or "").strip()
        if not key:
            messagebox.showerror("Invalid", "Please enter a license key."); return
        hv = license_hash(key)
        if hv not in VALID_LICENSE_HASHES:
            messagebox.showerror("Invalid", "This license key is not recognized."); return

        # check if already used in local ledger
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT used FROM licenses WHERE hash=?", (hv,))
        row = cur.fetchone()
        if not row:
            # seed if missing (shouldn't normally happen)
            cur.execute("INSERT OR IGNORE INTO licenses(hash, used) VALUES(?, 0)", (hv,))
            used = 0
        else:
            used = int(row[0] or 0)

        if used == 1:
            messagebox.showerror("Already Used", "This license key has already been used on this copy.")
            conn.close()
            return

        # mark as used and store activation
        cur.execute("UPDATE licenses SET used=1, used_on=?, machine_id=? WHERE hash=?",
                    (today_iso(), machine_fingerprint(), hv))
        cur.execute("INSERT INTO settings(key,value) VALUES('license_ok','1') ON CONFLICT(key) DO UPDATE SET value='1'")
        cur.execute("INSERT INTO settings(key,value) VALUES('license_hash',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (hv,))
        conn.commit(); conn.close()

        messagebox.showinfo("Activated", "License activated successfully.")
        self.top.destroy()
        if self.on_ok: self.on_ok()

# --------------------------- main application ---------------------------------
class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("BOLT Hostel Student Manager")
        init_db()

        # theme preference
        self.theme = Theme(root, default=self._load_theme())
        self.theme.apply("dark")
        self._save_theme("dark")  # force dark

        # window sizing / responsive
        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)

        self.container = ttk.Frame(root, padding=16)
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self._maximize()

        # license gate first
        if not self._license_ok():
            LicenseGate(self.root, on_ok=self._build_login)
        else:
            self._build_login()

        self.login_frame = None
        self.main_frame = None

    # ------------- license helpers -------------
    def _license_ok(self) -> bool:
        try:
            conn = get_conn(); cur = conn.cursor()
            cur.execute("SELECT value FROM settings WHERE key='license_ok'")
            ok = (cur.fetchone() or ["0"])[0] == "1"
            if not ok:
                conn.close(); return False
            cur.execute("SELECT value FROM settings WHERE key='license_hash'")
            hv = (cur.fetchone() or [""])[0]
            conn.close()
            return hv in VALID_LICENSE_HASHES
        except Exception:
            return False

    # ------------- window helpers -------------
    def _maximize(self):
        try: self.root.state("zoomed")
        except Exception: pass
        try: self.root.attributes("-zoomed", True)
        except Exception:
            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            self.root.geometry(f"{sw}x{sh}+0+0")

    def _load_theme(self):
        try:
            conn = get_conn(); cur = conn.cursor()
            cur.execute("SELECT value FROM settings WHERE key='theme'")
            v = cur.fetchone(); conn.close()
            return v[0] if v else "dark"
        except Exception:
            return "dark"

    def _save_theme(self, m):
        try:
            conn = get_conn(); cur = conn.cursor()
            cur.execute("INSERT INTO settings(key,value) VALUES('theme', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (m,))
            conn.commit(); conn.close()
        except Exception:
            pass

    # ------------- login -------------
    def _build_login(self):
        if hasattr(self, "main_frame") and self.main_frame: self.main_frame.destroy()

        self.login_frame = ttk.Frame(self.container, padding=24, style="Card.TFrame")
        self.login_frame.grid(row=0, column=0, sticky="nsew")
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)
        self.login_frame.rowconfigure(0, weight=1)
        self.login_frame.columnconfigure(0, weight=1)

        card = ttk.Frame(self.login_frame, padding=28, style="Card.TFrame")
        card.grid(row=0, column=0, sticky="nsew")
        for r in range(6): card.rowconfigure(r, weight=1)
        for c in range(2): card.columnconfigure(c, weight=1)

        ttk.Label(card, text="Admin Login", style="Header.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        self.u = StringVar(); self.p = StringVar()
        ttk.Label(card, text="Username").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(card, textvariable=self.u).grid(row=1, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(card, text="Password").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(card, textvariable=self.p, show="•").grid(row=2, column=1, sticky="ew", padx=6, pady=6)
        ttk.Button(card, text="Login", style="Accent.TButton", command=self._login).grid(row=3, column=0, columnspan=2, pady=8)

        self.root.bind("<Return>", lambda e: self._login())

    def _login(self):
        if self.u.get().strip()=="admin" and self.p.get().strip()=="admin":
            self._build_main()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    # ------------- dashboard -------------
    def _build_main(self):
        if self.login_frame: self.login_frame.destroy()

        self.main_frame = ttk.Frame(self.container, padding=10)
        self.main_frame.grid(row=0, column=0, sticky="nsew")

        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)
        for r in range(6): self.main_frame.rowconfigure(r, weight=0)
        self.main_frame.rowconfigure(3, weight=1)
        self.main_frame.columnconfigure(0, weight=1)

        header = ttk.Frame(self.main_frame)
        header.grid(row=0, column=0, sticky="ew", pady=(0,6))
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=1)
        header.columnconfigure(2, weight=1)

        ttk.Label(header, text="Dashboard", style="Header.TLabel").grid(row=0, column=0, sticky="w")

        # centered live time
        self.time_var = tk.StringVar()
        ttk.Label(header, textvariable=self.time_var, style="Header.TLabel").grid(row=0, column=1, sticky="n")
        self._update_time()  # start the clock

        ttk.Button(header, text="Logout", command=self._build_login).grid(row=0, column=2, sticky="e")

        bar = ttk.Frame(self.main_frame)
        bar.grid(row=1, column=0, sticky="ew")
        for c in range(10): bar.columnconfigure(c, weight=1)
        self.q = StringVar()
        ttk.Label(bar, text="Search (Name or Roll):").grid(row=0, column=0, sticky="w")
        ttk.Entry(bar, textvariable=self.q).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(bar, text="Search", command=self.search).grid(row=0, column=2, padx=3)
        ttk.Button(bar, text="Show All", command=self.refresh_table).grid(row=0, column=3, padx=3)
        ttk.Button(bar, text="Add Student", style="Accent.TButton", command=self.add_student_dialog).grid(row=0, column=4, padx=8)
        ttk.Button(bar, text="Edit Selected", command=self.edit_selected).grid(row=0, column=5, padx=3)
        ttk.Button(bar, text="Delete Selected", style="Danger.TButton", command=self.delete_selected).grid(row=0, column=6, padx=3)
        ttk.Button(bar, text="Add Payment", command=self.add_payment_selected).grid(row=0, column=7, padx=3)

        table_wrap = ttk.Frame(self.main_frame, style="Card.TFrame", padding=6)
        table_wrap.grid(row=3, column=0, sticky="nsew", pady=(6,6))
        table_wrap.rowconfigure(0, weight=1)
        table_wrap.columnconfigure(0, weight=1)

        cols = ("id","name","roll","room","contact","fee_status","due_date","paid_total","due")
        self.tree = ttk.Treeview(table_wrap, columns=cols, show="headings", selectmode="browse")
        for c,t in zip(cols, ["ID","Name","Roll","Room","Contact","Status","Next Due","Paid (Adv+Pay)","Due"]):
            self.tree.heading(c, text=t)
        self.tree.column("id", width=60, anchor="e")
        self.tree.column("name", width=240)
        self.tree.column("roll", width=110, anchor="center")
        self.tree.column("room", width=90, anchor="center")
        self.tree.column("contact", width=160)
        self.tree.column("fee_status", width=100, anchor="center")
        self.tree.column("due_date", width=140, anchor="center")
        self.tree.column("paid_total", width=160, anchor="e")
        self.tree.column("due", width=120, anchor="e")

        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self.menu = Menu(self.tree, tearoff=0)
        self.menu.add_command(label="Bio Data", command=self.open_bio_selected)
        self.menu.add_command(label="View Payments", command=self.view_payments_selected)
        self.menu.add_separator()
        self.menu.add_command(label="Edit", command=self.edit_selected)
        self.menu.add_command(label="Delete", command=self.delete_selected)
        self.tree.bind("<Button-3>", self._menu_popup)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

        bottom = ttk.Frame(self.main_frame)
        bottom.grid(row=4, column=0, sticky="ew")
        ttk.Button(bottom, text="Export CSV", command=self.export_csv).grid(row=0, column=0, padx=3)
        ttk.Button(bottom, text="Backup DB", command=self.backup_db).grid(row=0, column=1, padx=3)

        self.refresh_table()

    def _update_time(self):
        self.time_var.set(time.strftime("%Y-%m-%d %H:%M:%S"))
        self.root.after(1000, self._update_time)

    def _menu_popup(self, e):
        try:
            iid = self.tree.identify_row(e.y)
            if iid: self.tree.selection_set(iid)
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    # ------------- totals & status -------------
    def _sum_payments(self, sid):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE student_id=?", (sid,))
        s = cur.fetchone()[0] or 0.0; conn.close(); return s

    def _sum_charges(self, sid):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT COALESCE(SUM(amount),0) FROM charges WHERE student_id=?", (sid,))
        s = cur.fetchone()[0] or 0.0; conn.close(); return s

    def _status_from(self, charges, paid):
        if charges <= 0:
            return "Partial" if paid > 0 else "Unpaid"
        if paid <= 0:
            return "Unpaid"
        if paid >= charges - 1e-6:
            return "Paid"
        return "Partial"

    # ------------- monthly charge rolling -------------
    def _roll_monthly(self):
        today = dt.date.today()
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT id, total_fee, fee_due_date, billing_day FROM students")
        for sid, mfee, due_str, bd in cur.fetchall():
            mfee = float(mfee or 0.0)
            if mfee <= 0:
                continue
            bd = int(bd or 5)
            if not due_str:
                nd = next_billing_date(today, bd)
                cur.execute("UPDATE students SET fee_due_date=? WHERE id=?", (nd.isoformat(), sid))
                continue
            nd = parse_date(due_str) or next_billing_date(today, bd)
            while nd <= today:
                period = nd.strftime("%Y-%m")
                cur.execute("""
                    INSERT OR IGNORE INTO charges(student_id, period_ym, charge_on, amount, description)
                    VALUES (?,?,?,?, 'Monthly Fee')
                """, (sid, period, nd.isoformat(), mfee))
                nd = add_month(nd, bd)
                cur.execute("UPDATE students SET fee_due_date=? WHERE id=?", (nd.isoformat(), sid))
        conn.commit(); conn.close()

    def _recompute_status_all(self):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT id, advance_paid FROM students")
        for sid, adv in cur.fetchall():
            paid = (adv or 0.0) + self._sum_payments(sid)
            chg  = self._sum_charges(sid)
            st = self._status_from(chg, paid)
            cur.execute("UPDATE students SET fee_status=? WHERE id=?", (st, sid))
        conn.commit(); conn.close()

    # ------------- table refresh & search -------------
    def refresh_table(self):
        self._roll_monthly()
        self._recompute_status_all()
        for iid in self.tree.get_children(): self.tree.delete(iid)

        conn = get_conn(); cur = conn.cursor()
        cur.execute("""SELECT id, name, roll, room, contact, fee_status, advance_paid, fee_due_date
                       FROM students ORDER BY id DESC""")
        rows = cur.fetchall(); conn.close()
        for sid,name,roll,room,contact,st,adv,next_due in rows:
            paid_total = (adv or 0.0) + self._sum_payments(sid)
            charges_total = self._sum_charges(sid)
            due = max(charges_total - paid_total, 0.0)
            self.tree.insert("", END, values=(sid, name, roll, room, contact, st,
                                              (next_due or "—"), fm(paid_total), fm(due)))

    def search(self):
        q = self.q.get().strip().lower()
        if not q:
            self.refresh_table(); return
        for iid in self.tree.get_children(): self.tree.delete(iid)
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""SELECT id, name, roll, room, contact, fee_status, advance_paid, fee_due_date
                       FROM students
                       WHERE lower(name) LIKE ? OR lower(roll)=?
                       ORDER BY id DESC""", (f"%{q}%", q))
        rows = cur.fetchall(); conn.close()
        if not rows:
            messagebox.showinfo("No Results", "No matching student found."); return
        for sid,name,roll,room,contact,st,adv,next_due in rows:
            paid_total = (adv or 0.0) + self._sum_payments(sid)
            charges_total = self._sum_charges(sid)
            due = max(charges_total - paid_total, 0.0)
            self.tree.insert("", END, values=(sid, name, roll, room, contact, st,
                                              (next_due or "—"), fm(paid_total), fm(due)))

    # ------------- CRUD -------------
    def add_student_dialog(self):
        StudentDialog(self.root, "Add Student", on_submit=self.add_student)

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select Row","Select a student first."); return
        sid = self.tree.item(sel[0], "values")[0]
        row = self._fetch_student_full(sid)
        if not row:
            messagebox.showerror("Error","Student not found."); return
        StudentDialog(self.root, "Edit Student",
                      on_submit=lambda d: self.update_student(sid, d),
                      initial=self._row_to_initial(row))

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel: return
        sid, name = self.tree.item(sel[0], "values")[0:2]
        if not messagebox.askyesno("Confirm Delete", f"Delete '{name}'?"): return
        conn = get_conn(); cur = conn.cursor()
        cur.execute("DELETE FROM students WHERE id=?", (sid,))
        conn.commit(); conn.close()
        self.refresh_table()
        messagebox.showinfo("Deleted","Student deleted.")

    def _fetch_student_full(self, sid):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""SELECT id,name,roll,room,contact,fee_status,total_fee,advance_paid,
                              cnic,address,fee_due_date,billing_day,
                              police_registered,occupation
                       FROM students WHERE id=?""", (sid,))
        row = cur.fetchone(); conn.close(); return row

    def _row_to_initial(self, r):
        return {
            "name": r[1], "roll": r[2], "room": r[3], "contact": r[4],
            "monthly_fee": r[6] or 0.0, "advance_paid": r[7] or 0.0,
            "cnic": r[8] or "", "address": r[9] or "",
            "fee_due_date": r[10] or "", "billing_day": r[11] or 5,
            "police_registered": bool(r[12] or 0),
            "occupation": r[13] or "Student",
        }

    def add_student(self, d):
        ok, msg = self._validate(d)
        if not ok: messagebox.showerror("Validation Error", msg); return
        status = "Partial" if float(d["advance_paid"] or 0)>0 else "Unpaid"
        due = d["fee_due_date"].strip() or next_billing_date(dt.date.today(), d["billing_day"]).isoformat()
        conn = get_conn(); cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO students(name, roll, room, contact, fee_status, total_fee, advance_paid,
                                     cnic, address, fee_due_date, billing_day,
                                     police_registered, occupation)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, (d["name"], d["roll"], d["room"], d["contact"], status,
                  d["monthly_fee"], d["advance_paid"], d["cnic"], d["address"], due, d["billing_day"],
                  1 if d["police_registered"] else 0, d["occupation"]))
            conn.commit()
            messagebox.showinfo("Success","Student added.")
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed: students.roll" in str(e):
                messagebox.showerror("Error","Roll number already exists.")
            else:
                messagebox.showerror("Error", str(e))
        finally:
            conn.close()
        self.refresh_table()

    def update_student(self, sid, d):
        ok, msg = self._validate(d)
        if not ok: messagebox.showerror("Validation Error", msg); return
        paid = float(d["advance_paid"] or 0.0) + self._sum_payments(sid)
        chg  = self._sum_charges(sid)
        status = self._status_from(chg, paid)
        due = d["fee_due_date"].strip() or next_billing_date(dt.date.today(), d["billing_day"]).isoformat()
        conn = get_conn(); cur = conn.cursor()
        cur.execute("""
            UPDATE students SET
            name=?, roll=?, room=?, contact=?, fee_status=?,
            total_fee=?, advance_paid=?, cnic=?, address=?, fee_due_date=?, billing_day=?,
            police_registered=?, occupation=?
            WHERE id=?
        """, (d["name"], d["roll"], d["room"], d["contact"], status,
              d["monthly_fee"], d["advance_paid"], d["cnic"], d["address"], due, d["billing_day"],
              1 if d["police_registered"] else 0, d["occupation"], sid))
        if cur.rowcount == 0:
            messagebox.showerror("Error","Student not found.")
        else:
            conn.commit(); messagebox.showinfo("Success","Student updated.")
        conn.close(); self.refresh_table()

    def _validate(self, d):
        for k in ("name","roll","room","contact"):
            if not str(d.get(k,"")).strip(): return False, f"'{k.title()}' is required."
        try:
            float(d.get("monthly_fee", 0)); float(d.get("advance_paid", 0))
        except ValueError: return False, "Monthly Fee and Advance must be numbers."
        try: bd = int(d.get("billing_day", 5))
        except ValueError: return False, "Billing Day must be a number."
        if not (1 <= bd <= 31): return False, "Billing Day must be 1–31."
        dd = d.get("fee_due_date","").strip()
        if dd and not parse_date(dd): return False, "Due Date must be YYYY-MM-DD or blank."
        if d.get("occupation") not in ("Student","Working"): return False, "Occupation must be Student or Working."
        return True, ""

    # ------------- payments & dialogs -------------
    def add_payment_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select Row","Select a student first."); return
        sid = self.tree.item(sel[0], "values")[0]
        PaymentDialog(self.root, sid, on_submit=self._save_payment)

    def _save_payment(self, sid, p):
        if not parse_date(p["paid_on"]):
            messagebox.showerror("Validation Error","Date must be YYYY-MM-DD."); return
        try: amt = float(p["amount"])
        except ValueError:
            messagebox.showerror("Validation Error","Amount must be a number."); return
        if amt <= 0:
            messagebox.showerror("Validation Error","Amount must be > 0."); return
        conn = get_conn(); cur = conn.cursor()
        cur.execute("INSERT INTO payments(student_id, paid_on, amount, method, note) VALUES (?,?,?,?,?)",
                    (sid, p["paid_on"], amt, p["method"], p["note"]))
        conn.commit(); conn.close()
        self.refresh_table()
        messagebox.showinfo("Success","Payment added.")

    def _fetch_payments(self, sid):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT id, paid_on, amount, method, note FROM payments WHERE student_id=? ORDER BY paid_on DESC, id DESC", (sid,))
        rows = cur.fetchall(); conn.close(); return rows

    def view_payments_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select Row","Select a student first."); return
        sid = self.tree.item(sel[0], "values")[0]
        row = self._fetch_student_full(sid)
        pays = self._fetch_payments(sid)
        PaymentsDialog(self.root, row, pays,
                       on_add=lambda: PaymentDialog(self.root, sid, on_submit=self._save_payment))

    def open_bio_selected(self):
        sel = self.tree.selection()
        if not sel: return
        sid = self.tree.item(sel[0], "values")[0]
        row = self._fetch_student_full(sid)
        pays = self._fetch_payments(sid)
        charges_total = self._sum_charges(sid)
        BioDialog(self.root, row, pays, charges_total)

    # ------------- export/backup -------------
    def export_csv(self):
        path = filedialog.asksaveasfilename(title="Export Students CSV", defaultextension=".csv",
                                            filetypes=[("CSV","*.csv"),("All files","*.*")])
        if not path: return
        try:
            import csv
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ID","Name","Roll","Room","Contact","Status","Next Due","Paid Total","Due"])
                for iid in self.tree.get_children():
                    w.writerow(self.tree.item(iid, "values"))
            messagebox.showinfo("Exported", f"CSV saved:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def backup_db(self):
        path = filedialog.asksaveasfilename(title="Backup DB",
                                            initialfile="hostel_students_backup.db",
                                            defaultextension=".db",
                                            filetypes=[("SQLite DB","*.db"),("All files","*.*")])
        if not path: return
        try:
            shutil.copy(DB_PATH, path)
            messagebox.showinfo("Backup Complete", f"Database copied to:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

# --------------------------- dialogs ------------------------------------------
class StudentDialog:
    def __init__(self, parent, title, on_submit, initial=None):
        self.on_submit = on_submit
        self.initial = initial or {}

        self.top = Toplevel(parent); self.top.title(title); self.top.transient(parent); self.top.grab_set()
        root = ttk.Frame(self.top, padding=16, style="Card.TFrame")
        root.grid(row=0, column=0, sticky="nsew")
        self.top.rowconfigure(0, weight=1)
        self.top.columnconfigure(0, weight=1)

        self.name = StringVar(value=self.initial.get("name",""))
        self.roll = StringVar(value=self.initial.get("roll",""))
        self.room = StringVar(value=self.initial.get("room",""))
        self.contact = StringVar(value=self.initial.get("contact",""))
        self.monthly_fee = StringVar(value=str(self.initial.get("monthly_fee",0.0)))
        self.advance_paid = StringVar(value=str(self.initial.get("advance_paid",0.0)))
        self.cnic = StringVar(value=self.initial.get("cnic",""))
        self.address = StringVar(value=self.initial.get("address",""))
        self.fee_due_date = StringVar(value=self.initial.get("fee_due_date",""))
        self.billing_day = StringVar(value=str(self.initial.get("billing_day",5)))
        self.police_registered = StringVar(value="Yes" if self.initial.get("police_registered", False) else "No")
        self.occupation = StringVar(value=self.initial.get("occupation","Student"))

        for r in range(12): root.rowconfigure(r, weight=1)
        for c in range(4): root.columnconfigure(c, weight=1)

        ttk.Label(root, text="Name").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.name).grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Roll Number").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.roll).grid(row=1, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Room Number").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.room).grid(row=2, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Contact").grid(row=3, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.contact).grid(row=3, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="CNIC").grid(row=4, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.cnic).grid(row=4, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Address").grid(row=5, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.address).grid(row=5, column=1, sticky="ew", padx=6, pady=6)

        ttk.Label(root, text="Monthly Fee").grid(row=0, column=2, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.monthly_fee).grid(row=0, column=3, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Advance Paid").grid(row=1, column=2, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.advance_paid).grid(row=1, column=3, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Billing Day (1–31)").grid(row=2, column=2, sticky="e", padx=6, pady=6)
        ttk.Combobox(root, textvariable=self.billing_day, values=[str(i) for i in range(1,32)], state="readonly").grid(row=2, column=3, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Next Due (YYYY-MM-DD)").grid(row=3, column=2, sticky="e", padx=6, pady=6)
        ttk.Entry(root, textvariable=self.fee_due_date).grid(row=3, column=3, sticky="ew", padx=6, pady=6)

        ttk.Label(root, text="Police Registration").grid(row=4, column=2, sticky="e", padx=6, pady=6)
        ttk.Combobox(root, textvariable=self.police_registered, values=["Yes","No"], state="readonly").grid(row=4, column=3, sticky="ew", padx=6, pady=6)
        ttk.Label(root, text="Occupation").grid(row=5, column=2, sticky="e", padx=6, pady=6)
        ttk.Combobox(root, textvariable=self.occupation, values=["Student","Working"], state="readonly").grid(row=5, column=3, sticky="ew", padx=6, pady=6)

        btns = ttk.Frame(root, style="Card.TFrame")
        btns.grid(row=11, column=0, columnspan=4, pady=(10,0))
        ttk.Button(btns, text="Save", style="Accent.TButton", command=self.submit).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Cancel", command=self.top.destroy).grid(row=0, column=1, padx=6)

        self.top.update_idletasks()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        W, H = 980, 620
        x, y = (sw - W)//2, (sh - H)//2
        self.top.geometry(f"{W}x{H}+{x}+{y}")

    def submit(self):
        data = {
            "name": self.name.get().strip(),
            "roll": self.roll.get().strip(),
            "room": self.room.get().strip(),
            "contact": self.contact.get().strip(),
            "monthly_fee": float((self.monthly_fee.get() or "0").replace(",","")),
            "advance_paid": float((self.advance_paid.get() or "0").replace(",","")),
            "cnic": self.cnic.get().strip(),
            "address": self.address.get().strip(),
            "fee_due_date": self.fee_due_date.get().strip(),
            "billing_day": int(self.billing_day.get() or "5"),
            "police_registered": self.police_registered.get()=="Yes",
            "occupation": self.occupation.get().strip() or "Student",
        }
        if self.on_submit: self.on_submit(data)
        self.top.destroy()

class PaymentDialog:
    def __init__(self, parent, sid, on_submit):
        self.sid = sid; self.on_submit = on_submit
        self.top = Toplevel(parent); self.top.title("Add Payment"); self.top.transient(parent); self.top.grab_set()
        frm = ttk.Frame(self.top, padding=14, style="Card.TFrame")
        frm.grid(row=0, column=0, sticky="nsew")
        self.top.rowconfigure(0, weight=1); self.top.columnconfigure(0, weight=1)

        self.date = StringVar(value=today_iso())
        self.amount = StringVar(value="0")
        self.method = StringVar(value="Cash")
        self.note = StringVar(value="")

        for r in range(4): frm.rowconfigure(r, weight=1); frm.columnconfigure(1, weight=1)
        ttk.Label(frm, text="Paid On (YYYY-MM-DD)").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(frm, textvariable=self.date).grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(frm, text="Amount").grid(row=1, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(frm, textvariable=self.amount).grid(row=1, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(frm, text="Method").grid(row=2, column=0, sticky="e", padx=6, pady=6)
        ttk.Combobox(frm, textvariable=self.method, values=["Cash","Bank","Online","Other"], state="readonly").grid(row=2, column=1, sticky="ew", padx=6, pady=6)
        ttk.Label(frm, text="Note").grid(row=3, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(frm, textvariable=self.note).grid(row=3, column=1, sticky="ew", padx=6, pady=6)

        btns = ttk.Frame(frm, style="Card.TFrame"); btns.grid(row=4, column=0, columnspan=2, pady=(8,0))
        ttk.Button(btns, text="Save Payment", style="Accent.TButton", command=self.submit).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Cancel", command=self.top.destroy).grid(row=0, column=1, padx=6)

        self.top.update_idletasks()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        W, H = 540, 260; x, y = (sw-W)//2, (sh-H)//2
        self.top.geometry(f"{W}x{H}+{x}+{y}")

    def submit(self):
        data = {"paid_on": self.date.get().strip(),
                "amount": self.amount.get().strip(),
                "method": self.method.get().strip(),
                "note": self.note.get().strip()}
        if self.on_submit: self.on_submit(self.sid, data)
        self.top.destroy()

class PaymentsDialog:
    def __init__(self, parent, row, payments, on_add=None):
        (sid,name,roll,room,contact,st,monthly_fee,adv,cnic,address,next_due,bd,
         police,occupation) = row
        self.top = Toplevel(parent); self.top.title(f"Payments • {name} ({roll})"); self.top.transient(parent); self.top.grab_set()
        root = ttk.Frame(self.top, padding=14, style="Card.TFrame")
        root.grid(row=0, column=0, sticky="nsew")
        self.top.rowconfigure(0, weight=1); self.top.columnconfigure(0, weight=1)

        info = ttk.LabelFrame(root, text="Student")
        info.grid(row=0, column=0, sticky="ew")
        info.columnconfigure(0, weight=1)
        ttk.Label(info, text=f"Name: {name}  •  Roll: {roll}  •  Room: {room}").grid(row=0, column=0, sticky="w")
        ttk.Label(info, text=f"Police: {'Yes' if police else 'No'}  •  Occupation: {occupation}").grid(row=1, column=0, sticky="w")
        ttk.Label(info, text=f"Next Due: {next_due or '—'} ({weekday(next_due) if next_due else '—'})  •  Monthly Fee: {fm(monthly_fee)}").grid(row=2, column=0, sticky="w")

        wrap = ttk.LabelFrame(root, text="Payments")
        wrap.grid(row=1, column=0, sticky="nsew", pady=(6,0))
        root.rowconfigure(1, weight=1); root.columnconfigure(0, weight=1)
        cols = ("id","when","weekday","amount","method","note")
        tv = ttk.Treeview(wrap, columns=cols, show="headings")
        for c,t in zip(cols,["ID","Paid On","Day","Amount","Method","Note"]): tv.heading(c, text=t)
        tv.column("id", width=60, anchor="center"); tv.column("when", width=120, anchor="center")
        tv.column("weekday", width=110, anchor="center"); tv.column("amount", width=120, anchor="e")
        tv.column("method", width=120, anchor="center"); tv.column("note", width=360)
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tv.yview); tv.configure(yscroll=vsb.set)
        tv.grid(row=0, column=0, sticky="nsew"); vsb.grid(row=0, column=1, sticky="ns")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)

        total_paid = adv
        for pid, paid_on, amount, method, note in payments:
            total_paid += (amount or 0.0)
            tv.insert("", END, values=(pid, paid_on, weekday(paid_on), fm(amount), method, note or ""))

        chg_total = self._sum_charges(sid)
        due = max(chg_total - total_paid, 0.0)
        foot = ttk.Frame(root); foot.grid(row=2, column=0, sticky="ew", pady=(6,0))
        ttk.Label(foot, text=f"Charges to Date: {fm(chg_total)}   •   Advance: {fm(adv)}   •   Total Paid: {fm(total_paid)}   •   Due: {fm(due)}").grid(row=0, column=0, sticky="w")

        btns = ttk.Frame(root); btns.grid(row=3, column=0, sticky="e")
        if on_add: ttk.Button(btns, text="Add Payment", style="Accent.TButton", command=on_add).grid(row=0, column=0, padx=6)
        ttk.Button(btns, text="Close", command=self.top.destroy).grid(row=0, column=1, padx=6)

        self.top.update_idletasks()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        W, H = 900, 640; x, y = (sw-W)//2, (sh-H)//2
        self.top.geometry(f"{W}x{H}+{x}+{y}")

    def _sum_charges(self, sid):
        conn = get_conn(); cur = conn.cursor()
        cur.execute("SELECT COALESCE(SUM(amount),0) FROM charges WHERE student_id=?", (sid,))
        s = cur.fetchone()[0] or 0.0; conn.close(); return s

class BioDialog:
    def __init__(self, parent, row, payments, charges_total):
        (sid,name,roll,room,contact,st,monthly_fee,adv,cnic,address,next_due,bd,
         police,occupation) = row
        self.top = Toplevel(parent); self.top.title(f"Bio Data • {name}"); self.top.transient(parent); self.top.grab_set()
        root = ttk.Frame(self.top, padding=16, style="Card.TFrame")
        root.grid(row=0, column=0, sticky="nsew")
        self.top.rowconfigure(0, weight=1); self.top.columnconfigure(0, weight=1)

        paid_total = (adv or 0.0) + sum((p[2] or 0.0) for p in payments)
        due = max((charges_total or 0.0) - paid_total, 0.0)

        items = [
            ("ID", sid), ("Name", name), ("Roll", roll), ("Room", room),
            ("Contact", contact), ("CNIC", cnic or "—"), ("Address", address or "—"),
            ("Police Registration", "Yes" if police else "No"),
            ("Occupation", occupation),
            ("Monthly Fee", fm(monthly_fee or 0)), ("Advance Paid", fm(adv or 0)),
            ("Charges to Date", fm(charges_total or 0)),
            ("Total Paid (Adv+Pay)", fm(paid_total)), ("Due", fm(due)),
            ("Status", st),
            ("Next Due", (next_due or "—") + (f" ({weekday(next_due)})" if next_due else "")),
        ]
        for i,(k,v) in enumerate(items):
            ttk.Label(root, text=f"{k}:").grid(row=i, column=0, sticky="e", padx=6, pady=4)
            ttk.Label(root, text=str(v)).grid(row=i, column=1, sticky="w", padx=6, pady=4)

        ttk.Button(root, text="Close", command=self.top.destroy).grid(row=len(items)+1, column=0, columnspan=2, pady=8)

        self.top.update_idletasks()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        W, H = 760, 700; x, y = (sw-W)//2, (sh-H)//2
        self.top.geometry(f"{W}x{H}+{x}+{y}")

# --------------------------- entry point --------------------------------------
def main():
    # Use ttkbootstrap's dark theme so ttk widgets render dark consistently
    root = ttkb.Window(themename="darkly")  # Swapped from tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App(root)
    root.mainloop()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        messagebox.showerror("Fatal Error", str(e))
        sys.exit(1)
