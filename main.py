"""SimpleTool: Windows tweaks. System overview, privacy, system, File Explorer, context menu."""
import collections
import ctypes
import datetime
import gc
import json
import os
import platform
import queue
import subprocess
import sys
import threading
import time
import traceback
import tkinter as tk
import tkinter.filedialog as filedialog
import tkinter.font as tkfont
import urllib.parse
from ctypes import wintypes
from tkinter import ttk

import diagnostics
import engine
import i18n
import limiter
import packages_page
import programs
import services
import space_page
import startup
import storeapps
import terms
import theme
import tray
import tweaks
import sysinfo
import uninstaller
import updater
import updates
import whatsnew
from theme import C, CATEGORY_COLORS, lerp, mix
from widgets import (Animator, Card, CheckBox, Flow, GradientButton, Meter, Pill, ProgressBar, Ring, ScanRings,
                     Segmented, Spinner, Stepper, Toast, Toggle, descendants, ease_in_out, fade_in, round_points)

VERSION = "0.17"
SUPPORT_EMAIL = "service@blagotech.uk"  # bug reports and questions
UPDATE_CHECK_EVERY = datetime.timedelta(days=1)  # the automatic check, unless turned off in Help
UPDATE_LOOK_MS = 3 * 3600 * 1000  # how often it is looked at whether the check is due
BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "assets", "app.ico")
PAGES = ["overview", "diagnostics"] + tweaks.CATEGORIES + ["programs", "packages", "startup", "space", "memory", "snapshots"]
TRAY_OPEN, TRAY_LIMITER, TRAY_EXIT = 1, 2, 3  # tray icon menu items
SELECTABLE = ("applied", "partial", "not_applied", "unknown")
REVERTIBLE = ("applied", "partial", "unknown")
# The colored bar along the left edge of a card: the states of a tweak and the severities of a finding that get one
STATE_ACCENTS = {"applied": "ok", "partial": "warn", "unknown": "warn"}
SEVERITY_ACCENTS = {"problem": "bad", "warning": "warn", "info": "accent"}
SERVICE_ACCENTS = {"on": "accent", "unknown": "warn"}
SCAN_STEPS = ["services", "tasks", "registry"]
MIN_SCAN_SECONDS = 1.0  # the scan screen does not flash even if everything is read instantly
# Content column: header, list and footer share the same edges; in a wide window the column is centered
CONTENT_MAX = 1000
GUTTER = 32
MISSING_SUMMARY = 3  # from this many items missing on the PC they collapse into one line
GLOW_WIDTH = 900
LANGUAGE_CODES = {"en": "EN", "ru": "RU", "uk": "UA"}
INSTALLED_VISIBLE = 15  # this many installed programs are shown at once, the rest behind the "Show all" button
DIAG_ITEMS = 15  # lines under a troubleshooting finding; the rest are counted

# Icons from the Segoe Fluent Icons / Segoe MDL2 Assets font
ICONS = {"overview": "", "privacy": "", "system": "", "explorer": "", "context": "",
         "telemetry": "", "location": "", "performance": "", "gaming": "", "security": "",
         "globe": "", "palette": "", "shield": "", "down": "", "up": "",
         "warning": "", "check": "", "circle": "", "unknown": "", "dash": "",
         "info": "", "refresh": "", "dots": "", "snapshots": "", "folder": "", "memory": "",
         "add": "", "apps": "", "help": "",
         "diagnostics": "", "speed": "", "drive": "", "bug": ""}
ICONS["programs"] = ICONS["apps"]
ICONS["startup"] = ""  # LightningBolt
ICONS["packages"] = "\uE7B8"  # Package
ICONS["space"] = ICONS["drive"]
ICONS["taskbar"] = ""  # Task View
ICONS["search"] = ""
ICONS["star"] = ""  # FavoriteStarFill
ICONS["live"] = ""  # Stopwatch: the live tests
# The icon of each group of troubleshooting checks
GROUP_ICONS = {"performance": "speed", "storage": "drive", "stability": "bug", "security": "shield", "live": "live"}
PROGRAM_ICON = 32  # px of a program's own icon in the list, before scaling


def status_color(state):
    return {"applied": C["ok"], "partial": C["warn"], "not_applied": C["muted"], "unknown": C["warn"],
            "unavailable": C["dim"], "admin": C["warn"], "checking": C["dim"]}[state]


def service_color(state):
    return {"on": C["accent"], "off": C["muted"], "missing": C["dim"], "unknown": C["warn"]}[state]


def severity_color(severity):
    return {"problem": C["bad"], "warning": C["warn"], "info": C["accent"], "ok": C["ok"], "unknown": C["dim"]}[severity]


settings_unread = False  # the file is there but could not be read: nothing is written over it


def load_settings():
    global settings_unread
    path = os.path.join(engine.data_dir(), "settings.json")

    def read():
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    settings_unread = False
    try:
        settings = engine.when_free(read)
        return settings if isinstance(settings, dict) else {}
    except (FileNotFoundError, ValueError):
        return {}
    except OSError:
        settings_unread = True
        return {}


def save_settings(settings):
    if settings_unread:
        return
    try:
        engine.write_json(os.path.join(engine.data_dir(), "settings.json"), settings)
    except OSError:
        pass


def error_log_path():
    return os.path.join(engine.data_dir(), "error.log")


def log_error(text):
    """Appends an error to error.log: a windowed exe has no console to print it to."""
    try:
        path = error_log_path()
        if os.path.exists(path) and os.path.getsize(path) > 512 * 1024:  # the log stays small
            os.replace(path, path + ".old")
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"--- {datetime.datetime.now():%Y-%m-%d %H:%M:%S}  SimpleTool {VERSION}  "
                    f"Windows {platform.version()}\n{text.rstrip()}\n")
    except OSError:
        pass


def effect_keys(effects):
    """Text keys for what applied changes still need: an Explorer restart has been done, a PC restart covers signing
    out."""
    keys = ["after_explorer"] if "explorer" in effects else []
    if "restart" in effects:
        keys.append("after_restart")
    elif "signout" in effects:
        keys.append("after_signout")
    return keys


def settle_effects(effects):
    """Restarts Explorer when the changes need it. Returns (what they still need: a set for effect_keys, an error or
    None); Explorer that was not restarted leaves the user to sign out."""
    if "explorer" not in effects:
        return effects, None
    error = None
    try:
        restarted = engine.restart_explorer()
    except OSError as exc:
        restarted, error = False, str(exc)
    return effects if restarted else effects - {"explorer"} | {"signout"}, error


def relaunch_as_admin():
    """Restarts the program as administrator. Returns the ShellExecute code (above 32 means success)."""
    if getattr(sys, "frozen", False):
        exe, args = sys.executable, sys.argv[1:]
        # Not BASE_DIR: the new copy must not hold this copy's temporary folder, or it cannot be deleted on exit
        folder = os.path.dirname(sys.executable)
        # The new copy gets this environment when Windows does not ask for consent (UAC off): it must unpack
        # itself anew rather than take itself for part of this copy (see updater)
        os.environ.update(updater.fresh_environment({}))
    else:
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        exe = pythonw if os.path.exists(pythonw) else sys.executable
        args = [os.path.abspath(sys.argv[0])] + sys.argv[1:]
        folder = BASE_DIR
    return ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, subprocess.list2cmdline(args), folder, 1)


def collect_scan(report=lambda step: None):
    """Reads the system state. report(step) is called after each step for the scan screen."""
    result = {"services": services.scan()}
    report("services")
    result["ctx"] = engine.Context()
    report("tasks")
    result["checks"] = {t.id: engine.check(t, result["ctx"]) for t in tweaks.TWEAKS}
    report("registry")
    # For the overview: how many programs are installed and start at sign-in (registry only, a few milliseconds)
    try:
        result["programs"] = len(uninstaller.installed_programs())
        entries = startup.entries(impact=[])
        result["startup"] = (sum(entry.enabled for entry in entries), len(entries))
    except Exception:  # two numbers of the overview: an odd entry of some program must not cost the whole scan
        log_error(traceback.format_exc())
    return result


class App(packages_page.PackagesPage, space_page.SpacePage):
    ICONS = ICONS  # for the pages in their own modules
    log_error = staticmethod(log_error)

    def __init__(self, root, instance=None):
        self.root = root
        self.instance = instance  # tray.SingleInstance: starting SimpleTool again shows this window
        self.admin = engine.is_admin()
        self.other_account = engine.other_account()  # started with another account's password: (it, signed in)
        self.error_shown = False  # an unexpected error is shown once per session, every one goes to error.log
        self.checking_updates = False
        self.update_asked = False  # the user waits for the answer of the check that is running
        self.available_update = None  # what a check found: shown as a dot on Help and an Update item in its menu
        root.report_callback_exception = self.report_error
        self.settings = load_settings()
        lang = self.settings.get("lang")
        self.lang = lang if lang in i18n.TEXTS else i18n.detect_language()
        theme.use(self.settings.get("theme", "navy"))
        self.scale = root.winfo_fpixels("1i") / 96
        self.animator = Animator(root)
        self.tweak_by_id = {t.id: t for t in tweaks.TWEAKS}
        self.page = "overview"
        self.selected = set()
        self.expanded = set()
        self.scan = None          # result of the last scan (collect_scan)
        self.scan_done = set()
        self.scan_started = 0.0
        self.busy = True
        self.message = ("checking", {})
        self.hovered = None
        self.cards, self.service_cards, self.page_cards, self.wraps = {}, {}, [], []
        self.diag_cards = {}
        self.action_buttons = []  # (button, needs administrator rights) — disabled while the window is busy
        self.snapshots = engine.list_snapshots()
        self.diag = None          # troubleshooting findings; the check runs the first time its page is opened
        self.diag_time = None
        self.diag_running = False
        self.diag_done = set()
        self.content_width = self.px(700)
        self.jobs = queue.Queue()
        self.acting = False       # applying, reverting or restoring is in progress: exiting is not allowed
        self.hidden = False       # the window is hidden to the tray
        self.tray = None
        self.mem = {}
        self.installed = None     # [(process, title)] of programs installed on the PC; found once in the background
        self.installed_sizes = {}  # how much memory the running ones used at the time of the search
        self.show_all_installed = False
        self.programs = None      # [uninstaller.Program] of the Programs page; read in the background when it opens
        self.programs_loading = False
        self.programs_again = self.store_again = False  # the list changed while it was being read
        self.fresh_counts = {}    # numbers of a scan newer than the lists of programs and startup entries
        self.programs_gone = []   # (program, leftovers, date) of programs removed without SimpleTool
        self.program_locations = {}  # registry key of a program -> (its folder, its exe or None), when known
        self.program_selected = set()  # registry keys of the programs ticked to be uninstalled together
        self.program_boxes = {}  # registry key -> CheckBox of the page
        self.program_icons = {}   # registry key of a program -> PhotoImage of its own icon
        self.program_rows = []    # (program, card) of the page, to filter and sort without rebuilding it
        self.program_query = ""
        self.program_search = None  # the variable of the search field
        self.program_entry = None   # the search field itself, while the page has one
        self.program_sort = "name"
        self.startup = None       # [startup.Entry] of the Startup page; read in the background when it opens
        self.startup_loading = False
        self.startup_filter = "all"
        self.startup_rows = []    # (entry, card) of the page, to filter without rebuilding it
        self.startup_icons = {}   # entry key -> PhotoImage of its program's icon
        self.search_query = ""    # the text of the sidebar's search field: the "search" page lists matching tweaks
        self.search_return = "overview"  # the page to go back to when the search field is cleared
        self.search_job = None
        self.open_menu = None     # the drop-down menu opened last
        self.slide_offset = 0     # px the page content is still below its place while it slides in
        self.program_source = "desktop"  # the Programs page shows "desktop" programs or Microsoft "store" apps
        self.store_apps = None    # [storeapps.StoreApp] of this account; read the first time the Store view opens
        self.store_loading = False
        self.store_blocked = False  # SimpleTool runs as another account: the apps it would list are not the user's
        self.store_selected = set()  # keys of the Store apps ticked to be removed together
        self.store_icons = {}     # key of a Store app -> PhotoImage of its logo
        self.init_packages()
        self.init_space()
        # Tk objects may only be deleted from the window thread, but the cyclic garbage collector runs in whichever
        # thread is allocating memory, such as the limiter thread. So only poll() collects garbage
        gc.disable()
        self.limiter = limiter.Limiter()
        self.limiter.start()
        self.setup_fonts()
        self.build()
        self.bind_keys()
        self.start_scan()
        self.poll()
        self.memory_tick()
        self.update_tray()
        if instance:
            instance.listen(lambda: self.post(self.show_window))
        root.bind("<Destroy>", self.on_destroy, add="+")
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        # What's new: shown once after an update. A first run (no terms accepted yet) is not an update
        seen = self.settings.get("seen_version")
        self.whats_new = whatsnew.since(seen, VERSION) if seen != VERSION and (seen or self.settings.get("terms")) else []
        if seen != VERSION:
            self.settings["seen_version"] = VERSION
            save_settings(self.settings)
        if self.settings.get("terms") != terms.VERSION:
            root.after(300, lambda: self.show_terms(first_run=True))
        else:
            root.after(600, self.startup_dialogs)
        self.start_jobs = [root.after(1500, self.remove_previous_exe)]
        self.update_job = root.after(4000, self.daily_update_check)

    def bind_keys(self):
        """F5 reads the page again, Ctrl+A ticks every tweak of the page, Esc leaves the search."""
        def typing():
            return isinstance(self.root.focus_get(), tk.Entry)

        def refresh(event):
            action = {"overview": self.rescan, "diagnostics": self.rescan_diagnostics,
                      "programs": self.reload_program_list, "startup": lambda: self.load_startup(force=True),
                      "packages": self.reload_packages, "space": self.start_space}
            action.get(self.page, self.rescan)()

        def select_all(event):
            if not typing() and (self.page in tweaks.CATEGORIES or self.page == "search"):
                self.select_all()

        def escape(event):
            if self.page == "search" and not self.dialog_open():
                self.search_var.set("")

        self.root.bind("<F5>", refresh)
        self.root.bind("<Control-a>", select_all)
        self.root.bind("<Control-A>", select_all)
        self.root.bind("<Escape>", escape)

        def other_layout(event):
            """Ctrl with a letter while a Russian or Ukrainian layout is on: Tk does not know the key by its Latin
            letter, so neither these shortcuts nor copy and paste in a field would work. The key itself is the same."""
            if event.keysym.isascii() and len(event.keysym) == 1 or event.state & 0x20000:  # Latin, or Alt is held
                return
            edit = {65: "<<SelectAll>>", 67: "<<Copy>>", 86: "<<Paste>>", 88: "<<Cut>>"}.get(event.keycode)
            if edit and isinstance(event.widget, (tk.Entry, tk.Text)):
                event.widget.event_generate(edit)
            elif isinstance(event.widget, tk.Misc) and event.widget.winfo_toplevel() is self.root:
                if event.keycode == 65:
                    select_all(event)
                elif event.keycode == 70:
                    self.focus_search()

        self.other_layout = other_layout
        self.root.bind_all("<Control-KeyPress>", other_layout, add="+")

    def dialog_open(self):
        return any(isinstance(w, tk.Toplevel) and w.winfo_viewable() for w in self.root.winfo_children())

    # --- Appearance ---

    def px(self, n):
        return int(round(n * self.scale))

    def setup_fonts(self):
        families = set(tkfont.families(self.root))
        icons = "Segoe Fluent Icons" if "Segoe Fluent Icons" in families else "Segoe MDL2 Assets"
        # Windows 11's Segoe UI Variable Text is cut for small sizes and reads crisper than Segoe UI; Windows 10 has
        # only Segoe UI. One size step up for the small texts: 9 pt was hard to read on a large screen
        text = "Segoe UI Variable Text" if "Segoe UI Variable Text" in families else "Segoe UI"
        semibold = next((name for name in ("Segoe UI Variable Text Semibold", "Segoe UI Semibold") if name in families),
                        "Segoe UI")
        mono = "Cascadia Mono" if "Cascadia Mono" in families else "Consolas"
        self.fonts = {
            "brand": (semibold, 14), "title": (semibold, 20), "h2": (semibold, 12), "dialog": (semibold, 14),
            "number": (semibold, 22), "nav": (text, 11), "nav_active": (semibold, 11),
            "body": (text, 11), "small": (text, 10), "small_bold": (semibold, 10), "pill": (semibold, 9),
            "button": (semibold, 11), "mono": (mono, 10),
            "icon": (icons, 13), "icon_small": (icons, 10), "icon_tiny": (icons, 7), "icon_big": (icons, 20),
            "icon_scan": (icons, 26),
        }

    def setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.layout("Brand.Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
            ("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
        style.configure("Brand.Vertical.TScrollbar", troughcolor=C["bg"], background=C["raised"], bordercolor=C["bg"],
                        lightcolor=C["raised"], darkcolor=C["raised"], arrowsize=self.px(8), gripcount=0, relief="flat")
        style.map("Brand.Vertical.TScrollbar", background=[("pressed", C["primary"]), ("active", C["border_hover"])])

    def save_settings(self):
        save_settings(self.settings)

    def t(self, key, **kw):
        return i18n.TEXTS[self.lang]["ui"][key].format(**kw)

    def text(self, section, key):
        return i18n.TEXTS[self.lang][section][key]

    def pointer_inside(self, widget):
        target = self.root.winfo_containing(*self.root.winfo_pointerxy())
        while target is not None:
            if target is widget:
                return True
            target = target.master
        return False

    def wrap(self, label, offset, least=200):
        """Wraps a label to the content column width minus offset, but not narrower than least."""
        self.wraps.append((label, offset, self.px(least)))
        label.configure(wraplength=max(self.px(least), self.content_width - offset))

    def notify(self, text, color, icon):
        """A notification at the right edge of the content column."""
        right = self.column()[1]
        self.toaster.show(text, color, icon, margin=self.root.winfo_width() - (self.main.winfo_x() + right))

    def link(self, parent, text, command, font="small_bold", color=None):
        color = color or C["accent"]
        label = tk.Label(parent, text=text, font=self.fonts[font], fg=color, bg=parent.cget("bg"), cursor="hand2")
        label.bind("<Button-1>", lambda e: command())
        label.bind("<Enter>", lambda e: self.animator.color(("link", id(label)), lambda c: label.configure(fg=c),
                                                            label.cget("fg"), C["text"], 0.15))
        label.bind("<Leave>", lambda e: self.animator.color(("link", id(label)), lambda c: label.configure(fg=c),
                                                            label.cget("fg"), color, 0.2))
        return label

    # --- Window layout ---

    def build(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.title("SimpleTool")
        self.root.configure(bg=C["bg"])
        self.setup_styles()
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.build_sidebar()
        self.build_main()
        self.toaster = Toast(self.root, self.animator, self.scale, self.fonts)
        self.show_page(self.page, animate=False)

    def build_sidebar(self):
        px = self.px
        side = tk.Frame(self.root, bg=C["side"], width=px(284))  # the longest page name and its counter at 11 pt
        side.grid(row=0, column=0, sticky="ns")
        side.pack_propagate(False)
        tk.Frame(side, bg=C["side_border"], width=1).pack(side="right", fill="y")

        brand = tk.Frame(side, bg=C["side"])
        brand.pack(fill="x", padx=px(20), pady=(px(22), px(18)))
        names = tk.Frame(brand, bg=C["side"])
        names.pack(side="left")
        tk.Label(names, text="SimpleTool", font=self.fonts["brand"], fg=C["side_text"], bg=C["side"], bd=0).pack(anchor="w")
        maker = tk.Frame(names, bg=C["side"])
        maker.pack(anchor="w")
        for text, font, color in ((self.t("by") + " ", "small", C["side_dim"]), ("blago", "small_bold", C["side_text"]),
                                  ("tech", "small_bold", "#5FB4FF")):
            tk.Label(maker, text=text, font=self.fonts[font], fg=color, bg=C["side"], bd=0, padx=0).pack(side="left")

        self.build_search(side)
        nav = tk.Frame(side, bg=C["side"])
        nav.pack(fill="x", padx=px(12))
        self.nav = {}
        for page in PAGES:
            item = tk.Frame(nav, bg=C["side"], cursor="hand2")
            item.pack(fill="x", pady=px(2))
            icon = tk.Label(item, text=ICONS[page], font=self.fonts["icon"], bg=C["side"], width=2)
            icon.pack(side="left", padx=(px(12), px(6)), pady=px(9))
            # The counter is packed before the name so a long name does not run into it
            count = tk.Label(item, text="", font=self.fonts["small"], fg=C["side_dim"], bg=C["side"])
            count.pack(side="right", padx=(px(6), px(12)))
            name = tk.Label(item, text=self.text("categories", page)[0], bg=C["side"], anchor="w")
            name.pack(side="left", fill="x", expand=True)
            parts = (item, icon, count, name)
            # Until the window is shown the item height is unknown: the indicator is placed once the item gets its size
            item.bind("<Configure>", lambda e, p=page: self.move_indicator(False) if p == self.page else None, add="+")
            for widget in parts:
                widget.bind("<Button-1>", lambda e, p=page: self.show_page(p))
                widget.bind("<Enter>", lambda e, p=page: self.hover_nav(p, True))
                widget.bind("<Leave>", lambda e, p=page, w=item: None if self.pointer_inside(w) else self.hover_nav(p, False))
            self.nav[page] = {"item": item, "icon": icon, "count": count, "name": name, "parts": parts}
        self.indicator = tk.Frame(nav, bg=CATEGORY_COLORS[self.page], width=px(3))
        self.nav_fit = (px(9), True)  # the gap above and below each menu item, and whether the beta note is shown
        side.bind("<Configure>", lambda e: self.fit_sidebar(e.height), add="+")

        bottom = tk.Frame(side, bg=C["side"])
        bottom.pack(side="bottom", fill="x", padx=px(20), pady=(0, px(20)))  # left edge lines up with the logo
        color = C["ok"] if self.admin else C["warn"]
        if C["name"] == "light":  # the sidebar is dark in every theme
            color = "#34D8A8" if self.admin else "#F0B783"
        chip = Card(bottom, self.scale, fill=mix(color, C["side"], 0.14), border=mix(color, C["side"], 0.4), radius=10, pad=3)
        chip.pack(anchor="w")
        parts = [tk.Label(chip.body, text=ICONS["shield"], font=self.fonts["icon_small"], fg=color, bg=chip.fill),
                 tk.Label(chip.body, text=self.t("admin_yes" if self.admin else "admin_no"), font=self.fonts["small_bold"],
                          fg=color, bg=chip.fill)]
        parts[0].pack(side="left", padx=(px(8), px(6)), pady=px(4))
        parts[1].pack(side="left", padx=(0, px(10)))
        if not self.admin:
            for widget in [chip, chip.body] + parts:
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", lambda e: self.show_admin_dialog())
        # Version with a note about the test status
        version = tk.Frame(bottom, bg=C["side"])
        version.pack(anchor="w", pady=(px(12), 0))
        tk.Label(version, text="v" + VERSION, font=self.fonts["small"], fg=C["side_dim"], bg=C["side"]).pack(side="left")
        beta = Pill(version, self.fonts["pill"], self.scale, self.animator)
        beta.set(self.t("beta"), "#F0B783", animate=False)
        beta.pack(side="left", padx=(px(8), 0))
        self.beta_note = tk.Label(bottom, text=self.t("beta_note"), font=self.fonts["small"], fg=C["side_dim"],
                                  bg=C["side"], anchor="w", justify="left", wraplength=px(220))
        self.beta_note.pack(fill="x", pady=(px(6), 0))
        self.terms_link = self.link(bottom, self.t("terms_link"), self.show_terms, font="small", color=C["side_dim"])
        self.terms_link.pack(anchor="w", pady=(px(4), 0))
        self.side_parts = (brand, bottom)

    def build_search(self, side):
        """A search field for the tweaks of every page, under the logo."""
        px = self.px
        fill, border = mix("#FFFFFF", C["side"], 0.06), mix("#FFFFFF", C["side"], 0.14)
        self.search_box, box = self.rounded_field(side, fill, border, focus="#5FB4FF")
        self.search_box.pack(fill="x", padx=px(20), pady=(0, px(14)))
        tk.Label(box, text=ICONS["search"], font=self.fonts["icon_small"], fg=C["side_dim"], bg=fill).pack(
            side="left", padx=(px(10), 0))
        self.search_var = tk.StringVar(value=self.search_query)  # the window is built again for a new language
        self.search_entry = entry = tk.Entry(box, textvariable=self.search_var, font=self.fonts["small"],
                                             fg=C["side_text"], bg=fill, relief="flat", insertbackground=C["side_text"],
                                             highlightthickness=0)
        entry.pack(side="left", fill="x", expand=True, ipady=px(4), padx=(px(8), px(8)))
        self.focus_border(self.search_box, entry)
        # The hint lies over the empty field and lets clicks through to it
        self.search_hint = tk.Label(box, text=self.t("search_hint"), font=self.fonts["small"], fg=C["side_dim"],
                                    bg=fill, cursor="xterm")
        if not self.search_query:
            self.search_hint.place(in_=entry, x=0, rely=0.5, anchor="w")
        self.search_hint.bind("<Button-1>", lambda e: entry.focus_set())
        self.search_var.trace_add("write", lambda *args: self.search_changed())
        entry.bind("<Escape>", lambda e: self.search_var.set(""))
        self.root.bind("<Control-f>", lambda e: self.focus_search())
        self.root.bind("<Control-F>", lambda e: self.focus_search())

    def focus_search(self):
        self.search_entry.focus_set()
        self.search_entry.select_range(0, "end")

    def search_changed(self):
        query = self.search_var.get()
        if query:
            self.search_hint.place_forget()
        else:
            self.search_hint.place(in_=self.search_entry, x=0, rely=0.5, anchor="w")
        if self.search_job:
            self.root.after_cancel(self.search_job)
        # The page is built once the typing pauses, not for every letter
        self.search_job = self.root.after(160, self.run_search)

    def run_search(self):
        self.search_job = None
        query = " ".join(self.search_var.get().split())
        if query == self.search_query and (self.page == "search") == bool(query):
            return
        self.search_query = query
        if query:
            if self.page != "search":
                self.search_return = self.page
            self.show_page("search", animate=self.page != "search")
        elif self.page == "search":
            self.show_page(self.search_return)

    def search_matches(self, query):
        """The tweaks whose name, short text or details contain every word of the query, case aside. The English
        texts count in every language: Windows' own names (Widgets, Bing, Task View) are often known in English."""
        words = query.casefold().split()
        found = []
        for tweak in tweaks.TWEAKS:
            texts = self.text("tweaks", tweak.id) + (i18n.TEXTS["en"]["tweaks"][tweak.id] if self.lang != "en" else ())
            text = " ".join(texts + (tweak.id.replace("_", " "),)).casefold()
            if all(word in text for word in words):
                found.append(tweak)
        return found

    def search_pages(self, query):
        """The pages whose name contains every word of the query: "startup" leads to the Startup page."""
        words = query.casefold().split()
        return [page for page in PAGES if all(word in self.text("categories", page)[0].casefold() for word in words)]

    def build_search_page(self):
        px = self.px
        found = self.search_matches(self.search_query)
        pages = self.search_pages(self.search_query)
        if pages:  # links to the pages the query names, above the tweaks
            row = tk.Frame(self.list_frame, bg=C["bg"])
            row.pack(fill="x", padx=px(2), pady=(0, px(12)))
            tk.Label(row, text=self.t("search_pages"), font=self.fonts["small_bold"], fg=C["muted"], bg=C["bg"]).pack(
                side="left", padx=(0, px(4)))
            for page in pages:
                chip = self.chip(row, self.text("categories", page)[0], lambda p=page: self.leave_search(p), ICONS[page],
                                 accent=True)
                chip.pack(side="left", padx=(px(8), 0))
        if not found and pages:
            return
        if not found:
            note = tk.Label(self.list_frame, text=self.t("search_none", query=self.search_query), font=self.fonts["body"],
                            fg=C["muted"], bg=C["bg"], anchor="w", justify="left")
            note.pack(fill="x", padx=px(4), pady=px(8))
            self.wrap(note, px(8))
            return
        for category in tweaks.CATEGORIES:
            items = [t for t in found if t.category == category]
            if not items:
                continue
            head = tk.Frame(self.list_frame, bg=C["bg"])
            head.pack(fill="x", padx=px(2), pady=(px(4), px(8)))
            tk.Label(head, text=ICONS[category], font=self.fonts["icon_small"], fg=CATEGORY_COLORS[category],
                     bg=C["bg"]).pack(side="left", padx=(0, px(8)))
            link = self.link(head, self.text("categories", category)[0], lambda c=category: self.leave_search(c),
                             font="small_bold", color=C["muted"])
            link.pack(side="left")
            for tweak in items:
                self.build_tweak_card(tweak)

    def leave_search(self, page):
        """Opens a page from the search results; the field is cleared."""
        self.search_return = page
        self.search_var.set("")
        self.run_search()

    def fit_sidebar(self, height):
        """In a short window the menu items move closer together, and then the note about the beta goes, so every
        page and the bottom of the sidebar stay in view."""
        px = self.px
        brand, bottom = self.side_parts
        if height <= 1:
            return
        item = next(iter(self.nav.values()))["icon"].winfo_reqheight() + 2 * px(2)  # the item's own pady
        note = self.beta_note.winfo_reqheight() + px(6)
        rest = bottom.winfo_reqheight() - (note if self.nav_fit[1] else 0)
        # The logo, the search field, their paddings, the bottom block and a gap above the chip
        fixed = brand.winfo_reqheight() + px(40) + self.search_box.winfo_reqheight() + px(14) + rest + px(36)
        levels = [(px(9), True), (px(7), True), (px(6), False), (px(4), False), (px(2), False)]
        pady, show_note = next((level for level in levels
                                if fixed + (note if level[1] else 0) + len(self.nav) * (item + 2 * level[0]) <= height),
                               levels[-1])
        if (pady, show_note) == self.nav_fit:
            return
        if pady != self.nav_fit[0]:
            for widgets in self.nav.values():
                widgets["icon"].pack_configure(pady=pady)
        if show_note != self.nav_fit[1]:
            if show_note:
                self.beta_note.pack(fill="x", pady=(px(6), 0), before=self.terms_link)
            else:
                self.beta_note.pack_forget()
        self.nav_fit = (pady, show_note)

    def build_main(self):
        px = self.px
        main = tk.Frame(self.root, bg=C["bg"])
        main.grid(row=0, column=1, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)
        self.main = main

        # Header: section color glow, title, accent bar, description, language and theme
        self.header = tk.Canvas(main, bg=C["bg"], height=px(120), highlightthickness=0, bd=0)
        self.header.grid(row=0, column=0, sticky="ew")
        self.h_glow = self.header.create_image(0, 0, anchor="nw")
        self.h_title = self.header.create_text(px(GUTTER), px(22), anchor="nw", font=self.fonts["title"], fill=C["text"])
        self.h_bar = self.header.create_image(px(GUTTER), px(66), anchor="nw",
                                              image=theme.gradient_line(px(44), px(3), C["grad_a"], C["grad_b"]))
        self.h_desc = self.header.create_text(px(GUTTER), px(80), anchor="nw", font=self.fonts["body"], fill=C["muted"])
        controls = tk.Frame(self.header, bg=C["bg"])
        # Compact buttons: help has its name, theme is an icon only, language is a code; the rest is in the menus
        help_button = self.drop_button(controls, ICONS["help"], self.t("help"), self.help_menu, badge=True)
        help_button.pack(side="left", padx=(0, px(8)))
        self.help_badge = help_button.badge
        self.paint_update_badge()
        self.drop_button(controls, ICONS["palette"], None, self.theme_menu).pack(side="left", padx=(0, px(8)))
        self.drop_button(controls, ICONS["globe"], LANGUAGE_CODES[self.lang], self.language_menu).pack(side="left")
        self.h_controls = self.header.create_window(0, 0, window=controls, anchor="e")
        self.controls = controls
        self.links = tk.Frame(self.header, bg=C["bg"])
        self.h_links = self.header.create_window(0, 0, window=self.links, anchor="se")
        main.bind("<Configure>", self.layout)

        # Scrolling list
        holder = tk.Frame(main, bg=C["bg"])
        holder.grid(row=1, column=0, sticky="nsew")
        self.canvas = tk.Canvas(holder, bg=C["bg"], highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(holder, orient="vertical", command=self.canvas.yview, style="Brand.Vertical.TScrollbar")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, px(6)), pady=px(2))
        self.canvas.pack(side="left", fill="both", expand=True)
        self.list_frame = tk.Frame(self.canvas, bg=C["bg"])
        self.list_window = self.canvas.create_window(0, 0, window=self.list_frame, anchor="nw")
        self.list_frame.bind("<Configure>", lambda e: self.update_scrollregion())
        self.canvas.bind("<Configure>", self.layout)
        self.root.bind_all("<MouseWheel>", self.on_wheel)

        # Footer: activity indicator, message, buttons
        footer = tk.Frame(main, bg=C["surface"])
        footer.grid(row=2, column=0, sticky="ew")
        tk.Frame(footer, bg=C["border"], height=1).pack(fill="x")
        inner = tk.Frame(footer, bg=C["surface"])
        inner.pack(fill="x", padx=px(GUTTER), pady=px(14))
        self.footer_inner = inner
        self.apply_button = GradientButton(inner, self.t("apply"), self.apply_selected, self.fonts["button"], self.scale,
                                           self.animator)
        self.apply_button.pack(side="right")
        self.revert_button = GradientButton(inner, self.t("revert"), self.revert_selected, self.fonts["button"], self.scale,
                                            self.animator, primary=False)
        self.revert_button.pack(side="right", padx=(0, px(10)))
        # On the Programs page the footer acts on the ticked programs (update_footer swaps the pairs)
        self.program_remove_button = GradientButton(inner, self.t("prog_batch_remove"), self.confirm_batch_uninstall,
                                                    self.fonts["button"], self.scale, self.animator)
        self.program_clear_button = GradientButton(inner, self.t("clear"), self.clear_program_selection,
                                                   self.fonts["button"], self.scale, self.animator, primary=False)
        # And on the Packages page on the ticked updates
        self.updates_button = GradientButton(inner, self.t("upd_update_selected"), self.confirm_updates,
                                             self.fonts["button"], self.scale, self.animator)
        self.updates_clear_button = GradientButton(inner, self.t("clear"), self.clear_updates, self.fonts["button"],
                                                   self.scale, self.animator, primary=False)
        self.spinner = Spinner(inner, px(18), self.scale)
        self.message_label = tk.Label(inner, font=self.fonts["body"], fg=C["muted"], bg=C["surface"], anchor="w",
                                      justify="left")
        self.message_label.pack(side="left", fill="x", expand=True)

    def drop_button(self, parent, icon, label, build_menu, badge=False):
        """A button with a drop-down menu (help, theme, language). With badge, card.badge is a dot that is empty
        until something in the menu wants attention."""
        px = self.px
        card = Card(parent, self.scale, fill=C["surface"], border=C["border"], radius=10, pad=3)
        parts = [tk.Label(card.body, text=icon, font=self.fonts["icon_small"], fg=C["accent"], bg=card.fill)]
        parts[0].pack(side="left", padx=(px(10), px(6)), pady=px(5))
        if label:
            parts.append(tk.Label(card.body, text=label, font=self.fonts["small_bold"], fg=C["text"], bg=card.fill))
            parts[-1].pack(side="left", padx=(0, px(2)))
        if badge:
            card.badge = tk.Label(card.body, text="", font=self.fonts["small_bold"], fg=C["ok"], bg=card.fill)
            card.badge.pack(side="left", padx=(px(4), 0))
            parts.append(card.badge)
        parts.append(tk.Label(card.body, text=ICONS["down"], font=self.fonts["icon_tiny"], fg=C["muted"], bg=card.fill))
        parts[-1].pack(side="left", padx=(px(4), px(10)))

        def popup(event):
            if self.open_menu:  # the one opened before
                self.open_menu.destroy()
            menu = self.open_menu = build_menu()
            menu.tk_popup(card.winfo_rootx(), card.winfo_rooty() + card.winfo_height() + px(4))

        def border(color):
            self.animator.color(("drop", id(card)), card.set_border, card.border, color, 0.18)

        for widget in [card, card.body] + parts:
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", popup)
            widget.bind("<Enter>", lambda e: border(C["accent"]))
            widget.bind("<Leave>", lambda e: None if self.pointer_inside(card) else border(C["border"]))
        return card

    def menu(self, title):
        menu = tk.Menu(self.root, tearoff=False, bg=C["surface"], fg=C["text"], activebackground=C["primary"],
                       activeforeground="#FFFFFF", disabledforeground=C["dim"], selectcolor=C["accent"],
                       font=self.fonts["body"], bd=0)
        menu.add_command(label=title, state="disabled")
        return menu

    def popup_menu(self, title, items, current, command):
        menu = self.menu(title)
        menu.add_separator()
        variable = tk.StringVar(menu, value=current)
        for value, label in items:
            menu.add_radiobutton(label=label, value=value, variable=variable, command=lambda v=value: command(v))
        menu.variable = variable  # keep a reference so the garbage collector does not collect the variable
        return menu

    def help_menu(self):
        menu = self.menu(f"SimpleTool {VERSION} {self.t('beta').lower()}")
        menu.add_separator()
        if self.available_update:
            info = self.available_update
            menu.add_command(label="● " + self.t("update_install_menu", version=info["version"]),
                             command=lambda: self.show_update(info))
        for key, command in (("update_link", self.check_updates), ("whatsnew_link", self.show_whats_new),
                             ("report_link", self.show_report), ("terms_link", self.show_terms)):
            menu.add_command(label=self.t(key), command=command)
        menu.add_separator()
        daily = tk.BooleanVar(menu, value=self.settings.get("auto_update_check", True))
        menu.add_checkbutton(label=self.t("update_daily"), variable=daily,
                             command=lambda: self.set_daily_check(daily.get()))
        menu.variable = daily  # keep a reference so the garbage collector does not collect the variable
        return menu

    def language_menu(self):
        return self.popup_menu(self.t("language"), i18n.LANGUAGES, self.lang, self.set_language)

    def theme_menu(self):
        items = [(name, self.text("themes", name)) for name in theme.THEMES]
        return self.popup_menu(self.t("theme"), items, C["name"], self.set_theme)

    def column(self):
        """Left and right edges of the content column in main area coordinates."""
        width = self.main.winfo_width()
        gutter = self.px(GUTTER)
        content = max(self.px(320), min(width - 2 * gutter, self.px(CONTENT_MAX)))
        left = max(gutter, (width - content) // 2)
        return left, left + content

    def scroll_to(self, y):
        """Scrolls the list to y pixels from its top, or as far as the list now goes."""
        self.list_frame.update_idletasks()
        self.update_scrollregion()
        total, visible = self.list_frame.winfo_height(), self.canvas.winfo_height()
        if total > visible > 1:
            self.canvas.yview_moveto(min(y, total - visible) / total)

    def update_scrollregion(self):
        # The scroll region starts at zero, not at the content bbox: otherwise Tk shifts the view
        # and eats the column margin
        self.canvas.configure(scrollregion=(0, 0, self.canvas.winfo_width(), self.list_frame.winfo_height()))

    def layout(self, event=None):
        """Aligns the header, list and footer to the content column."""
        width = self.main.winfo_width()
        if width <= 1:
            return
        left, right = self.column()
        self.content_width = right - left
        self.canvas.coords(self.list_window, left, self.slide_offset)
        self.canvas.itemconfigure(self.list_window, width=self.content_width)
        self.update_scrollregion()
        for label, offset, least in self.wraps:
            try:
                label.configure(wraplength=max(least, self.content_width - offset))
            except tk.TclError:
                pass
        self.footer_inner.pack_configure(padx=(left, width - right))
        # The footer message wraps instead of running under the buttons shown on this page; a page without them gives
        # the message the whole width
        shown = [b for b in (self.apply_button, self.revert_button, self.program_remove_button,
                             self.program_clear_button, self.updates_button, self.updates_clear_button)
                 if b.winfo_manager()]
        taken = sum(b.winfo_reqwidth() + self.px(10) for b in shown) + self.px(40)
        self.message_label.configure(wraplength=max(self.px(160), self.content_width - taken))
        self.layout_header()

    def layout_header(self):
        px = self.px
        if self.header.winfo_width() <= 1:
            return
        left, right = self.column()
        self.header.coords(self.h_glow, left + px(140) - px(GLOW_WIDTH) // 2, 0)  # glow center is above the title
        self.header.coords(self.h_title, left, px(22))
        title = self.header.bbox(self.h_title)
        self.header.coords(self.h_bar, left + 1, title[3] + px(6))
        self.header.coords(self.h_desc, left, title[3] + px(20))
        # Theme and language buttons are centered on the title line
        self.header.coords(self.h_controls, right, (title[1] + title[3]) / 2)
        # The description sits below the buttons, so it shares its line only with the links on the right
        links = self.links.winfo_reqwidth()
        self.header.itemconfigure(self.h_desc, width=max(px(240), right - left - links - px(24)))
        bottom = self.header.bbox(self.h_desc)[3]
        self.header.coords(self.h_links, right, bottom + px(1))
        height = bottom + px(18)
        if int(float(self.header.cget("height"))) != height:
            self.header.configure(height=height)

    # --- Navigation ---

    def hover_nav(self, page, inside):
        self.hovered_nav = page if inside else None
        if page != self.page:
            parts = self.nav[page]["parts"]
            target = C["side_hover"] if inside else C["side"]
            self.animator.color(("nav", page), lambda c: [w.configure(bg=c) for w in parts],
                                parts[0].cget("bg"), target, 0.16)

    def paint_nav(self):
        for page, widgets in self.nav.items():
            active = page == self.page
            self.animator.cancel(("nav", page))
            for widget in widgets["parts"]:
                widget.configure(bg=C["side_active"] if active else C["side"])
            widgets["icon"].configure(fg=CATEGORY_COLORS[page] if active else C["side_muted"])
            widgets["name"].configure(fg=C["side_text"] if active else C["side_muted"],
                                      font=self.fonts["nav_active" if active else "nav"])
        self.update_nav_counts()

    def installed_count(self):
        """How many programs are installed, None when not known yet: by the list or by a scan made after it."""
        fresh = self.fresh_counts.get("programs")
        if fresh is not None or self.programs is None:
            return fresh
        return len(self.programs)

    def startup_counts(self):
        """(how many programs start at sign-in, of how many entries), (None, None) when not known yet."""
        fresh = self.fresh_counts.get("startup")
        if fresh or self.startup is None:
            return fresh or (None, None)
        return sum(e.enabled for e in self.startup), len(self.startup)

    def update_nav_counts(self):
        # The memory limiter shows the number of programs it keeps within limits instead of a counter
        active = [r for r in self.limiter.snapshot()["config"]["rules"] if r["enabled"]] if self.limiter.active() else []
        self.nav["memory"]["count"].configure(text=str(len(active)) if active else "", fg=C["side_muted"])
        # Troubleshooting: how many findings need attention, red if one of them is a problem
        found = diagnostics.counts(self.diag or [])
        attention = found["problem"] + found["warning"]
        light = C["name"] == "light"  # the sidebar is dark in every theme
        color = ("#FCA5A5" if light else C["bad"]) if found["problem"] else ("#F0B783" if light else C["warn"])
        self.nav["diagnostics"]["count"].configure(text=str(attention) if attention else "", fg=color)
        # Programs: how many are installed, once the list has been read
        self.nav["programs"]["count"].configure(text=str(self.installed_count() or "") if self.programs else "",
                                                fg=C["side_dim"])
        # Startup: how many programs start at sign-in, of all the entries
        self.nav["startup"]["count"].configure(
            text="{}/{}".format(*self.startup_counts()) if self.startup else "", fg=C["side_dim"])
        # Packages: how many components programs lack
        missing = len((self.found_components or {}).get("missing", []))
        self.nav["packages"]["count"].configure(text=str(missing) if missing else "",
                                                fg="#F0B783" if light else C["warn"])
        own = ("memory", "diagnostics", "programs", "startup", "packages", "space")  # counted above
        if not self.scan:
            for page, widgets in self.nav.items():
                if page not in own:
                    widgets["count"].configure(text="")
            return
        for page, widgets in self.nav.items():
            if page in own:
                continue
            if page == "overview":
                problems = sum(self.unknown_reasons().values())
                widgets["count"].configure(text="!" if problems else "", fg=C["warn"] if C["name"] != "light" else "#F0B783")
                continue
            if page == "snapshots":
                widgets["count"].configure(text=str(len(self.snapshots)) if self.snapshots else "", fg=C["side_dim"])
                continue
            # The counter shows the real system state, even if a tweak cannot be changed without rights
            statuses = self.status_map()
            items = [t for t in tweaks.TWEAKS if t.category == page]
            applied = sum(statuses.get(t.id) == "applied" for t in items)
            widgets["count"].configure(text=f"{applied}/{len(items)}", fg=C["side_dim"])

    def move_indicator(self, animate=True):
        px = self.px
        if self.page not in self.nav:  # the search page has no menu item
            self.animator.cancel("indicator")
            self.indicator.place_forget()
            return
        item = self.nav[self.page]["item"]
        if animate:
            self.root.update_idletasks()
        y, height = item.winfo_y() + px(8), max(item.winfo_height() - px(16), px(12))
        color = CATEGORY_COLORS[self.page]
        info = self.indicator.place_info()
        self.indicator.lift()
        if animate and info:
            start_y, start_h, start_color = float(info["y"]), float(info["height"]), self.indicator.cget("bg")

            def step(t):
                self.indicator.place_configure(y=start_y + (y - start_y) * t, height=start_h + (height - start_h) * t)
                self.indicator.configure(bg=lerp(start_color, color, t))

            self.animator.animate("indicator", 0.32, step)
        else:
            self.animator.cancel("indicator")  # a slide still running would carry it back to the page it was going to
            self.indicator.configure(bg=color)
            self.indicator.place(x=0, y=y, width=px(3), height=height)

    def show_page(self, page, animate=True, keep_scroll=False):
        """keep_scroll: the same page built again (a list read again) stays where it was scrolled to."""
        top = self.canvas.canvasy(0) if keep_scroll and page == self.page else 0
        self.animator.cancel("scroll")  # a scroll still running would go on in the new page
        if page != self.page and not self.busy:
            self.message = None  # it was about what was done on the other page
        self.page = page
        if page == "search":
            name, desc = self.t("search_title"), self.t("search_desc", query=self.search_query)
        else:
            name, desc = self.text("categories", page)
        self.header.itemconfigure(self.h_title, text=name)
        self.header.itemconfigure(self.h_desc, text=desc)
        strength = 0.18 if C["name"] == "light" else 0.26
        self.header.itemconfigure(self.h_glow, image=theme.glow(self.px(GLOW_WIDTH), self.px(190), CATEGORY_COLORS[page],
                                                                C["bg"], strength, step=max(2, round(2 * self.scale))))
        for widget in self.links.winfo_children():
            widget.destroy()
        if page == "overview":
            self.link(self.links, self.t("rescan"), self.rescan).pack(side="left")
        elif page == "snapshots":
            self.link(self.links, self.t("snap_folder"), lambda: os.startfile(engine.snapshots_dir())).pack(side="left")
        elif page == "memory":
            self.link(self.links, self.t("mem_pick"), self.pick_running).pack(side="left")
        elif page == "diagnostics":
            self.link(self.links, self.t("rescan"), self.rescan_diagnostics).pack(side="left")
        elif page == "programs":
            if os.path.isdir(os.path.join(engine.data_dir(), "uninstalled")):
                self.link(self.links, self.t("prog_saved"), self.open_saved_leftovers).pack(side="left",
                                                                                            padx=(0, self.px(16)))
            self.link(self.links, self.t("act_updates"), lambda: self.open_tool("updates")).pack(
                side="left", padx=(0, self.px(16)))
            self.link(self.links, self.t("prog_reload"), self.reload_program_list).pack(side="left")
        elif page == "startup":
            self.link(self.links, self.t("startup_settings"), lambda: self.shell_open("ms-settings:startupapps")).pack(
                side="left", padx=(0, self.px(16)))
            self.link(self.links, self.t("prog_reload"), lambda: self.load_startup(force=True)).pack(side="left")
        elif page == "packages":
            if self.package_view == "missing":
                self.link(self.links, self.t("comp_add_folder"), self.add_component_folder).pack(
                    side="left", padx=(0, self.px(16)))
            read = {"missing": self.found_components, "updates": self.updates, "windows": self.offers}
            if read[self.package_view] is not None:
                self.link(self.links, self.t("pkg_reload"), self.reload_packages).pack(side="left")
        elif page == "space":
            if self.space_drive in self.space_reports and not self.space_running:
                self.link(self.links, self.t("space_start", drive=self.space_drive), self.start_space).pack(
                    side="left")
        else:
            actions = [("select_all", self.select_all), ("clear", self.clear_selection)]
            if any(t.category == page and t.id in tweaks.RECOMMENDED for t in tweaks.TWEAKS):
                actions.insert(0, ("recommended", self.select_recommended))
            for key, action in actions:
                self.link(self.links, self.t(key), action).pack(side="left", padx=(self.px(16), 0))
        if animate:
            for item, color in ((self.h_title, C["text"]), (self.h_desc, C["muted"])):
                self.animator.color(("header", item), lambda c, i=item: self.header.itemconfigure(i, fill=c),
                                    C["bg"], color, 0.35)

        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.cards, self.service_cards, self.page_cards, self.wraps = {}, {}, [], []
        self.diag_cards = {}
        self.action_buttons = []
        self.mem = {}
        self.progress = None
        if page == "overview":
            self.build_overview()
        elif page == "snapshots":
            self.build_snapshots_page()
        elif page == "memory":
            self.build_memory_page()
        elif page == "diagnostics":
            self.build_diagnostics_page()
        elif page == "programs":
            self.build_programs_page()
        elif page == "startup":
            self.build_startup_page()
        elif page == "packages":
            self.build_packages_page()
        elif page == "space":
            self.build_space_page()
        elif page == "search":
            self.build_search_page()
        else:
            self.build_tweak_page(page)
        tk.Frame(self.list_frame, bg=C["bg"], height=self.px(12)).pack()
        self.canvas.yview_moveto(0)
        if top:
            self.root.after_idle(lambda: self.scroll_to(top))  # after the layout of the new page
        self.paint_nav()
        self.root.after_idle(self.layout)
        self.root.after_idle(lambda: self.move_indicator(animate))
        self.update_footer()
        if animate:
            self.reveal()

    def reveal(self):
        """The page slides up into its place while its cards fade in one after another."""
        start = self.px(18)

        def slide(t):
            self.slide_offset = round(start * (1 - t))
            self.canvas.coords(self.list_window, self.canvas.coords(self.list_window)[0], self.slide_offset)

        slide(0.0)
        self.animator.animate("slide", 0.36, slide)
        for i, card in enumerate(self.page_cards):
            delay = min(i, 14) * 0.035
            fade_in(self.animator, ("fade", id(card)), descendants(card), delay=delay)
            self.animator.color(("cardborder", id(card)), card.set_border, C["bg"], card.border, 0.4, delay=delay)

    # --- System overview ---

    def build_overview(self):
        if self.scan is None:
            self.scan_rows = self.build_scan_panel(ICONS["overview"], self.t("scan_title"), self.t("scan_text"),
                                                   [(step, self.t("scan_" + step)) for step in SCAN_STEPS],
                                                   self.scan_done)
            return
        self.build_summary()
        self.build_callout()
        for group in services.GROUPS:
            self.section_head(ICONS[group], self.text("groups", group))
            for svc_group, name, tweak_id in services.SERVICES:
                if svc_group == group and name in self.scan["services"]:  # a failed scan has no services
                    self.service_cards[name] = self.build_service_card(name, tweak_id)

    def section_head(self, icon, text):
        """A heading for a group of cards."""
        head = tk.Frame(self.list_frame, bg=C["bg"])
        head.pack(fill="x", padx=(self.px(18), 0), pady=(self.px(18), self.px(8)))
        tk.Label(head, text=icon, font=self.fonts["icon_small"], fg=C["accent"], bg=C["bg"]).pack(side="left")
        tk.Label(head, text=text, font=self.fonts["small_bold"], fg=C["muted"], bg=C["bg"]).pack(
            side="left", padx=(self.px(8), 0))

    def build_scan_panel(self, icon, title, text, steps, done):
        """Rings and the list of steps while something is being read. Returns {step: (glyph, label)}."""
        px = self.px
        card = Card(self.list_frame, self.scale, radius=16, pad=8)
        card.pack(fill="x")
        body = card.body
        rings = ScanRings(body, px(150), self.scale, icon, self.fonts["icon_scan"])
        rings.pack(pady=(px(18), px(6)))
        rings.start()
        tk.Label(body, text=title, font=self.fonts["dialog"], fg=C["text"], bg=card.fill).pack()
        tk.Label(body, text=text, font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                 wraplength=px(440), justify="center").pack(pady=(px(4), px(14)))
        holder = tk.Frame(body, bg=card.fill)
        holder.pack(pady=(0, px(22)))
        rows = {}
        for step, name in steps:
            row = tk.Frame(holder, bg=card.fill)
            row.pack(anchor="w", pady=px(3))
            finished = step in done
            glyph = tk.Label(row, text=ICONS["check"] if finished else ICONS["dots"], font=self.fonts["icon_small"],
                             fg=C["ok"] if finished else C["dim"], bg=card.fill, width=2)
            glyph.pack(side="left")
            label = tk.Label(row, text=name, font=self.fonts["body"], fg=C["text"] if finished else C["muted"],
                             bg=card.fill)
            label.pack(side="left", padx=(px(6), 0))
            rows[step] = (glyph, label)
        self.page_cards = [card]
        return rows

    def mark_step(self, rows, step):
        """A step of the scan panel is done: its dots turn into a green check."""
        if step in rows:
            glyph, label = rows[step]
            try:
                glyph.configure(text=ICONS["check"])
                self.animator.color(("step", step), lambda c: glyph.configure(fg=c), C["dim"], C["ok"], 0.3)
                self.animator.color(("steplabel", step), lambda c: label.configure(fg=c), C["muted"], C["text"], 0.3)
            except tk.TclError:
                pass

    def build_summary(self):
        px = self.px
        infos = list(self.scan["services"].values())
        counts = collections.Counter(info.state for info in infos)
        unknown = sum(self.unknown_reasons().values())  # the same number as in the tips block below
        applied = sum(status == "applied" for status in self.status_map().values())
        self.build_tiles([("summary_on", counts["on"], None, C["accent"], ICONS["check"]),
                          ("summary_off", counts["off"], None, C["muted"], ICONS["circle"]),
                          ("summary_missing", counts["missing"], None, C["dim"], ICONS["dash"]),
                          ("summary_unknown", unknown, None, C["warn"] if unknown else C["dim"], ICONS["unknown"]),
                          ("summary_tweaks", applied, len(tweaks.TWEAKS), C["ok"], ICONS["overview"])])
        # The PC at a glance: each tile opens its page
        if self.diag is None:
            diag = ("glance_diag_none", None, None, C["dim"], ICONS["diagnostics"], "diagnostics")
        else:
            found = diagnostics.counts(self.diag)
            attention = found["problem"] + found["warning"]
            diag = ("glance_diag", attention, None,
                    C["bad"] if found["problem"] else C["warn"] if attention else C["ok"], ICONS["diagnostics"],
                    "diagnostics")
        programs, (on, total) = self.installed_count(), self.startup_counts()
        self.build_tiles([diag,
                          ("glance_programs", programs, None, CATEGORY_COLORS["programs"], ICONS["programs"],
                           "programs"),
                          ("glance_startup", on, total or None, CATEGORY_COLORS["startup"], ICONS["startup"],
                           "startup")], top=px(8))

    def build_tiles(self, tiles, top=0):
        """A row of tiles with numbers that count up: [(text key, number, total or None, color, icon[, page])]. A tile
        in a live color (not the grey of an empty count) is tinted with it; a tile with a total shows the share as a
        ring; a tile with a page opens it. A number not known yet is shown as a dash."""
        px = self.px
        row = tk.Frame(self.list_frame, bg=C["bg"])
        row.pack(fill="x", pady=(top, px(4)))
        for i, (key, value, total, color, icon, *page) in enumerate(tiles):
            # Tiles sit in even columns of equal width, gaps are separate narrow columns between them:
            # padding inside a column would make every tile except the first narrower. The tile with a ring is a
            # third wider: the number and the ring need the room
            row.columnconfigure(2 * i, weight=4 if total else 3, uniform="tile")
            if i:
                row.columnconfigure(2 * i - 1, minsize=px(8))
            live = color not in (C["muted"], C["dim"])
            card = Card(row, self.scale, radius=14, pad=6, fill=mix(color, C["surface"], 0.1) if live else None,
                        border=mix(color, C["surface"], 0.4) if live else None)
            card.grid(row=0, column=2 * i, sticky="nsew")
            body = card.body
            top = tk.Frame(body, bg=card.fill)
            top.pack(fill="x", padx=px(12), pady=(px(8), 0))
            number = tk.Label(top, text="0" if value is not None else "—", font=self.fonts["number"], fg=color,
                              bg=card.fill)
            number.pack(side="left")
            if total and value is not None:
                side = Ring(top, px(44), self.scale, self.animator, self.fonts["pill"])
                side_pack = {"side": "right", "anchor": "n", "pady": (px(2), 0)}
                side.set(value / total, delay=0.15 + i * 0.07)
            else:
                side = tk.Label(top, text=icon, font=self.fonts["icon_small"], fg=mix(color, card.fill, 0.7), bg=card.fill)
                side_pack = {"side": "right", "anchor": "n", "pady": (px(6), 0)}
            side.pack(**side_pack)
            # bd and padx are 0: then the wrap width matches the text area width and the line is not clipped
            caption = tk.Label(body, text=self.t(key), font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                               anchor="w", justify="left", wraplength=px(110), bd=0, padx=0)
            caption.pack(fill="x", padx=px(12), pady=(0, px(10)))

            def fit_tile(event, caption=caption, side=side, side_pack=side_pack, number=number):
                caption.configure(wraplength=max(px(60), event.width - px(24)))
                # On a narrow tile the icon or ring hides so it does not overlap the number
                if event.width < px(118 if isinstance(side, tk.Label) else 136):
                    side.pack_forget()
                elif not side.winfo_ismapped():
                    side.pack(**side_pack, before=number)

            body.bind("<Configure>", fit_tile)

            def count_up(t, label=number, value=value, total=total):
                shown = round(value * t)
                label.configure(text=f"{shown}/{total}" if total else str(shown))

            if value is not None:
                self.animator.animate(("count", key), 0.9, count_up, delay=0.15 + i * 0.07)
            if page:
                for widget in [card] + list(descendants(card)):
                    widget.configure(cursor="hand2")
                    widget.bind("<Button-1>", lambda e, target=page[0]: self.show_page(target))
                self.hover_border(card)
            self.page_cards.append(card)

    def unknown_reasons(self):
        """Reasons why something could not be checked, and how often each one occurred."""
        reasons = collections.Counter()
        if not self.scan:
            return reasons
        for info in self.scan["services"].values():
            if info.state == "unknown" and info.reason:
                reasons[info.reason] += 1
        for status, rows in self.scan["checks"].values():
            for reason in {reason for _, _, reason in rows if reason and reason != "missing"}:
                reasons[reason] += 1
        return reasons

    def build_callout(self):
        px = self.px
        reasons = self.unknown_reasons()
        if not reasons:
            return
        card = Card(self.list_frame, self.scale, border=mix(C["warn"], C["surface"], 0.6), radius=14, pad=6)
        card.pack(fill="x", pady=(px(10), 0))
        body = card.body
        head = tk.Frame(body, bg=card.fill)
        head.pack(fill="x", padx=px(12), pady=(px(10), 0))
        tk.Label(head, text=ICONS["warning"], font=self.fonts["icon"], fg=C["warn"], bg=card.fill).pack(side="left")
        tk.Label(head, text=self.t("unknown_title"), font=self.fonts["h2"], fg=C["text"], bg=card.fill).pack(
            side="left", padx=(px(10), 0))
        intro = tk.Label(body, text=self.t("unknown_intro"), font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                         anchor="w", justify="left")
        intro.pack(fill="x", padx=(px(40), px(12)), pady=(px(2), px(6)))
        self.wrap(intro, px(72))
        for reason, count in reasons.most_common():
            problem, tip = self.text("reasons", reason)
            line = tk.Label(body, text=f"{problem}  ×{count}", font=self.fonts["small_bold"], fg=C["text"], bg=card.fill,
                            anchor="w", justify="left")
            line.pack(fill="x", padx=(px(40), px(12)), pady=(px(4), 0))
            hint = tk.Label(body, text=tip, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w",
                            justify="left")
            hint.pack(fill="x", padx=(px(40), px(12)))
            self.wrap(line, px(72))
            self.wrap(hint, px(72))
        buttons = tk.Frame(body, bg=card.fill)
        buttons.pack(fill="x", padx=(px(40), px(12)), pady=(px(12), px(12)))
        if "access_denied" in reasons and not self.admin:
            GradientButton(buttons, self.t("admin_restart"), self.restart_as_admin, self.fonts["button"], self.scale,
                           self.animator, pad=(16, 6)).pack(side="left", padx=(0, px(8)))
        GradientButton(buttons, self.t("rescan"), self.rescan, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(16, 6)).pack(side="left")
        self.page_cards.append(card)

    def service_meta(self, info):
        if info.state == "missing":
            return self.t("service_name", name=info.name)
        start = ("start_2d" if info.start == 2 and info.delayed else
                 f"start_{info.start}" if info.start in (0, 1, 2, 3, 4) else "start_unknown")
        running = f"run_{info.running}" if info.running in range(1, 8) else "run_unknown"
        return f"{self.t('startup', start=self.t(start))}  ·  {self.t('now', state=self.t(running))}"

    def build_service_card(self, name, tweak_id):
        px = self.px
        info = self.scan["services"][name]
        title, details = self.text("services", name)
        card = Card(self.list_frame, self.scale)
        card.pack(fill="x", pady=(0, px(10)))
        if info.state in SERVICE_ACCENTS:  # a running service, or one that could not be checked
            card.set_accent(C[SERVICE_ACCENTS[info.state]])
        body = card.body
        body.columnconfigure(0, weight=1)
        title_label = tk.Label(body, text=title, font=self.fonts["h2"], bg=card.fill, anchor="w", justify="left",
                               fg=C["text"] if info.state != "missing" else C["dim"])
        title_label.grid(row=0, column=0, sticky="ew", padx=(px(12), 0), pady=(px(7), 0))
        meta = tk.Label(body, text=self.service_meta(info), font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                        anchor="w", justify="left")
        meta.grid(row=1, column=0, sticky="ew", padx=(px(12), 0), pady=(px(1), 0))
        pill = Pill(body, self.fonts["pill"], self.scale, self.animator)
        pill.grid(row=2, column=1, sticky="e", padx=px(12), pady=(px(5), px(8)))  # on the "Details" line
        pill.set(self.t("service_" + info.state), service_color(info.state), animate=False)
        self.wrap(title_label, px(172))
        self.wrap(meta, px(172))
        widgets = {"card": card}
        self.details_toggle(body, widgets, ("s", name), lambda holder: self.build_service_details(holder, info, details,
                                                                                                   tweak_id), indent=12)
        self.hover_border(card)
        self.page_cards.append(card)
        return widgets

    def build_service_details(self, holder, info, details, tweak_id):
        px = self.px
        bg = holder.cget("bg")
        inner = tk.Frame(holder, bg=bg)
        tk.Frame(inner, bg=C["border"], height=1).pack(fill="x", padx=(px(12), px(12)), pady=(0, px(10)))
        text = tk.Label(inner, text=details, font=self.fonts["body"], fg=C["text"], bg=bg, anchor="w", justify="left")
        text.pack(fill="x", padx=(px(12), px(16)))
        self.wrap(text, px(62))
        tk.Label(inner, text=self.t("service_name", name=info.name), font=self.fonts["mono"], fg=C["dim"], bg=bg,
                 anchor="w").pack(fill="x", padx=(px(12), px(16)), pady=(px(8), 0))
        if info.reason:
            problem, tip = self.text("reasons", info.reason)
            hint = tk.Label(inner, text=f"{problem} {tip}", font=self.fonts["small"], fg=C["warn"], bg=bg, anchor="w",
                            justify="left")
            hint.pack(fill="x", padx=(px(12), px(16)), pady=(px(6), 0))
            self.wrap(hint, px(62))
        if tweak_id:
            name = self.text("tweaks", tweak_id)[0]
            self.link(inner, self.t("managed_by", name=name), lambda: self.open_tweak(tweak_id)).pack(
                anchor="w", padx=(px(12), px(16)), pady=(px(8), 0))
        tk.Frame(inner, bg=bg, height=px(10)).pack()
        return inner

    def open_tweak(self, tweak_id):
        """Goes to a tweak and expands its details."""
        self.expanded.add(("t", tweak_id))
        self.show_page(self.tweak_by_id[tweak_id].category)

        def scroll():
            card = self.cards.get(tweak_id, {}).get("card")
            total = self.list_frame.winfo_height()
            if card and total > 0:
                self.canvas.yview_moveto(max(0.0, (card.winfo_y() - self.px(8)) / total))
                self.animator.color(("flash", tweak_id), card.set_border, C["accent"], C["border"], 1.2, delay=0.3)

        self.root.after(80, scroll)

    # --- Troubleshooting ---

    def build_diagnostics_page(self):
        if self.diag is None:
            if not self.diag_running:  # the first visit starts the check
                self.begin_diagnostics()
            self.diag_rows = self.build_scan_panel(ICONS["diagnostics"], self.t("diag_scan_title"),
                                                   self.t("diag_scan_text"),
                                                   [(s, self.t("diag_step_" + s)) for s in diagnostics.STEPS],
                                                   self.diag_done)
            return
        px = self.px
        found = diagnostics.counts(self.diag)
        self.build_tiles([("diag_tile_problem", found["problem"], None, C["bad"] if found["problem"] else C["dim"],
                           ICONS["warning"]),
                          ("diag_tile_warning", found["warning"], None, C["warn"] if found["warning"] else C["dim"],
                           ICONS["unknown"]),
                          ("diag_tile_info", found["info"], None, C["accent"] if found["info"] else C["dim"],
                           ICONS["info"]),
                          ("diag_tile_ok", found["ok"], None, C["ok"], ICONS["check"])])
        if self.diag_time:
            note = tk.Label(self.list_frame, text=self.t("diag_checked", time=f"{self.diag_time:%H:%M}"),
                            font=self.fonts["small"], fg=C["dim"], bg=C["bg"], anchor="w", justify="left")
            note.pack(fill="x", padx=px(18), pady=(px(6), 0))
            self.wrap(note, px(36))
        if not found["problem"] + found["warning"]:
            self.build_diag_all_clear()
        order = {check: i for i, (check, _) in enumerate(diagnostics.CHECKS)}
        for key, severities in (("diag_sec_attention", ("problem", "warning")), ("diag_sec_info", ("info",)),
                                ("diag_sec_ok", ("ok",)), ("diag_sec_unknown", ("unknown",))):
            group = sorted((f for f in self.diag if f.severity in severities),
                           key=lambda f: (diagnostics.SEVERITIES.index(f.severity), order[f.check]))
            if not group:
                continue
            icon = {"diag_sec_attention": "warning", "diag_sec_info": "info", "diag_sec_ok": "check",
                    "diag_sec_unknown": "unknown"}[key]
            self.section_head(ICONS[icon], f"{self.t(key)}  ·  {len(group)}")
            if key in ("diag_sec_ok", "diag_sec_unknown"):  # what is fine takes one line each
                self.build_finding_list(group)
                continue
            for finding in group:
                self.build_finding_card(finding)

    def build_diag_all_clear(self):
        px = self.px
        card = Card(self.list_frame, self.scale, border=mix(C["ok"], C["surface"], 0.5), radius=14, pad=6)
        card.pack(fill="x", pady=(px(10), 0))
        head = tk.Frame(card.body, bg=card.fill)
        head.pack(fill="x", padx=px(12), pady=(px(10), 0))
        tk.Label(head, text=ICONS["check"], font=self.fonts["icon"], fg=C["ok"], bg=card.fill).pack(side="left")
        tk.Label(head, text=self.t("diag_clear_title"), font=self.fonts["h2"], fg=C["text"], bg=card.fill).pack(
            side="left", padx=(px(10), 0))
        text = tk.Label(card.body, text=self.t("diag_clear_text"), font=self.fonts["small"], fg=C["muted"],
                        bg=card.fill, anchor="w", justify="left")
        text.pack(fill="x", padx=(px(40), px(12)), pady=(px(2), px(12)))
        self.wrap(text, px(72))
        self.page_cards.append(card)

    def diag_text(self, key, params):
        """A troubleshooting line with its numbers, sizes, dates and nested texts in the window's language."""
        values = {}
        for name, value in params.items():
            if isinstance(value, diagnostics.Size):
                value = self.size_text(value)
            elif isinstance(value, datetime.date):
                value = self.format_day(value)
            elif isinstance(value, float) and self.lang != "en":
                value = str(value).replace(".", ",")  # 5,6 s
            elif isinstance(value, diagnostics.Text):  # filled in with the other values, never with itself
                value = self.diag_text(value, {n: v for n, v in params.items() if not isinstance(v, diagnostics.Text)})
            values[name] = value
        return self.text("diag_lines", key).format(**values)

    def build_finding_card(self, finding):
        px = self.px
        color = severity_color(finding.severity)
        card = Card(self.list_frame, self.scale,
                    border=mix(color, C["surface"], 0.55) if finding.severity == "problem" else None)
        card.pack(fill="x", pady=(0, px(10)))
        if finding.severity in SEVERITY_ACCENTS:
            card.set_accent(C[SEVERITY_ACCENTS[finding.severity]])
        body = card.body
        body.columnconfigure(1, weight=1)
        badge = Card(body, self.scale, fill=mix(color, card.fill, 0.2), border=mix(color, card.fill, 0.45), radius=12,
                     pad=3)
        badge.grid(row=0, column=0, rowspan=2, sticky="nw", padx=px(12), pady=(px(10), 0))
        tk.Label(badge.body, text=ICONS[GROUP_ICONS[finding.group]], font=self.fonts["icon"], fg=color,
                 bg=badge.fill).pack(padx=px(7), pady=px(5))
        title = tk.Label(body, text=self.text("diag", finding.check)[0], font=self.fonts["h2"], fg=C["text"],
                         bg=card.fill, anchor="w", justify="left")
        title.grid(row=0, column=1, sticky="ew", pady=(px(9), 0))
        line = tk.Label(body, text=self.diag_text(finding.line, finding.params), font=self.fonts["small"],
                        fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        line.grid(row=1, column=1, sticky="ew", pady=(px(1), 0))
        pill = Pill(body, self.fonts["pill"], self.scale, self.animator)
        pill.grid(row=2, column=2, sticky="e", padx=px(12), pady=(px(5), px(8)))  # on the "Details" line
        pill.set(self.t("diag_" + finding.severity), color, animate=False)
        self.wrap(title, px(232))
        self.wrap(line, px(232))
        widgets = {"card": card}
        self.details_toggle(body, widgets, ("d", finding.check),
                            lambda holder: self.build_finding_details(holder, finding), column=1, indent=0)
        self.hover_border(card)
        self.page_cards.append(card)
        self.diag_cards[finding.check] = widgets

    def build_finding_list(self, findings):
        """One card with a line per finding: icon, name, result and its own Details."""
        px = self.px
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(10)))
        body = card.body
        body.columnconfigure(2, weight=1)
        # The results wrap in what the icons, the widest name and the widest Details link leave of the line
        bold = tkfont.Font(font=self.fonts["small_bold"])
        names = max(bold.measure(self.text("diag", f.check)[0]) for f in findings)
        link = max(bold.measure(self.t(key)) for key in ("details_show", "details_hide"))
        offset = names + link + px(122)
        for i, finding in enumerate(findings):
            top = 3 * i
            if i:
                tk.Frame(body, bg=C["border"], height=1).grid(row=top, column=0, columnspan=4, sticky="ew",
                                                              padx=px(12))
            color = severity_color(finding.severity)
            tk.Label(body, text=ICONS[GROUP_ICONS[finding.group]], font=self.fonts["icon_small"], fg=color,
                     bg=card.fill).grid(row=top + 1, column=0, sticky="w", padx=(px(14), px(10)), pady=px(8))
            tk.Label(body, text=self.text("diag", finding.check)[0], font=self.fonts["small_bold"], fg=C["text"],
                     bg=card.fill, anchor="w").grid(row=top + 1, column=1, sticky="w", padx=(0, px(12)))
            line = tk.Label(body, text=self.diag_text(finding.line, finding.params), font=self.fonts["small"],
                            fg=C["muted"], bg=card.fill, anchor="w", justify="left")
            line.grid(row=top + 1, column=2, sticky="ew")
            self.wrap(line, offset, least=80)  # next to a long name in a narrow window
            widgets = {"card": card}
            self.details_toggle(body, widgets, ("d", finding.check),
                                lambda holder, f=finding: self.build_finding_details(holder, f, compact=True),
                                column=3, indent=12, row=top + 1, span=4, sticky="e", pady=(6, 6))
            widgets["toggle"].master.grid_configure(padx=(px(12), px(14)))
            self.diag_cards[finding.check] = widgets
        self.page_cards.append(card)

    def build_finding_details(self, holder, finding, compact=False):
        px = self.px
        bg = holder.cget("bg")
        inner = tk.Frame(holder, bg=bg)
        # Under the name, past the badge of a card or the icon of a line
        indent = (px(44) if compact else px(66), px(16))
        tk.Frame(inner, bg=C["border"], height=1).pack(fill="x", padx=(indent[0], px(12)), pady=(0, px(10)))
        text = tk.Label(inner, text=self.text("diag", finding.check)[1], font=self.fonts["body"], fg=C["text"],
                        bg=bg, anchor="w", justify="left")
        text.pack(fill="x", padx=indent)
        self.wrap(text, px(102))
        if finding.items:
            items = tk.Frame(inner, bg=bg)
            items.pack(fill="x", padx=indent, pady=(px(10), 0))
            shown = finding.items[:DIAG_ITEMS]
            if len(finding.items) > DIAG_ITEMS:
                shown.append(("item_more", {"n": len(finding.items) - DIAG_ITEMS}))
            for key, params in shown:
                line = tk.Frame(items, bg=bg)
                line.pack(fill="x", pady=px(1))
                tk.Label(line, text="•", font=self.fonts["small_bold"], fg=severity_color(finding.severity),
                         bg=bg).pack(side="left", anchor="n")
                label = tk.Label(line, text=self.diag_text(key, params), font=self.fonts["small"], fg=C["muted"],
                                 bg=bg, anchor="w", justify="left")
                label.pack(side="left", fill="x", expand=True, padx=(px(8), 0))
                self.wrap(label, px(124))
        if finding.actions:  # at most two, so they fit on one line
            buttons = tk.Frame(inner, bg=bg)
            buttons.pack(fill="x", padx=indent, pady=(px(14), 0))
            for action in finding.actions:
                GradientButton(buttons, self.t("act_" + action), lambda a=action: self.open_tool(a),
                               self.fonts["button"], self.scale, self.animator, primary=False, pad=(14, 6)).pack(
                    side="left", padx=(0, px(8)))
        tk.Frame(inner, bg=bg, height=px(12)).pack()
        return inner

    def open_tool(self, action):
        """Opens what a finding suggests: a page of SimpleTool, a Windows settings page or a Windows tool."""
        kind, target, args = diagnostics.action_target(action)
        if kind == "page":
            if target == "packages":
                self.package_view = args or "missing"
            self.show_page(target)
            return
        if not self.shell_open(target, args):
            self.notify(self.t("diag_open_failed"), C["warn"], ICONS["warning"])

    def shell_open(self, target, args=None):
        """Opens a program, a document or a settings address the way Explorer would. False if Windows refuses."""
        try:
            return ctypes.windll.shell32.ShellExecuteW(None, "open", target, args, None, 1) > 32
        except (AttributeError, OSError):
            return False

    def begin_diagnostics(self):
        self.diag_running = True
        self.diag_done = set()
        self.diag_started = time.perf_counter()

        def step(group):
            self.jobs.put((self.on_diag_step, group))

        folders = self.component_folders()
        self.run_job(lambda: diagnostics.evaluate(diagnostics.gather(step, component_folders=folders)),
                     self.on_diag_done)
        self.update_footer()

    def rescan_diagnostics(self):
        if self.diag_running:
            return
        self.diag = None
        self.begin_diagnostics()
        self.update_nav_counts()
        if self.page == "diagnostics":
            self.show_page("diagnostics", animate=False)

    def on_diag_step(self, group):
        self.diag_done.add(group)
        if self.page == "diagnostics":
            self.mark_step(getattr(self, "diag_rows", {}), group)

    def on_diag_done(self, result):
        wait = MIN_SCAN_SECONDS - (time.perf_counter() - self.diag_started)
        if wait > 0:
            self.root.after(int(wait * 1000), lambda: self.finish_diagnostics(result))
        else:
            self.finish_diagnostics(result)

    def finish_diagnostics(self, result):
        self.diag_running = False
        if isinstance(result, Exception):
            # Nothing was read: every check says so, rather than an empty list that would look like a healthy PC
            self.diag, self.diag_time = diagnostics.evaluate({"now": datetime.datetime.now()}), None
            self.show_errors([str(result)])
        else:
            self.diag, self.diag_time = result, datetime.datetime.now()
        self.update_nav_counts()
        if self.page == "diagnostics":
            self.show_page("diagnostics")
        else:
            self.update_footer()

    # --- System snapshots ---

    def format_date(self, iso):
        try:
            moment = datetime.datetime.fromisoformat(iso)
        except (TypeError, ValueError):
            return iso or "?"
        return f"{moment.day} {moment:%b %Y, %H:%M}" if self.lang == "en" else f"{moment:%d.%m.%Y, %H:%M}"

    def build_snapshots_page(self):
        px = self.px
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(12)))
        body = card.body
        intro = tk.Label(body, text=self.t("snap_intro"), font=self.fonts["body"], fg=C["text"], bg=card.fill,
                         anchor="w", justify="left")
        intro.pack(fill="x", padx=px(12), pady=(px(12), 0))
        self.wrap(intro, px(62))
        buttons = tk.Frame(body, bg=card.fill)
        buttons.pack(fill="x", padx=px(12), pady=(px(14), 0))
        take = GradientButton(buttons, self.t("snap_create"), self.take_manual_snapshot, self.fonts["button"],
                              self.scale, self.animator, pad=(16, 7))
        take.pack(side="left")
        point = GradientButton(buttons, self.t("snap_restore_point"), self.create_restore_point, self.fonts["button"],
                               self.scale, self.animator, primary=False, pad=(16, 7))
        point.pack(side="left", padx=(px(10), 0))
        self.action_buttons += [(take, False), (point, True)]
        hint = tk.Label(body, text=self.t("snap_rp_hint"), font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                        anchor="w", justify="left")
        hint.pack(fill="x", padx=px(12), pady=(px(12), px(12) if self.admin else 0))
        self.wrap(hint, px(62))
        if not self.admin:
            note = tk.Label(body, text=self.t("snap_admin"), font=self.fonts["small_bold"], fg=C["warn"], bg=card.fill,
                            anchor="w", justify="left")
            note.pack(fill="x", padx=px(12), pady=(px(8), px(12)))
            self.wrap(note, px(62))
        self.page_cards.append(card)
        self.build_tweak_set_card()
        if not self.snapshots:
            empty = tk.Label(self.list_frame, text=self.t("snap_empty" if self.admin else "snap_empty_limited"),
                             font=self.fonts["body"], fg=C["muted"], bg=C["bg"], anchor="w", justify="left")
            empty.pack(fill="x", padx=px(18), pady=px(8))
            self.wrap(empty, px(36))
        for path, data in self.snapshots:
            self.build_snapshot_card(path, data)

    def build_snapshot_card(self, path, data):
        px = self.px
        kind = data.get("kind", "manual")
        entries = data.get("tweaks", {})
        applied = sum(entry.get("status") == "applied" for entry in entries.values())
        saved = sum(len(entry.get("ops", {})) for entry in entries.values())
        initial = kind == "initial"
        color = C["accent"] if initial else CATEGORY_COLORS["snapshots"]
        card = Card(self.list_frame, self.scale, border=mix(C["accent"], C["surface"], 0.55) if initial else None)
        card.pack(fill="x", pady=(0, px(10)))
        body = card.body
        body.columnconfigure(1, weight=1)
        badge = Card(body, self.scale, fill=mix(color, card.fill, 0.14), border=mix(color, card.fill, 0.35), radius=12, pad=3)
        badge.grid(row=0, column=0, rowspan=2, sticky="nw", padx=px(12), pady=px(10))
        tk.Label(badge.body, text=ICONS["snapshots"], font=self.fonts["icon"], fg=color, bg=badge.fill).pack(
            padx=px(7), pady=px(5))
        head = tk.Frame(body, bg=card.fill)
        head.grid(row=0, column=1, sticky="ew", pady=(px(10), 0))
        tk.Label(head, text=self.format_date(data.get("created")), font=self.fonts["h2"], fg=C["text"],
                 bg=card.fill).pack(side="left")
        pill = Pill(head, self.fonts["pill"], self.scale, self.animator)
        pill.set(self.t("kind_" + kind) if "kind_" + kind in i18n.TEXTS[self.lang]["ui"] else kind, color, animate=False)
        pill.pack(side="left", padx=(px(10), 0))
        summary = self.t("snap_summary", applied=applied, total=len(entries), ops=saved)
        info = tk.Label(body, text=(self.t("snap_initial_note") + "\n" + summary) if initial else summary,
                        font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        info.grid(row=1, column=1, sticky="ew", pady=(px(3), px(10)))
        self.wrap(info, px(312))
        actions = tk.Frame(body, bg=card.fill)
        actions.grid(row=0, column=2, rowspan=2, sticky="e", padx=px(12))
        restore = GradientButton(actions, self.t("snap_restore"), lambda: self.confirm_restore(data), self.fonts["button"],
                                 self.scale, self.animator, primary=False, pad=(14, 6))
        restore.pack(side="left")
        self.action_buttons.append((restore, True))
        if not initial:
            self.link(actions, self.t("snap_delete"), lambda: self.confirm_delete(path, data), font="small",
                      color=C["dim"]).pack(side="left", padx=(px(12), 0))
        self.hover_border(card)
        self.page_cards.append(card)

    # --- Programs ---

    def load_programs(self, force=False):
        """Reads the installed programs and their own icons in the background, then shows them."""
        self.programs_again |= force and self.programs_loading
        if self.programs_loading or (self.programs is not None and not force) or force and self.busy:
            return
        self.programs_loading = True
        size = self.px(PROGRAM_ICON)

        def work():
            found, icons, gone = uninstaller.installed_programs(), {}, []
            # Programs removed since the last time without SimpleTool: offered only when they left something
            for program, day in uninstaller.removed_elsewhere(found):
                leftovers = uninstaller.find_leftovers(program, found)
                if leftovers:
                    gone.append((program, leftovers, day))
                else:
                    uninstaller.forget(program.key)
            # Where each program is, for "Open file location": read here, not while the cards are drawn
            locations = {program.key: uninstaller.program_location(program) for program in found}
            for program in found + [entry[0] for entry in gone]:
                if program.icon:
                    try:
                        data = uninstaller.icon_png(program.icon[0], program.icon[1], size)
                    except OSError:
                        data = None
                    if data:
                        icons[program.key] = data
            return found, icons, gone, locations

        def done(result):
            self.programs_loading = False
            if self.programs is None:
                self.programs_again = False  # the first list: there was nothing to change yet
            elif self.programs_again and not self.busy:
                self.read_again()  # this list is already out of date
                return
            if isinstance(result, Exception):
                self.programs = self.programs or []
                self.show_errors([str(result)])
            else:
                self.programs, icons, self.programs_gone, locations = result
                self.fresh_counts.pop("programs", None)
                self.program_selected &= {program.key for program in self.programs}
                self.program_locations = {key: place for key, place in locations.items() if place}
                self.program_icons = {}
                for key, data in icons.items():
                    try:
                        self.program_icons[key] = tk.PhotoImage(data=data)
                    except tk.TclError:
                        pass  # an icon Tk cannot read gets the generic one
            self.update_nav_counts()
            if self.page == "programs" and self.program_source == "desktop":
                self.show_programs_again()

        self.run_job(work, done)

    def read_again(self):
        """Reads the lists once more that changed while they were being read (a second program was removed)."""
        if self.programs_again and not self.programs_loading:
            self.programs_again = False
            self.load_programs(force=True)
        if self.store_again and not self.store_loading:
            self.store_again = False
            self.load_store_apps(force=True)

    def show_programs_again(self):
        """Builds the Programs page for a list just read; someone typing in its search field goes on typing."""
        entry, place = self.program_entry, None
        try:
            if entry is not None and self.root.focus_get() is entry:
                place = entry.index("insert")
        except (KeyError, tk.TclError):  # the focus is in a menu, or the page has no field now
            pass
        self.show_page("programs", animate=False, keep_scroll=True)
        if place is not None and self.program_entry is not None:
            self.program_entry.focus_set()
            self.program_entry.icursor(place)

    def build_programs_page(self):
        px = self.px
        store = self.program_source == "store"
        self.program_rows, self.program_boxes, self.program_entry = [], {}, None
        items = self.store_apps if store else self.programs
        # Programs or Microsoft Store apps, then search, order and how many there are
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(12)))
        self.page_cards.append(card)
        source = Segmented(card.body, [("desktop", self.t("prog_source_desktop")),
                                       ("store", self.t("prog_source_store"))], self.program_source,
                           self.fonts["small_bold"], self.scale, self.animator, command=self.switch_program_source)
        source.pack(anchor="w", padx=px(12), pady=(px(12), 0))
        if items is None:
            note = tk.Label(card.body, text=self.t("store_loading" if store else "prog_loading"),
                            font=self.fonts["body"], fg=C["muted"], bg=card.fill, anchor="w")
            note.pack(fill="x", padx=px(12), pady=px(12))
            if store:
                self.load_store_apps()
            else:
                self.load_programs()
            return
        top = tk.Frame(card.body, bg=card.fill)
        top.pack(fill="x", padx=px(12), pady=(px(10), 0))
        box, field = self.rounded_field(top, C["bg"], C["border"])
        box.pack(side="left", fill="x", expand=True)
        tk.Label(field, text=ICONS["search"], font=self.fonts["icon_small"], fg=C["muted"], bg=C["bg"]).pack(
            side="left", padx=(px(10), 0))
        # Kept on the window: a variable nothing in Python refers to is deleted, and its trace with it
        self.program_search = query = tk.StringVar(value=self.program_query)
        entry = tk.Entry(field, textvariable=query, font=self.fonts["body"], fg=C["text"], bg=C["bg"], relief="flat",
                         insertbackground=C["text"], highlightthickness=0)
        entry.pack(side="left", fill="x", expand=True, ipady=px(5), padx=(px(8), px(10)))
        self.focus_border(box, entry)
        self.program_entry = entry
        query.trace_add("write", lambda *args: self.filter_programs(query.get()))
        order = Segmented(top, [("name", self.t("prog_sort_name")), ("size", self.t("prog_sort_size")),
                                ("date", self.t("prog_sort_date"))], self.program_sort, self.fonts["small_bold"],
                          self.scale, self.animator, command=self.sort_programs)
        order.pack(side="right", padx=(px(12), 0))
        self.program_count = tk.Label(card.body, text="", font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                                      anchor="w", justify="left")
        note_key = "store_note" if store else None if self.admin else "prog_admin"
        self.program_count.pack(fill="x", padx=px(12), pady=(px(10), 0 if note_key else px(12)))
        self.wrap(self.program_count, px(62))
        if note_key:
            note = tk.Label(card.body, text=self.t(note_key), font=self.fonts["small" if store else "small_bold"],
                            fg=C["muted" if store else "warn"], bg=card.fill, anchor="w", justify="left")
            note.pack(fill="x", padx=px(12), pady=(px(8), px(12)))
            self.wrap(note, px(62))
        if not store and self.programs_gone:
            self.build_gone_programs()
        # The programs go before this marker, in the chosen order
        self.program_end = tk.Frame(self.list_frame, bg=C["bg"])
        self.program_end.pack(fill="x")
        for item in items:
            self.program_rows.append((item, self.build_program_card(item, store)))
        if store and not items:
            key = "store_other_account" if self.store_blocked else "store_none"
            empty = tk.Label(self.list_frame, text=self.t(key), font=self.fonts["body"], fg=C["muted"], bg=C["bg"],
                             anchor="w", justify="left")
            empty.pack(fill="x", padx=px(18), pady=px(8))
            self.wrap(empty, px(36))
        self.arrange_programs()

    def build_gone_programs(self):
        """Programs removed through Windows' settings or their own uninstaller that left things behind."""
        px = self.px
        head = tk.Label(self.list_frame, text=self.t("prog_gone_title"), font=self.fonts["h2"], fg=C["text"],
                        bg=C["bg"], anchor="w", justify="left")
        head.pack(fill="x", padx=px(4))
        self.wrap(head, px(8))
        note = tk.Label(self.list_frame, text=self.t("prog_gone_text"), font=self.fonts["small"], fg=C["muted"],
                        bg=C["bg"], anchor="w", justify="left")
        note.pack(fill="x", padx=px(4), pady=(px(2), px(8)))
        self.wrap(note, px(8))
        for program, leftovers, day in self.programs_gone:
            card = Card(self.list_frame, self.scale, radius=12, pad=4)
            card.pack(fill="x", pady=(0, px(8)))
            card.set_accent(C["warn"])
            body = card.body
            body.columnconfigure(1, weight=1)
            self.program_icon(body, card.fill, program).grid(row=0, column=0, rowspan=2, padx=px(14), pady=px(10))
            name = tk.Label(body, text=program.name, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w",
                            justify="left")
            name.grid(row=0, column=1, sticky="ew", pady=(px(10), 0))
            self.wrap(name, px(360))
            info = tk.Label(body, text=self.t("prog_gone_info", date=self.format_day(day or datetime.date.today()),
                                              left=self.leftovers_text(leftovers)),
                            font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w", justify="left")
            info.grid(row=1, column=1, sticky="ew", pady=(px(2), px(10)))
            self.wrap(info, px(360))
            actions = tk.Frame(body, bg=card.fill)
            actions.grid(row=0, column=2, rowspan=2, sticky="e", padx=px(12))
            self.link(actions, self.t("prog_gone_hide"), lambda p=program: self.hide_gone(p), font="small",
                      color=C["dim"]).pack(side="left", padx=(0, px(14)))
            button = GradientButton(actions, self.t("prog_clean_up"),
                                    lambda p=program, items=leftovers: self.show_leftovers(p, items, gone=True),
                                    self.fonts["button"], self.scale, self.animator, primary=False, pad=(14, 6))
            button.pack(side="left")
            self.action_buttons.append((button, uninstaller.needs_admin(leftovers)))
            self.hover_border(card)
            self.page_cards.append(card)
        tk.Frame(self.list_frame, bg=C["bg"], height=px(6)).pack(fill="x")

    def leftovers_text(self, leftovers):
        """How many leftovers and how big: "6, 48 MB"; registry entries alone have no size to tell."""
        total = sum(item["size"] for item in leftovers)
        return f"{len(leftovers)}, {self.size_text(total)}" if total else str(len(leftovers))

    def hide_gone(self, program):
        """The user keeps what the program left: it is not offered again."""
        uninstaller.forget(program.key)
        self.programs_gone = [entry for entry in self.programs_gone if entry[0].key != program.key]
        self.show_page("programs", animate=False, keep_scroll=True)

    def open_program_location(self, program):
        """The program's folder in File Explorer with its exe selected, as Explorer's "Open file location" does. The
        place is checked again: the folder may have gone since the list was read."""
        place = uninstaller.program_location(program)
        if not place:
            self.notify(self.t("prog_location_missing"), C["warn"], ICONS["warning"])
            return
        folder, exe = place
        if exe:
            explorer = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "explorer.exe")
            self.shell_open(explorer, f'/select,"{exe}"')
        else:
            self.shell_open(folder)

    def open_saved_leftovers(self):
        """The folder with the .reg copies of removed registry keys and the list of everything removed."""
        folder = os.path.join(engine.data_dir(), "uninstalled")
        os.makedirs(folder, exist_ok=True)
        self.shell_open(folder)

    def rounded_field(self, parent, fill, border, focus=None):
        """A rounded box for an entry field (Card): its border takes the brand color while the field has the focus.
        Returns (card, its body); the caller puts the entry into the body and calls focus_border(card, entry)."""
        card = Card(parent, self.scale, fill=fill, border=border, radius=10, pad=2)
        card.rest_border, card.focus_color = border, focus or C["primary"]
        return card, card.body

    def focus_border(self, card, entry):
        entry.bind("<FocusIn>", lambda e: self.animator.color(("field", id(card)), card.set_border, card.border,
                                                              card.focus_color, 0.16), add="+")
        entry.bind("<FocusOut>", lambda e: self.animator.color(("field", id(card)), card.set_border, card.border,
                                                               card.rest_border, 0.24), add="+")

    def hover_border(self, card):
        """A card of a list lights its border while the pointer is over it, then goes back to its own border."""
        rest = card.border

        def enter(event):
            self.animator.color(("hover", id(card)), card.set_border, card.border, C["border_hover"], 0.14)

        def leave(event):
            if not self.pointer_inside(card):
                self.animator.color(("hover", id(card)), card.set_border, card.border, rest, 0.3)

        for widget in [card] + list(descendants(card)):
            widget.bind("<Enter>", enter, add="+")
            widget.bind("<Leave>", leave, add="+")

    def program_icon(self, parent, bg, program, image=None):
        """The program's own icon (image, or the one read with the list); a program without one gets a tile of the
        same size, so the names line up."""
        px, color = self.px, CATEGORY_COLORS["programs"]
        size = px(PROGRAM_ICON)
        icon = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        image = image or self.program_icons.get(program.key)
        if image:
            icon.create_image(size // 2, size // 2, image=image)
            icon.image = image  # kept while the canvas lives: reading the list again replaces program_icons
        else:
            icon.create_polygon(*round_points(1, 1, size - 2, size - 2, px(8)), smooth=True,
                                fill=mix(color, bg, 0.14), outline=mix(color, bg, 0.35))
            icon.create_text(size / 2, size / 2, text=ICONS["programs"], font=self.fonts["icon"], fill=color)
        return icon

    def build_program_card(self, program, store=False):
        """A program of the list, or a Microsoft Store app (store): it is removed for this account, no rights needed."""
        px = self.px
        card = Card(self.list_frame, self.scale, radius=12, pad=4)
        body = card.body
        body.columnconfigure(2, weight=1)
        # Ticked programs are uninstalled together; one installed for every account needs administrator rights
        selectable = store or program.removable and (self.admin or program.user)
        box = CheckBox(body, px(20), self.animator)
        box.set(program.key in self.program_selection(), selectable, animate=False)
        box.grid(row=0, column=0, rowspan=2, padx=(px(12), 0))
        self.program_boxes[program.key] = box
        icon = self.program_icon(body, card.fill, program, self.store_icons.get(program.key) if store else None)
        icon.grid(row=0, column=1, rowspan=2, padx=px(12), pady=px(10))
        name = tk.Label(body, text=program.name, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w",
                        justify="left")
        name.grid(row=0, column=2, sticky="ew", pady=(px(10), 0))
        self.wrap(name, px(370))
        details = [program.publisher, program.version,
                   self.size_text(program.size) if program.size else "",
                   self.format_day(program.installed) if program.installed else ""]
        info = tk.Label(body, text="  ·  ".join(part for part in details if part), font=self.fonts["small"],
                        fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        info.grid(row=1, column=2, sticky="ew", pady=(px(2), px(10)))
        self.wrap(info, px(370))
        if selectable:
            for widget in (box, icon, name, info):
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", lambda e: self.toggle_program(program))
        actions = tk.Frame(body, bg=card.fill)
        actions.grid(row=0, column=3, rowspan=2, sticky="e", padx=px(12))
        if program.key in self.program_locations:
            self.link(actions, self.t("prog_location"), lambda: self.open_program_location(program), font="small",
                      color=C["dim"]).pack(side="left", padx=(0, px(14)))
        if store:  # the app's page in Microsoft Store: what it is, and where to install it again
            self.link(actions, self.t("store_page"), lambda: self.shell_open(f"ms-windows-store://pdp/?PFN={program.family}"),
                      font="small", color=C["dim"]).pack(side="left", padx=(0, px(14)))
            button = GradientButton(actions, self.t("prog_uninstall"), lambda: self.confirm_store_uninstall(program),
                                    self.fonts["button"], self.scale, self.animator, primary=False, pad=(14, 6))
            button.pack(side="left")
            self.action_buttons.append((button, False))
        elif not program.removable:
            tk.Label(actions, text=self.t("prog_not_removable"), font=self.fonts["small"], fg=C["dim"],
                     bg=card.fill).pack(side="left")
        else:
            label = self.t("prog_clean_up" if program.uninstaller_missing else "prog_uninstall")
            button = GradientButton(actions, label, lambda: self.confirm_uninstall(program), self.fonts["button"],
                                    self.scale, self.animator, primary=False, pad=(14, 6))
            button.pack(side="left")
            # A program installed for every account is removed with administrator rights only
            self.action_buttons.append((button, not program.user))
        self.hover_border(card)
        self.page_cards.append(card)
        return card

    # --- Microsoft Store apps ---

    def reload_program_list(self):
        if self.program_source == "store":
            self.load_store_apps(force=True)
        else:
            self.load_programs(force=True)

    def switch_program_source(self, source):
        if source == self.program_source:
            return
        self.program_source = source
        self.message = None
        self.show_page("programs", animate=False)

    def load_store_apps(self, force=False):
        """Reads this account's Microsoft Store apps and their logos in the background, then shows them."""
        self.store_again |= force and self.store_loading
        if self.store_loading or (self.store_apps is not None and not force) or force and self.busy:
            return
        self.store_loading = True
        size = self.px(PROGRAM_ICON)

        def work():
            apps = storeapps.installed_apps()
            logos = {}
            for app in apps or []:
                data = storeapps.logo_png(app.logo, size) if app.logo else None
                if data:
                    logos[app.key] = data
            return apps, logos

        def done(result):
            self.store_loading = False
            if self.store_apps is None:
                self.store_again = False
            elif self.store_again and not self.busy:
                self.read_again()
                return
            if isinstance(result, Exception):
                self.store_apps = self.store_apps or []
                self.show_errors([str(result)])
            else:
                apps, logos = result
                # None: SimpleTool runs as another account than the one signed in, whose apps these would be
                self.store_blocked = apps is None
                self.store_apps = apps or []
                self.store_selected &= {app.key for app in self.store_apps}
                self.store_icons = {}
                for key, data in logos.items():
                    try:
                        self.store_icons[key] = tk.PhotoImage(data=data)
                    except tk.TclError:
                        pass  # a logo Tk cannot read gets the generic icon
            if self.page == "programs" and self.program_source == "store":
                self.show_programs_again()

        self.run_job(work, done)

    def confirm_store_uninstall(self, app):
        px = self.px
        win, content = self.dialog(self.t("store_confirm_title"), ICONS["programs"], CATEGORY_COLORS["programs"],
                                   app.name, self.t("store_confirm_text"), image=self.store_icons.get(app.key))

        def go():
            win.destroy()
            self.start_store_uninstall(app)

        GradientButton(content, self.t("prog_uninstall"), go, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def start_store_uninstall(self, app):
        """Removes a Store app for this account in the background; the list read again tells whether it went. No
        restore point: System Restore does not bring Store apps back, Microsoft Store does."""
        def work():
            storeapps.remove(app)
            return storeapps.still_installed(app)

        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                self.notify(self.t("store_failed", name=app.name), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
            elif result:
                self.notify(self.t("store_kept", name=app.name), C["warn"], ICONS["warning"])
            else:
                self.store_selected.discard(app.key)
                self.notify(self.t("store_removed", name=app.name), C["ok"], ICONS["check"])
            self.load_store_apps(force=True)

        self.run_action("store_removing", work, done)

    def confirm_store_batch(self, chosen):
        px = self.px
        win, content = self.dialog(self.t("store_batch_title"), ICONS["programs"], CATEGORY_COLORS["programs"],
                                   self.t("store_batch_heading", n=len(chosen)), self.t("store_batch_text"))
        rows = self.scroll_area(win, content, min(px(300), px(46) * len(chosen) + px(12)), len(chosen) > 6)
        for app in chosen:
            self.program_row(rows, app, self.size_text(app.size) if app.size else "", self.store_icons.get(app.key))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def go():
            win.destroy()
            self.start_store_batch(chosen)

        GradientButton(buttons, self.t("prog_batch_go", n=len(chosen)), go, self.fonts["button"], self.scale,
                       self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def start_store_batch(self, chosen):
        """Removes the ticked Store apps one after another in a window that shows how far it got."""
        px = self.px
        total, stop = len(chosen), threading.Event()
        icons = {app.key: self.store_icons.get(app.key) for app in chosen}
        win, content = self.dialog(self.t("store_batch_title"), ICONS["programs"], CATEGORY_COLORS["programs"],
                                   self.t("store_batch_running", done=0, n=total), self.t("store_batch_running_text"))
        win.protocol("WM_DELETE_WINDOW", lambda: None)  # the apps are being removed
        bar = ProgressBar(content, self.scale, self.animator)
        bar.pack(fill="x", pady=(0, px(12)))
        rows = self.scroll_area(win, content, min(px(320), px(46) * total + px(12)), total > 6)
        states = [self.program_row(rows, app, self.t("prog_state_waiting"), icons[app.key]) for app in chosen]
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def stop_after():
            stop.set()
            stop_button.set_enabled(False)

        stop_button = GradientButton(buttons, self.t("prog_batch_stop"), stop_after, self.fonts["button"], self.scale,
                                     self.animator, primary=False, pad=(18, 8))
        stop_button.pack(side="right")
        self.present(win)
        win.unbind("<Escape>")  # the uninstallers go on: the window stays until they are done
        colors = {"running": C["accent"], "removed": C["ok"], "kept": C["warn"], "failed": C["bad"],
                  "skipped": C["dim"]}
        finished = [0]

        def mark(index, state):  # on the window thread
            try:
                states[index].configure(text=self.t("prog_state_" + state), fg=colors.get(state, C["muted"]))
                if state != "running":
                    finished[0] += 1
                    bar.set(finished[0] / total)
                    win.heading.configure(text=self.t("store_batch_running", done=finished[0], n=total))
            except tk.TclError:
                pass

        def work():
            results, errors = [], []
            for index, app in enumerate(chosen):
                if stop.is_set():
                    self.post(lambda i=index: mark(i, "skipped"))
                    results.append((app, "skipped"))
                    continue
                self.post(lambda i=index: mark(i, "running"))
                try:
                    storeapps.remove(app)
                    state = "kept" if storeapps.still_installed(app) else "removed"
                except Exception as exc:  # one app that cannot be removed must not stop the others
                    log_error(traceback.format_exc())
                    errors.append(f"{app.name}: {exc}")
                    state = "failed"
                self.post(lambda i=index, s=state: mark(i, s))
                results.append((app, state))
            return results, errors

        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                win.destroy()
                self.notify(self.t("store_batch_failed"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                self.load_store_apps(force=True)
                return
            results, errors = result
            removed = sum(state == "removed" for app, state in results)
            self.store_selected -= {app.key for app, state in results if state == "removed"}
            bar.set(1.0)
            win.heading.configure(text=self.t("store_batch_finished", removed=removed, n=total))
            stop_button.destroy()
            GradientButton(buttons, self.t("prog_batch_close"), win.destroy, self.fonts["button"], self.scale,
                           self.animator, pad=(18, 8)).pack(side="right")
            win.protocol("WM_DELETE_WINDOW", win.destroy)
            if errors:
                self.show_errors(errors)
            self.load_store_apps(force=True)

        if not self.run_action("store_batch_working", work, done):
            win.destroy()

    def format_day(self, day):
        """A date without the time, as format_date writes it."""
        return f"{day.day} {day:%b %Y}" if self.lang == "en" else f"{day:%d.%m.%Y}"

    def filter_programs(self, text):
        self.program_query = text
        self.arrange_programs()

    def sort_programs(self, order):
        self.program_sort = order
        self.arrange_programs()

    def arrange_programs(self):
        """Shows the programs that match the search, in the chosen order, without building the cards again."""
        if not self.program_rows:  # an empty list still says how many: none
            count = "store_count" if self.program_source == "store" else "prog_count"
            try:
                self.program_count.configure(text=self.t(count, n=0, size=self.size_text(0)))
            except (AttributeError, tk.TclError):
                pass  # the page is not shown
            return
        query = self.program_query.strip().lower()
        order = {"name": lambda p: p.name.lower(), "size": lambda p: (-p.size, p.name.lower()),
                 "date": lambda p: (-(p.installed.toordinal() if p.installed else 0), p.name.lower())}
        rows = sorted(self.program_rows, key=lambda row: order[self.program_sort](row[0]))
        shown = []
        for program, card in rows:
            card.pack_forget()
        for program, card in rows:
            if not query or query in program.name.lower() or query in program.publisher.lower():
                card.pack(fill="x", pady=(0, self.px(8)), before=self.program_end)
                shown.append(program)
        items = self.program_list() or []
        total = sum(p.size for p in items)
        count = "store_count" if self.program_source == "store" else "prog_count"
        self.program_count.configure(text=self.t(count, n=len(items), size=self.size_text(total))
                                     if len(shown) == len(rows) else
                                     self.t("prog_found", n=len(shown), total=len(rows)))
        self.root.after_idle(self.layout)

    def confirm_uninstall(self, program):
        px = self.px
        missing = program.uninstaller_missing
        win, content = self.dialog(self.t("prog_confirm_title"), ICONS["programs"], CATEGORY_COLORS["programs"],
                                   program.name, self.t("prog_confirm_missing" if missing else "prog_confirm_text"),
                                   image=self.program_icons.get(program.key))

        def go():
            win.destroy()
            # The same rule as for tweaks: a Windows restore point first, or the user's explicit decision
            self.ensure_restore_point(lambda: self.start_uninstall(program), kind="_programs")

        GradientButton(content, self.t("prog_clean_up" if missing else "prog_uninstall"), go, self.fonts["button"],
                       self.scale, self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def start_uninstall(self, program):
        """Runs the program's uninstaller in the background, then looks for what it left behind."""
        others = [p for p in self.programs or [] if p.key != program.key]

        def work():
            if not program.uninstaller_missing:
                uninstaller.run_uninstaller(program)
                if uninstaller.still_installed(program):
                    return "kept", []
            uninstaller.forget(program.key)
            return "removed", uninstaller.find_leftovers(program, others)

        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                self.notify(self.t("prog_failed"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                return
            state, leftovers = result
            if state == "kept":
                self.notify(self.t("prog_kept", name=program.name), C["warn"], ICONS["warning"])
                return
            if leftovers:
                self.show_leftovers(program, leftovers)
            else:
                self.notify(self.t("prog_clean", name=program.name), C["ok"], ICONS["check"])
            self.load_programs(force=True)

        self.run_action("prog_uninstalling", work, done)

    def scroll_area(self, win, content, height, scrollbar, width=520):
        """A scrolled list in a dialog; the mouse wheel anywhere in the window scrolls it. Returns its frame."""
        px = self.px
        frame = tk.Frame(content, bg=C["bg"])
        frame.pack(fill="x")
        canvas = tk.Canvas(frame, bg=C["bg"], highlightthickness=0, bd=0, width=px(width), height=height,
                           yscrollincrement=px(20))
        if scrollbar:
            bar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview, style="Brand.Vertical.TScrollbar")
            canvas.configure(yscrollcommand=bar.set)
            bar.pack(side="right", fill="y", pady=px(2))
        canvas.pack(side="left", fill="both", expand=True)
        rows = tk.Frame(canvas, bg=C["bg"])
        window = canvas.create_window(0, 0, window=rows, anchor="nw")
        rows.bind("<Configure>", lambda e: canvas.configure(scrollregion=(0, 0, e.width, e.height)))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        win.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-3 * round(e.delta / 120), "units"))
        return rows

    def leftover_rows(self, rows, leftovers):
        """A ticked row for every leftover: what it is, its size and its path; a click unticks it. Returns the list
        of ticks, which the rows keep up to date."""
        px = self.px
        chosen = [True] * len(leftovers)
        for index, item in enumerate(leftovers):
            row = tk.Frame(rows, bg=C["bg"], cursor="hand2")
            row.pack(fill="x", padx=px(10), pady=(px(8), 0))
            box = CheckBox(row, px(18), self.animator)
            box.set(True, True, animate=False)
            box.pack(side="left", anchor="n", padx=(0, px(10)), pady=(px(2), 0))
            texts = tk.Frame(row, bg=C["bg"], cursor="hand2")
            texts.pack(side="left", fill="x", expand=True)
            kind = self.t("prog_kind_" + item["kind"])
            if item["size"]:
                kind += f"  ·  {self.size_text(item['size'])}"
            head = tk.Label(texts, text=kind, font=self.fonts["small_bold"], fg=C["muted"], bg=C["bg"], anchor="w",
                            cursor="hand2")
            head.pack(fill="x")
            path = tk.Label(texts, text=item["path"] + (f"  →  {item['name']}" if item["name"] else ""),
                            font=self.fonts["small"], fg=C["text"], bg=C["bg"], anchor="w", justify="left",
                            wraplength=px(450), cursor="hand2")
            path.pack(fill="x")

            def toggle(event=None, i=index, b=box):
                chosen[i] = not chosen[i]
                b.set(chosen[i], True)

            for widget in (row, box, texts, head, path):
                widget.bind("<Button-1>", toggle)
        return chosen

    # --- Several programs at once ---

    def program_list(self):
        """The programs of the Programs page, or its Microsoft Store apps: the list the page shows."""
        return self.store_apps if self.program_source == "store" else self.programs

    def program_selection(self):
        """The keys ticked in the list the page shows."""
        return self.store_selected if self.program_source == "store" else self.program_selected

    def chosen_programs(self):
        selection = self.program_selection()
        return [program for program in self.program_list() or [] if program.key in selection]

    def toggle_program(self, program):
        if self.busy:
            return
        selection = self.program_selection()
        selection ^= {program.key}
        box = self.program_boxes.get(program.key)
        if box:
            box.set(program.key in selection, True)
        self.message = None
        self.update_footer()  # it says how many are ticked and offers to uninstall them

    def clear_program_selection(self):
        if self.busy:
            return
        self.program_selection().clear()
        for box in self.program_boxes.values():
            box.set(False, box.enabled)
        self.message = None
        self.update_footer()

    def program_row(self, rows, program, note="", image=None):
        """A line of a dialog's list: the program's icon and name, and a note on the right. Returns the note label."""
        px = self.px
        row = tk.Frame(rows, bg=C["bg"])
        row.pack(fill="x", padx=px(10), pady=(px(6), 0))
        self.program_icon(row, C["bg"], program, image).pack(side="left")
        label = tk.Label(row, text=note, font=self.fonts["small_bold"], fg=C["muted"], bg=C["bg"])
        label.pack(side="right", padx=(px(10), px(4)))
        tk.Label(row, text=program.name, font=self.fonts["body"], fg=C["text"], bg=C["bg"], anchor="w").pack(
            side="left", fill="x", expand=True, padx=(px(10), 0))
        return label

    def confirm_batch_uninstall(self):
        chosen = self.chosen_programs()
        if not chosen or self.busy:
            return
        if self.program_source == "store":
            self.confirm_store_batch(chosen)
            return
        px = self.px
        win, content = self.dialog(self.t("prog_batch_title"), ICONS["programs"], CATEGORY_COLORS["programs"],
                                   self.t("prog_batch_heading", n=len(chosen)), self.t("prog_batch_text"))
        rows = self.scroll_area(win, content, min(px(300), px(46) * len(chosen) + px(12)), len(chosen) > 6)
        for program in chosen:
            note = self.t("prog_clean_up") if program.uninstaller_missing else \
                (self.size_text(program.size) if program.size else "")
            self.program_row(rows, program, note)
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def go():
            win.destroy()
            # One restore point for all of them, by the same rule as for one program
            self.ensure_restore_point(lambda: self.start_batch_uninstall(chosen), kind="_programs")

        GradientButton(buttons, self.t("prog_batch_go", n=len(chosen)), go, self.fonts["button"], self.scale,
                       self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def start_batch_uninstall(self, chosen):
        """Runs the uninstallers one after another in a window that shows how far it got; then everything the
        programs left goes into one list."""
        px = self.px
        total, stop = len(chosen), threading.Event()
        others = [p for p in self.programs or [] if p.key not in {c.key for c in chosen}]
        # Their icons, taken now: a removed program is not in the list read afterwards
        icons = {program.key: self.program_icons.get(program.key) for program in chosen}
        win, content = self.dialog(self.t("prog_batch_title"), ICONS["programs"], CATEGORY_COLORS["programs"],
                                   self.t("prog_batch_running", done=0, n=total), self.t("prog_batch_running_text"))
        win.protocol("WM_DELETE_WINDOW", lambda: None)  # the uninstallers are running
        bar = ProgressBar(content, self.scale, self.animator)
        bar.pack(fill="x", pady=(0, px(12)))
        rows = self.scroll_area(win, content, min(px(320), px(46) * total + px(12)), total > 6)
        states = [self.program_row(rows, program, self.t("prog_state_waiting"), icons[program.key])
                  for program in chosen]
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def stop_after():
            stop.set()
            stop_button.set_enabled(False)

        stop_button = GradientButton(buttons, self.t("prog_batch_stop"), stop_after, self.fonts["button"], self.scale,
                                     self.animator, primary=False, pad=(18, 8))
        stop_button.pack(side="right")
        self.present(win)
        win.unbind("<Escape>")  # the uninstallers go on: the window stays until they are done
        colors = {"running": C["accent"], "removed": C["ok"], "kept": C["warn"], "failed": C["bad"],
                  "skipped": C["dim"]}
        finished = [0]

        def mark(index, state):  # on the window thread
            try:
                states[index].configure(text=self.t("prog_state_" + state), fg=colors.get(state, C["muted"]))
                if state != "running":
                    finished[0] += 1
                    bar.set(finished[0] / total)
                    win.heading.configure(text=self.t("prog_batch_running", done=finished[0], n=total))
            except tk.TclError:
                pass

        def work():
            results, errors = [], []
            for index, program in enumerate(chosen):
                if stop.is_set():
                    self.post(lambda i=index: mark(i, "skipped"))
                    results.append((program, "skipped"))
                    continue
                self.post(lambda i=index: mark(i, "running"))
                try:
                    state = "removed"
                    if not program.uninstaller_missing:
                        uninstaller.run_uninstaller(program)
                        if uninstaller.still_installed(program):
                            state = "kept"
                    if state == "removed":
                        uninstaller.forget(program.key)
                except Exception as exc:  # one failed uninstaller must not stop the others
                    log_error(traceback.format_exc())
                    errors.append(f"{program.name}: {exc}")
                    state = "failed"
                self.post(lambda i=index, s=state: mark(i, s))
                results.append((program, state))
            # What they left: the programs that stay installed (and the ones that were not removed) keep their places
            stay = others + [program for program, state in results if state != "removed"]
            groups = [(program, uninstaller.find_leftovers(program, stay)) for program, state in results
                      if state == "removed"]
            return results, [(program, items) for program, items in groups if items], errors

        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                win.destroy()
                self.notify(self.t("prog_failed"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                self.load_programs(force=True)
                return
            results, groups, errors = result
            removed = sum(state == "removed" for program, state in results)
            self.program_selected -= {program.key for program, state in results if state == "removed"}
            bar.set(1.0)
            win.heading.configure(text=self.t("prog_batch_finished", removed=removed, n=total))
            stop_button.destroy()

            def finish():
                win.destroy()
                if groups:
                    self.show_batch_leftovers(groups, icons)

            label = self.t("prog_batch_next" if groups else "prog_batch_close")
            GradientButton(buttons, label, finish, self.fonts["button"], self.scale, self.animator,
                           pad=(18, 8)).pack(side="right")
            win.protocol("WM_DELETE_WINDOW", finish)
            if errors:
                self.show_errors(errors)
            self.load_programs(force=True)

        if not self.run_action("prog_batch_working", work, done):
            win.destroy()

    def show_batch_leftovers(self, groups, icons=None):
        """What several uninstalled programs left, in one list under each program's name, every item ticked."""
        px = self.px
        everything = [item for program, items in groups for item in items]
        win, content = self.dialog(self.t("prog_batch_left_title"), ICONS["folder"], CATEGORY_COLORS["programs"],
                                   self.t("prog_batch_left_heading", n=len(groups)),
                                   self.t("prog_left_text", found=self.leftovers_text(everything)))
        height = min(px(380), px(58) * len(everything) + px(52) * len(groups) + px(8))
        rows = self.scroll_area(win, content, height, len(everything) + len(groups) > 6)
        ticks = []
        for index, (program, items) in enumerate(groups):
            head = tk.Frame(rows, bg=C["bg"])
            head.pack(fill="x", padx=px(10), pady=(px(14) if index else px(6), 0))
            self.program_icon(head, C["bg"], program, (icons or {}).get(program.key)).pack(side="left")
            tk.Label(head, text=self.leftovers_text(items), font=self.fonts["small"], fg=C["muted"],
                     bg=C["bg"]).pack(side="right", padx=px(4))
            tk.Label(head, text=program.name, font=self.fonts["h2"], fg=C["text"], bg=C["bg"], anchor="w").pack(
                side="left", fill="x", expand=True, padx=(px(10), 0))
            ticks.append(self.leftover_rows(rows, items))
        tk.Label(content, text=self.t("prog_left_note"), font=self.fonts["small"], fg=C["muted"], bg=C["surface"],
                 anchor="w", justify="left", wraplength=px(520)).pack(fill="x", pady=(px(12), 0))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(14), 0))

        def go():
            picked = [(program, [item for item, on in zip(items, chosen) if on])
                      for (program, items), chosen in zip(groups, ticks)]
            picked = [(program, items) for program, items in picked if items]
            win.destroy()
            if picked:
                self.remove_batch_leftovers(picked)

        GradientButton(buttons, self.t("prog_left_remove"), go, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("prog_left_keep"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def remove_batch_leftovers(self, picked):
        """Removes the chosen leftovers of several programs, each with its own saved copies."""
        def work():
            removed, errors = 0, []
            for program, items in picked:
                folder, failed = uninstaller.remove_leftovers(program, items)
                uninstaller.forget(program.key)
                removed += len(items) - len(failed)
                errors += failed
            return removed, errors

        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                self.notify(self.t("prog_failed"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                return
            removed, errors = result
            self.notify(self.t("prog_left_done", n=removed), C["ok"] if not errors else C["warn"],
                        ICONS["check"] if not errors else ICONS["warning"])
            if errors:
                self.show_errors(errors)
            self.load_programs(force=True)

        self.run_action("prog_cleaning", work, done)

    def show_leftovers(self, program, leftovers, gone=False):
        """What the program left: each item with a check box, all checked; the chosen ones are removed. A program
        removed without SimpleTool (gone) had no restore point yet: it is checked for before the removal."""
        px = self.px
        win, content = self.dialog(self.t("prog_left_title"), ICONS["folder"], CATEGORY_COLORS["programs"],
                                   self.t("prog_left_heading", name=program.name),
                                   self.t("prog_left_text", found=self.leftovers_text(leftovers)),
                                   image=self.program_icons.get(program.key))
        rows = self.scroll_area(win, content, min(px(330), px(58) * len(leftovers) + px(8)), len(leftovers) > 5)
        chosen = self.leftover_rows(rows, leftovers)
        tk.Label(content, text=self.t("prog_left_note"), font=self.fonts["small"], fg=C["muted"], bg=C["surface"],
                 anchor="w", justify="left", wraplength=px(520)).pack(fill="x", pady=(px(12), 0))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(14), 0))

        def go():
            picked = [item for item, on in zip(leftovers, chosen) if on]
            win.destroy()
            if picked and gone:
                self.ensure_restore_point(lambda: self.remove_program_leftovers(program, picked), kind="_programs")
            elif picked:
                self.remove_program_leftovers(program, picked)

        GradientButton(buttons, self.t("prog_left_remove"), go, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("prog_left_keep"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def remove_program_leftovers(self, program, leftovers):
        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                self.notify(self.t("prog_failed"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                return
            folder, errors = result
            removed = len(leftovers) - len(errors)
            self.notify(self.t("prog_left_done", n=removed), C["ok"] if not errors else C["warn"],
                        ICONS["check"] if not errors else ICONS["warning"])
            if errors:
                self.show_errors(errors)
            self.load_programs(force=True)

        def work():
            result = uninstaller.remove_leftovers(program, leftovers)
            uninstaller.forget(program.key)
            return result

        self.run_action("prog_cleaning", work, done)

    # --- Startup ---

    def load_startup(self, force=False):
        """Reads the programs that start with Windows and their icons in the background, then shows them."""
        if self.startup_loading or (self.startup is not None and not force):
            return
        self.startup_loading = True
        size = self.px(PROGRAM_ICON)

        def work():
            found, icons = startup.entries(), {}
            for entry in found:
                try:
                    if entry.logo:
                        data = storeapps.logo_png(entry.logo, size)
                    elif entry.exists:
                        data = uninstaller.icon_png(entry.path, 0, size)
                    else:
                        data = None
                except OSError:
                    data = None
                if data:
                    icons[entry.key] = data
            return found, icons

        def done(result):
            self.startup_loading = False
            if isinstance(result, Exception):
                self.startup = self.startup or []
                self.show_errors([str(result)])
            else:
                self.startup, icons = result
                self.fresh_counts.pop("startup", None)
                self.startup_icons = {}
                for key, data in icons.items():
                    try:
                        self.startup_icons[key] = tk.PhotoImage(data=data)
                    except tk.TclError:
                        pass  # an icon Tk cannot read gets the generic one
            self.update_nav_counts()
            if self.page == "startup":
                self.show_page("startup", animate=False, keep_scroll=True)

        self.run_job(work, done)

    def build_startup_page(self):
        px = self.px
        self.startup_rows = []
        if self.startup is None:
            note = tk.Label(self.list_frame, text=self.t("startup_loading"), font=self.fonts["body"], fg=C["muted"],
                            bg=C["bg"], anchor="w")
            note.pack(fill="x", padx=px(18), pady=px(8))
            self.load_startup()
            return
        # How many start, which to show, and how it works
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(12)))
        top = tk.Frame(card.body, bg=card.fill)
        top.pack(fill="x", padx=px(12), pady=(px(12), 0))
        Segmented(top, [("all", self.t("startup_filter_all")), ("on", self.t("startup_filter_on")),
                        ("off", self.t("startup_filter_off"))], self.startup_filter, self.fonts["small_bold"],
                  self.scale, self.animator, command=self.filter_startup).pack(side="right", padx=(px(12), 0))
        self.startup_count = tk.Label(top, text="", font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w")
        self.startup_count.pack(side="left", fill="x", expand=True)
        note = tk.Label(card.body, text=self.t("startup_note"), font=self.fonts["small"], fg=C["muted"],
                        bg=card.fill, anchor="w", justify="left")
        note.pack(fill="x", padx=px(12), pady=(px(8), px(12) if self.admin and not self.other_account else 0))
        self.wrap(note, px(62))
        notes = ([self.t("startup_admin")] if not self.admin else []) + \
            ([self.t("startup_other_account", account=self.other_account[0])] if self.other_account else [])
        for i, text in enumerate(notes):
            warning = tk.Label(card.body, text=text, font=self.fonts["small_bold"], fg=C["warn"], bg=card.fill,
                               anchor="w", justify="left")
            warning.pack(fill="x", padx=px(12), pady=(px(8), px(12) if i == len(notes) - 1 else 0))
            self.wrap(warning, px(62))
        self.page_cards.append(card)
        if not self.startup:
            tk.Label(self.list_frame, text=self.t("startup_empty"), font=self.fonts["body"], fg=C["muted"],
                     bg=C["bg"], anchor="w").pack(fill="x", padx=px(18), pady=px(8))
        self.startup_end = tk.Frame(self.list_frame, bg=C["bg"])
        self.startup_end.pack(fill="x")
        # Entries that start nothing first, then the ones that start, the heaviest first
        order = sorted(self.startup, key=lambda e: (not e.missing, not e.enabled,
                                                     -(e.impact or {}).get("cpu", 0), e.title.lower()))
        for entry in order:
            self.startup_rows.append((entry, self.build_startup_card(entry)))
        self.arrange_startup()

    def startup_heavy(self, entry):
        """Whether Task Manager would call the program's startup impact high."""
        impact = entry.impact or {}
        return impact.get("cpu", 0) >= diagnostics.STARTUP_HIGH_MS or impact.get("disk", 0) >= diagnostics.STARTUP_HIGH_DISK

    def build_startup_card(self, entry):
        px = self.px
        card = Card(self.list_frame, self.scale, radius=12, pad=4)
        body = card.body
        body.columnconfigure(1, weight=1)
        icon = self.program_icon(body, card.fill, entry, image=self.startup_icons.get(entry.key))
        icon.grid(row=0, column=0, rowspan=3, padx=px(14), pady=px(12), sticky="n")
        head = tk.Frame(body, bg=card.fill)
        head.grid(row=0, column=1, sticky="ew", pady=(px(10), 0))
        tk.Label(head, text=entry.title, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w").pack(
            side="left")
        if self.startup_heavy(entry):
            pill = Pill(head, self.fonts["pill"], self.scale, self.animator)
            pill.set(self.t("startup_high"), C["warn"], animate=False)
            pill.pack(side="left", padx=(px(10), 0))
        details = [entry.publisher, self.t(f"startup_source_{entry.source}_{entry.scope}")]
        if not entry.enabled and entry.off_since:
            details.append(self.t("startup_off_since", date=self.format_day(entry.off_since)))
        if entry.impact:
            seconds = f"{entry.impact['cpu'] / 1000:.1f}"
            if self.lang != "en":
                seconds = seconds.replace(".", ",")  # 5,6 s in Russian and Ukrainian
            details.append(self.t("startup_impact", seconds=seconds, size=self.size_text(entry.impact["disk"])))
        info = tk.Label(body, text="  ·  ".join(part for part in details if part), font=self.fonts["small"],
                        fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        info.grid(row=1, column=1, sticky="ew", pady=(px(2), 0))
        self.wrap(info, px(330))
        # What it starts; for an entry whose file is gone, that it starts nothing
        missing = entry.missing
        if entry.source == "app":  # its package name says nothing more than its name
            tk.Frame(body, bg=card.fill, height=px(10)).grid(row=2, column=1)
        else:
            command = tk.Label(body, text=self.t("startup_missing") if missing else entry.command,
                               font=self.fonts["small_bold" if missing else "mono"],
                               fg=C["warn"] if missing else C["dim"], bg=card.fill, anchor="w", justify="left")
            command.grid(row=2, column=1, sticky="ew", pady=(px(4), px(10)))
            self.wrap(command, px(330))
        actions = tk.Frame(body, bg=card.fill)
        actions.grid(row=0, column=2, rowspan=3, sticky="e", padx=px(14))
        if entry.exists:
            self.link(actions, self.t("startup_location"), lambda: self.open_startup_location(entry), font="small",
                      color=C["dim"]).pack(side="left", padx=(0, px(14)))
        if missing and entry.source != "app":
            button = GradientButton(actions, self.t("startup_remove"), lambda: self.remove_startup_entry(entry),
                                    self.fonts["button"], self.scale, self.animator, primary=False, pad=(14, 6))
            button.pack(side="left")
            self.action_buttons.append((button, entry.needs_admin))
        elif entry.policy:
            tk.Label(actions, text=self.t("startup_policy"), font=self.fonts["small"], fg=C["dim"],
                     bg=card.fill).pack(side="left")
        else:
            toggle = Toggle(actions, self.scale, self.animator, on=entry.enabled)
            toggle.command = lambda on: self.toggle_startup(entry, on, toggle, card)
            toggle.pack(side="left")
        self.paint_startup_card(entry, card)
        self.hover_border(card)
        self.page_cards.append(card)
        return card

    def paint_startup_card(self, entry, card):
        card.set_accent(C["warn"] if entry.missing else C["accent"] if entry.enabled else None)

    def filter_startup(self, value):
        self.startup_filter = value
        self.arrange_startup()

    def arrange_startup(self):
        """Shows the entries the filter chooses, without building the cards again."""
        shown = 0
        for entry, card in self.startup_rows:
            card.pack_forget()
        for entry, card in self.startup_rows:
            if self.startup_filter == "all" or entry.enabled == (self.startup_filter == "on"):
                card.pack(fill="x", pady=(0, self.px(8)), before=self.startup_end)
                shown += 1
        self.update_startup_count()
        self.root.after_idle(self.layout)

    def update_startup_count(self):
        entries = self.startup or []
        try:
            self.startup_count.configure(text=self.t("startup_count", on=sum(e.enabled for e in entries),
                                                     n=len(entries)))
        except (AttributeError, tk.TclError):
            pass  # the page is not shown

    def toggle_startup(self, entry, on, toggle, card):
        if entry.needs_admin and not self.admin:
            toggle.set(entry.enabled)
            self.notify(self.t("startup_admin"), C["warn"], ICONS["shield"])
            return
        try:
            startup.set_enabled(entry, on)
        except OSError as exc:
            toggle.set(entry.enabled)
            self.notify(self.t("startup_failed", name=entry.title, error=exc.strerror or exc), C["bad"],
                        ICONS["warning"])
            return
        self.fresh_counts.pop("startup", None)
        self.notify(self.t("startup_on" if on else "startup_off", name=entry.title), C["ok"] if on else C["accent"],
                    ICONS["check"])
        self.paint_startup_card(entry, card)
        self.update_startup_count()
        self.update_nav_counts()

    def remove_startup_entry(self, entry):
        """Removes an entry whose program is gone: it starts nothing. The Run value is saved, a shortcut goes to the
        Recycle Bin."""
        try:
            startup.remove(entry)
        except (OSError, ValueError) as exc:
            self.notify(self.t("startup_failed", name=entry.title, error=getattr(exc, "strerror", None) or exc),
                        C["bad"], ICONS["warning"])
            return
        self.startup = [e for e in self.startup or [] if e.key != entry.key]
        self.fresh_counts.pop("startup", None)
        self.notify(self.t("startup_removed", name=entry.title), C["ok"], ICONS["check"])
        self.update_nav_counts()
        self.show_page("startup", animate=False, keep_scroll=True)

    def open_startup_location(self, entry):
        if not os.path.exists(entry.path):
            self.notify(self.t("prog_location_missing"), C["warn"], ICONS["warning"])
            return
        explorer = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "explorer.exe")
        self.shell_open(explorer, f'/select,"{entry.path}"')

    def status_map(self):
        return {i: check[0] for i, check in self.scan["checks"].items()} if self.scan else {}

    # --- Tweak sets: the applied tweaks of one PC, applied on another ---

    def build_tweak_set_card(self):
        """Save the applied tweaks to a file, and apply a saved set: the same tweaks on another PC."""
        px = self.px
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(12)))
        body = card.body
        body.columnconfigure(0, weight=1)
        tk.Label(body, text=self.t("set_title"), font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w").grid(
            row=0, column=0, sticky="ew", padx=px(12), pady=(px(10), 0))
        text = tk.Label(body, text=self.t("set_intro"), font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                        anchor="w", justify="left")
        text.grid(row=1, column=0, sticky="ew", padx=px(12), pady=(px(2), px(10)))
        self.wrap(text, px(62))
        # Under the text: next to it a long translation of the buttons would cover it
        buttons = tk.Frame(body, bg=card.fill)
        buttons.grid(row=2, column=0, sticky="w", padx=px(12), pady=(0, px(12)))
        for i, (key, action) in enumerate((("set_export", self.export_tweak_set), ("set_import", self.import_tweak_set))):
            button = GradientButton(buttons, self.t(key), action, self.fonts["button"], self.scale, self.animator,
                                    primary=False, pad=(14, 6))
            button.pack(side="left", padx=(px(8) if i else 0, 0))
            self.action_buttons.append((button, False))
        self.page_cards.append(card)

    def export_tweak_set(self):
        """Saves the ids of the applied tweaks to a file, to apply the same set on another PC."""
        statuses = self.status_map()  # the real state, also of tweaks that need rights SimpleTool runs without
        applied = [t.id for t in tweaks.TWEAKS if statuses.get(t.id) == "applied"]
        if not applied:
            self.notify(self.t("set_empty"), C["warn"], ICONS["warning"])
            return
        path = filedialog.asksaveasfilename(parent=self.root, title=self.t("set_export"), defaultextension=".json",
                                            initialfile=f"SimpleTool tweaks {datetime.date.today():%Y-%m-%d}.json",
                                            filetypes=[(self.t("set_files"), "*.json")])
        if not path:
            return
        try:
            engine.write_json(path, {"simpletool": "tweak set", "version": 1, "app": VERSION, "tweaks": applied})
        except OSError as exc:
            self.show_errors([f"{path}: {exc.strerror or exc}"])
            return
        self.notify(self.t("set_saved", n=len(applied)), C["ok"], ICONS["check"])

    def read_tweak_set(self, path):
        """The tweak ids a set file names that this version knows, or None if the file is not a tweak set."""
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return None
        if not isinstance(data, dict) or data.get("simpletool") != "tweak set" or not isinstance(data.get("tweaks"),
                                                                                                 list):
            return None
        return [i for i in data["tweaks"] if isinstance(i, str) and i in self.tweak_by_id]

    def import_tweak_set(self):
        path = filedialog.askopenfilename(parent=self.root, title=self.t("set_import"),
                                          filetypes=[(self.t("set_files"), "*.json")])
        if path:
            self.show_tweak_set(path)

    def show_tweak_set(self, path):
        """What a set file would change here: the tweaks of the set not applied yet, and Apply for them."""
        px = self.px
        ids = self.read_tweak_set(path)
        if ids is None:
            self.notify(self.t("set_bad"), C["warn"], ICONS["warning"])
            return
        todo = [self.tweak_by_id[i] for i in ids if self.selectable(self.tweak_by_id[i])
                and self.card_state(self.tweak_by_id[i]) != "applied"]
        statuses = self.status_map()
        locked = [i for i in ids if self.card_state(self.tweak_by_id[i]) == "admin" and statuses.get(i) != "applied"]
        if not todo:
            if locked:  # only administrators can apply what is left
                self.show_admin_dialog()
            else:
                self.notify(self.t("set_nothing", n=len(ids)), C["ok"], ICONS["check"])
            return
        text = self.t("set_text", total=len(ids))
        if locked:
            text += " " + self.t("set_locked", n=len(locked))
        win, content = self.dialog(self.t("set_import"), ICONS["snapshots"], CATEGORY_COLORS["snapshots"],
                                   self.t("set_heading", n=len(todo)), text)
        rows = self.scroll_area(win, content, min(px(300), px(30) * len(todo) + px(12)), len(todo) > 9)
        for tweak in todo:
            row = tk.Frame(rows, bg=C["bg"])
            row.pack(fill="x", padx=px(10), pady=(px(5), 0))
            tk.Label(row, text=ICONS[tweak.category], font=self.fonts["icon_small"], fg=CATEGORY_COLORS[tweak.category],
                     bg=C["bg"]).pack(side="left")
            tk.Label(row, text=self.text("tweaks", tweak.id)[0], font=self.fonts["body"], fg=C["text"], bg=C["bg"],
                     anchor="w").pack(side="left", fill="x", expand=True, padx=(px(10), 0))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def go():
            win.destroy()
            self.apply_selected({t.id for t in todo})

        GradientButton(buttons, self.t("set_apply", n=len(todo)), go, self.fonts["button"], self.scale,
                       self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def take_manual_snapshot(self):
        ctx, statuses = self.scan and self.scan.get("ctx"), self.status_map()

        def done(result):
            self.message = None
            if isinstance(result, Exception):
                self.notify(self.t("snap_failed"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
            else:
                self.notify(self.t("snap_saved"), C["ok"], ICONS["check"])
            self.snapshots = engine.list_snapshots()
            self.refresh_view()

        self.run_action("snap_saving", lambda: engine.take_snapshot(tweaks.TWEAKS, ctx or engine.Context(), "manual",
                                                                    statuses, VERSION), done)

    def create_restore_point(self, then=None, failed=None):
        """Creates a Windows restore point in the background. Then calls then(), or failed(Windows message)."""
        def done(result):
            self.message = None
            ok, detail, enabled = (False, str(result), False) if isinstance(result, Exception) else result
            self.update_footer()
            if ok:
                self.notify(self.t("rp_done_enabled" if enabled else "rp_done"), C["ok"], ICONS["check"])
                if then:
                    then()
            elif failed:
                failed(detail)
            else:
                self.notify(self.t("rp_failed"), C["warn"], ICONS["warning"])
                self.show_errors([self.t("rp_failed") + (f"\n{detail}" if detail else "")])

        # Not "acting": closing SimpleTool while Windows creates the point interrupts nothing
        self.run_action("rp_working", engine.create_restore_point, done, acting=False)

    def confirm_restore(self, data):
        date = self.format_date(data.get("created"))
        win, content = self.dialog(self.t("snap_confirm_title"), ICONS["snapshots"], CATEGORY_COLORS["snapshots"],
                                   self.t("snap_confirm_title"), self.t("snap_confirm_text", date=date))

        def go():
            win.destroy()
            self.restore_snapshot(data)

        GradientButton(content, self.t("snap_confirm_ok"), go, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, self.px(10)))
        self.present(win)

    def restore_snapshot(self, data):
        statuses, failed = self.status_map(), self.t("snap_failed")
        explorer_failed = self.t("explorer_restart_failed")

        def work():
            ctx = engine.Context()
            errors = []
            try:
                engine.take_snapshot(tweaks.TWEAKS, ctx, "before_restore", statuses, VERSION)
            except OSError as exc:
                errors.append(f"{failed} {exc}")
            errors += engine.restore_snapshot(tweaks.TWEAKS, data, ctx)
            engine.notify_shell()
            scan = collect_scan()
            # Backups of reverted tweaks no longer describe their original state
            try:
                engine.forget_backups({i for i, (status, _) in scan["checks"].items() if status in REVERTIBLE})
            except OSError as exc:
                errors.append(str(exc))
            # The tweaks the snapshot turned on or off need what they need after Apply and Revert too
            effects, failure = settle_effects({t.effect for t in tweaks.TWEAKS if t.effect and t.id in statuses
                                               and scan["checks"][t.id][0] != statuses[t.id]})
            if failure:
                errors.append(f"{explorer_failed} {failure}")
            return errors, effects, scan

        def done(result):
            self.selected.clear()
            self.snapshots = engine.list_snapshots()
            if isinstance(result, Exception):
                self.start_scan()  # the restore stopped halfway: the system is read again
                self.notify(self.t("errors_title"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                return
            errors, effects, scan = result
            self.take_scan(scan)
            self.message = ("snap_restored", {"date": lambda: self.format_date(data.get("created")),
                                              "after": lambda: self.effects_text(effects)})
            self.refresh_view()
            if errors:
                self.notify(self.t("errors_title"), C["warn"], ICONS["warning"])
                self.show_errors(errors)
            else:
                self.notify(self.message_text(), C["ok"], ICONS["check"])

        self.run_action("snap_working", work, done)

    def confirm_delete(self, path, data):
        date = self.format_date(data.get("created"))
        win, content = self.dialog(self.t("snap_delete_title"), ICONS["snapshots"], C["warn"],
                                   self.t("snap_delete_title"), self.t("snap_delete_text", date=date))

        def go():
            win.destroy()
            self.delete_snapshot(path)

        GradientButton(content, self.t("snap_delete_ok"), go, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8), danger=True).pack(side="right")
        GradientButton(content, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, self.px(10)))
        self.present(win)

    def delete_snapshot(self, path):
        if self.busy:
            self.notify(self.t("update_busy"), C["warn"], ICONS["warning"])
            return
        try:
            os.remove(path)
        except OSError as exc:
            self.show_errors([str(exc)])
        self.snapshots = engine.list_snapshots()
        self.refresh_view()

    # --- Memory limiter ---

    def size_text(self, size, digits=1):
        """A size for people: "312 KB", "640 MB", "1.4 GB"."""
        mb = size / limiter.MB
        if 0 < mb < 1:  # a small folder left by a program
            return self.t("mem_size_kb", n=max(1, round(size / 1024)))
        if mb < 1000:
            return self.t("mem_size_mb", n=round(mb))
        if mb >= 1000 * 1024:  # what a drive has written over its life
            tb = f"{mb / 1024 ** 2:.{digits}f}".rstrip("0").rstrip(".")
            return self.t("mem_size_tb", n=tb if self.lang == "en" else tb.replace(".", ","))
        gb = f"{mb / 1024:.{digits}f}".rstrip("0").rstrip(".")
        return self.t("mem_size_gb", n=gb if self.lang == "en" else gb.replace(".", ","))

    def limit_text(self, mb):
        return self.size_text(mb * limiter.MB, digits=2)

    def build_memory_page(self):
        px = self.px
        config = self.limiter.snapshot()["config"]
        color = CATEGORY_COLORS["memory"]
        # Main switch, check interval and how much memory has been freed
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(10)))
        body = card.body
        body.columnconfigure(1, weight=1)
        badge = Card(body, self.scale, fill=mix(color, card.fill, 0.14), border=mix(color, card.fill, 0.35), radius=12,
                     pad=3)
        badge.grid(row=0, column=0, rowspan=2, sticky="nw", padx=px(12), pady=(px(12), 0))
        tk.Label(badge.body, text=ICONS["memory"], font=self.fonts["icon"], fg=color, bg=badge.fill).pack(
            padx=px(7), pady=px(5))
        title = tk.Label(body, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w")
        title.grid(row=0, column=1, sticky="ew", pady=(px(12), 0))
        text = tk.Label(body, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        text.grid(row=1, column=1, sticky="ew", pady=(px(2), 0))
        self.wrap(text, px(150))
        toggle = Toggle(body, self.scale, self.animator, on=config["enabled"], command=self.set_limiter_enabled)
        toggle.grid(row=0, column=2, sticky="ne", padx=px(14), pady=(px(14), 0))
        tk.Frame(body, bg=C["border"], height=1).grid(row=2, column=1, columnspan=2, sticky="ew", padx=(0, px(14)),
                                                     pady=px(12))
        row = tk.Frame(body, bg=card.fill)
        row.grid(row=3, column=1, columnspan=2, sticky="ew", padx=(0, px(14)), pady=(0, px(12)))
        tk.Label(row, text=self.t("mem_interval"), font=self.fonts["small"], fg=C["muted"], bg=card.fill).pack(
            side="left")
        Segmented(row, [(n, self.t("mem_seconds", n=n)) for n in limiter.INTERVALS], config["interval"],
                  self.fonts["small_bold"], self.scale, self.animator, command=self.set_limiter_interval).pack(
            side="left", padx=(px(10), 0))
        freed = tk.Label(row, font=self.fonts["small_bold"], fg=C["ok"], bg=card.fill)
        freed.pack(side="right")
        tk.Label(row, text=self.t("mem_freed"), font=self.fonts["small"], fg=C["muted"], bg=card.fill).pack(
            side="right", padx=(0, px(8)))
        self.mem = {"title": title, "text": text, "toggle": toggle, "freed": freed, "rules": {}}
        self.page_cards.append(card)

        # How it works
        how = Card(self.list_frame, self.scale)
        how.pack(fill="x")
        head = tk.Frame(how.body, bg=how.fill)
        head.grid(row=0, column=0, sticky="w", padx=px(12), pady=(px(9), 0))
        tk.Label(head, text=ICONS["info"], font=self.fonts["icon_small"], fg=C["accent"], bg=how.fill).pack(side="left")
        tk.Label(head, text=self.t("mem_how_title"), font=self.fonts["h2"], fg=C["text"], bg=how.fill).pack(
            side="left", padx=(px(8), 0))
        how.body.columnconfigure(0, weight=1)
        self.mem["how"] = {"card": how}
        self.details_toggle(how.body, self.mem["how"], ("m", "how"), self.build_memory_how, indent=12)
        self.page_cards.append(how)

        # Programs being limited
        self.section_head(ICONS["apps"], self.t("mem_apps"))
        if not config["rules"]:
            empty = tk.Label(self.list_frame, text=self.t("mem_empty"), font=self.fonts["body"], fg=C["muted"],
                             bg=C["bg"], anchor="w", justify="left")
            empty.pack(fill="x", padx=px(18), pady=(0, px(4)))
            self.wrap(empty, px(36))
        for rule in config["rules"]:
            self.mem["rules"][rule["name"]] = self.build_rule_card(rule)

        # Add: programs installed on this PC and a picker of running programs
        self.section_head(ICONS["add"], self.t("mem_add"))
        added = {rule["name"] for rule in config["rules"]}
        choices = [item for item in self.installed or [] if item[0] not in added]
        if self.installed is None:
            key = "mem_installed_loading"
            self.load_installed()
        else:
            key = "mem_installed_hint" if choices else "mem_installed_empty"
        hint = tk.Label(self.list_frame, text=self.t(key), font=self.fonts["small"], fg=C["muted"], bg=C["bg"],
                        anchor="w", justify="left")
        hint.pack(fill="x", padx=px(18), pady=(0, px(10)))
        self.wrap(hint, px(36))
        flow = Flow(self.list_frame, px(8), px(8))
        flow.pack(fill="x")
        # Running ones first, heaviest at the front; the rest alphabetically
        choices.sort(key=lambda item: (-self.installed_sizes.get(item[0], 0), item[1].lower()))
        visible = choices if self.show_all_installed else choices[:INSTALLED_VISIBLE]
        for name, title in visible:
            size = self.installed_sizes.get(name)
            flow.add(self.chip(flow, title if len(title) <= 34 else title[:33] + "…",
                               lambda n=name, t=title: self.add_rule(n, limiter.default_limit(n), t), ICONS["add"],
                               note=self.size_text(size) if size else None))
        if len(choices) > INSTALLED_VISIBLE:
            label = self.t("mem_show_less") if self.show_all_installed else self.t("mem_show_all", n=len(choices))
            flow.add(self.chip(flow, label, self.toggle_installed, ICONS["up" if self.show_all_installed else "down"]))
        flow.add(self.chip(flow, self.t("mem_pick"), self.pick_running, ICONS["apps"], accent=True))
        self.update_memory_view(animate=False)

    def load_installed(self):
        """Finds installed programs in the background: on sleeping drives checking files can take seconds."""
        if getattr(self, "installed_loading", False):
            return
        self.installed_loading = True

        def work():
            sizes = {name: size for name, _, size in limiter.running_programs()}
            return programs.installed(), sizes

        def done(result):
            self.installed_loading = False
            self.installed, self.installed_sizes = ([], {}) if isinstance(result, Exception) else result
            if self.page == "memory":
                self.rebuild_memory()

        self.run_job(work, done)

    def toggle_installed(self):
        self.show_all_installed = not self.show_all_installed
        self.rebuild_memory()

    def program_title(self, name):
        return dict(self.installed or []).get(name)

    def build_memory_how(self, holder):
        px = self.px
        bg = holder.cget("bg")
        inner = tk.Frame(holder, bg=bg)
        tk.Frame(inner, bg=C["border"], height=1).pack(fill="x", padx=px(12), pady=(0, px(10)))
        text = tk.Label(inner, text=self.t("mem_how"), font=self.fonts["body"], fg=C["text"], bg=bg, anchor="w",
                        justify="left")
        text.pack(fill="x", padx=(px(12), px(16)))
        self.wrap(text, px(62))
        tk.Frame(inner, bg=bg, height=px(12)).pack()
        return inner

    def chip(self, parent, text, command, icon, accent=False, note=None):
        """A small chip button with an icon and, if needed, a dimmed note on the right."""
        px = self.px
        color = C["accent"] if accent else C["muted"]
        card = Card(parent, self.scale, fill=C["surface"], border=mix(C["accent"], C["surface"], 0.5) if accent else
                    C["border"], radius=10, pad=3)
        parts = [tk.Label(card.body, text=icon, font=self.fonts["icon_tiny"], fg=color, bg=card.fill),
                 tk.Label(card.body, text=text, font=self.fonts["small_bold"], fg=C["accent"] if accent else C["text"],
                          bg=card.fill)]
        parts[0].pack(side="left", padx=(px(10), px(6)), pady=px(5))
        parts[1].pack(side="left", padx=(0, px(12)))
        if note:
            parts.append(tk.Label(card.body, text=note, font=self.fonts["small"], fg=C["dim"], bg=card.fill))
            parts[1].pack_configure(padx=(0, px(6)))
            parts[2].pack(side="left", padx=(0, px(12)))
        rest = card.border

        def border(target):
            self.animator.color(("chip", id(card)), card.set_border, card.border, target, 0.18)

        for widget in [card, card.body] + parts:
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", lambda e: command())
            widget.bind("<Enter>", lambda e: border(C["accent"]))
            widget.bind("<Leave>", lambda e: None if self.pointer_inside(card) else border(rest))
        return card

    def build_rule_card(self, rule):
        px = self.px
        name = rule["name"]
        card = Card(self.list_frame, self.scale)
        card.pack(fill="x", pady=(0, px(10)))
        body = card.body
        body.columnconfigure(0, weight=1)
        head = tk.Frame(body, bg=card.fill)
        head.grid(row=0, column=0, sticky="ew", padx=px(12), pady=(px(9), 0))
        title = rule.get("title")
        tk.Label(head, text=title or name + ".exe", font=self.fonts["h2"], fg=C["text"], bg=card.fill).pack(side="left")
        if title:
            tk.Label(head, text=name + ".exe", font=self.fonts["mono"], fg=C["dim"], bg=card.fill).pack(
                side="left", padx=(px(10), 0), pady=(px(2), 0))
        toggle = Toggle(body, self.scale, self.animator, on=rule["enabled"],
                        command=lambda on: self.change_rule(name, enabled=on))
        toggle.grid(row=0, column=1, sticky="ne", padx=px(14), pady=(px(11), 0))
        status = tk.Label(body, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        status.grid(row=1, column=0, columnspan=2, sticky="ew", padx=px(12), pady=(px(2), px(8)))
        meter = Meter(body, self.scale, self.animator)
        meter.grid(row=2, column=0, columnspan=2, sticky="ew", padx=px(12))
        controls = tk.Frame(body, bg=card.fill)
        controls.grid(row=3, column=0, columnspan=2, sticky="ew", padx=px(12), pady=(px(12), 0))
        tk.Label(controls, text=self.t("mem_limit"), font=self.fonts["small"], fg=C["muted"], bg=card.fill).pack(
            side="left")
        Stepper(controls, rule["limit_mb"], limiter.LIMIT_STEPS, self.limit_text, self.fonts["small_bold"], self.scale,
                command=lambda mb: self.change_rule(name, limit_mb=mb)).pack(side="left", padx=(px(10), px(20)))
        Segmented(controls, [("soft", self.t("mem_soft")), ("hard", self.t("mem_hard"))], rule["mode"],
                  self.fonts["small_bold"], self.scale, self.animator,
                  command=lambda mode: self.change_rule(name, mode=mode)).pack(side="left")
        self.link(controls, self.t("mem_remove"), lambda: self.remove_rule(name), font="small", color=C["dim"]).pack(
            side="right")
        hint = tk.Label(body, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        hint.grid(row=4, column=0, columnspan=2, sticky="ew", padx=px(12), pady=(px(10), 0))
        self.wrap(hint, px(62))
        denied = tk.Label(body, font=self.fonts["small_bold"], fg=C["warn"], bg=card.fill, anchor="w", justify="left")
        denied.grid(row=5, column=0, columnspan=2, sticky="ew", padx=px(12), pady=(px(6), 0))
        denied.grid_remove()
        self.wrap(denied, px(62))
        tk.Frame(body, bg=card.fill, height=px(10)).grid(row=6, column=0)
        self.page_cards.append(card)
        return {"card": card, "status": status, "meter": meter, "hint": hint, "denied": denied, "toggle": toggle}

    def update_memory_view(self, animate=True):
        """Updates the limiter page with the latest measurements without rebuilding it."""
        if not self.mem:
            return
        snap = self.limiter.snapshot()
        config, stats = snap["config"], snap["stats"]
        on = config["enabled"]
        self.mem["title"].configure(text=self.t("mem_on" if on else "mem_off"))
        if not on:
            text = self.t("mem_off_text")
        elif self.limiter.active():
            text = self.t("mem_on_text", seconds=config["interval"])
        else:  # nothing to limit: closing the window exits instead of going to the tray
            text = self.t("mem_on_idle_text")
        self.mem["text"].configure(text=text)
        self.mem["freed"].configure(text=self.size_text(snap["freed"]))
        if self.mem["toggle"].on != on:  # switched from the tray menu
            self.mem["toggle"].set(on)
        for rule in config["rules"]:
            widgets = self.mem["rules"].get(rule["name"])
            if not widgets:
                continue
            stat, hard = stats.get(rule["name"]), rule["mode"] == "hard"
            limit = rule["limit_mb"] * limiter.MB
            if not stat:
                text, ratio = "", 0.0
            elif not stat["count"]:
                text, ratio = self.t("mem_idle"), 0.0
            else:
                text = self.t("mem_now", size=self.size_text(stat["bytes"]), count=stat["count"])
                if hard:
                    text += "  ·  " + self.t("mem_largest", size=self.size_text(stat["largest"]))
                ratio = (stat["largest"] if hard else stat["bytes"]) / limit
            working = on and rule["enabled"]
            widgets["status"].configure(text=text, fg=C["muted"] if working else C["dim"])
            if abs(widgets["meter"].ratio - ratio) > 0.001 or not animate:
                widgets["meter"].set(ratio, animate)
            widgets["hint"].configure(text=self.t("mem_hard_hint" if hard else "mem_soft_hint"))
            if stat and stat["denied"]:
                # With administrator rights only processes protected by Windows stay out of reach
                key = "mem_denied_protected" if self.admin else "mem_denied"
                widgets["denied"].configure(text=self.t(key, count=stat["denied"]))
                widgets["denied"].grid()
            else:
                widgets["denied"].grid_remove()
            # The bar along the edge: the program is kept within its limit, or it is over it (or out of reach)
            accent = None
            if working and stat and stat["count"]:
                accent = C["warn"] if ratio > 1 or stat["denied"] else C["accent"]
            if widgets.get("accent", "") != accent:
                widgets["accent"] = accent
                widgets["card"].set_accent(accent)

    def memory_tick(self):
        """Shows fresh limiter measurements every second (the limiter checks programs in its own thread)."""
        if self.page == "memory" and not self.hidden:
            self.update_memory_view()
        self.memory_job = self.root.after(1000, self.memory_tick)

    def limiter_changed(self):
        self.update_memory_view()
        self.update_nav_counts()
        self.update_footer()
        self.update_tray()

    def set_limiter_enabled(self, on):
        self.limiter.update(lambda config: config.update(enabled=on))
        self.limiter_changed()

    def set_limiter_interval(self, seconds):
        self.limiter.update(lambda config: config.update(interval=seconds))
        self.limiter_changed()

    def change_rule(self, name, **changes):
        def change(config):
            for rule in config["rules"]:
                if rule["name"] == name:
                    rule.update(changes)

        self.limiter.update(change)
        self.limiter_changed()

    def add_rule(self, name, limit_mb, title=None):
        name = limiter.normalize(name)
        if not name or limiter.is_protected(name):
            return
        rule = {"name": name, "limit_mb": limiter.clamp_limit(limit_mb), "mode": "soft", "enabled": True}
        if title:
            rule["title"] = title

        def change(config):
            if all(r["name"] != name for r in config["rules"]):
                config["rules"].append(rule)

        self.limiter.update(change)
        self.rebuild_memory(focus=name)
        self.limiter_changed()

    def remove_rule(self, name):
        self.limiter.update(lambda config: config.update(rules=[r for r in config["rules"] if r["name"] != name]))
        self.rebuild_memory()
        self.limiter_changed()

    def rebuild_memory(self, focus=None):
        """Rebuilds the page after a program is added or removed, keeping the scroll position."""
        top = self.canvas.canvasy(0)  # in pixels: the page may get longer or shorter
        self.show_page("memory", animate=False)

        def restore():
            card = self.mem.get("rules", {}).get(focus, {}).get("card")
            if card:  # the new card is scrolled into view and highlighted
                bottom = card.winfo_y() + card.winfo_height() + self.px(8) - self.canvas.winfo_height()
                self.scroll_to(max(top, bottom, 0))
                self.animator.color(("flash", focus), card.set_border, C["accent"], C["border"], 1.2, delay=0.2)
            else:
                self.scroll_to(top)

        self.root.after(60, restore)

    def pick_running(self):
        """A window listing running programs: a click puts the program under a limit."""
        px = self.px
        programs = limiter.running_programs()
        added = {rule["name"] for rule in self.limiter.snapshot()["config"]["rules"]}
        win, content = self.dialog(self.t("mem_pick_title"), ICONS["memory"], CATEGORY_COLORS["memory"],
                                   self.t("mem_pick_title"), self.t("mem_pick_text"))
        frame = tk.Frame(content, bg=C["bg"])
        frame.pack(fill="x")
        canvas = tk.Canvas(frame, bg=C["bg"], highlightthickness=0, bd=0, width=px(480), height=px(320),
                           yscrollincrement=px(20))
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview, style="Brand.Vertical.TScrollbar")
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=px(2))
        canvas.pack(side="left", fill="both", expand=True)
        rows = tk.Frame(canvas, bg=C["bg"])
        window = canvas.create_window(0, 0, window=rows, anchor="nw")
        rows.bind("<Configure>", lambda e: canvas.configure(scrollregion=(0, 0, e.width, e.height)))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        win.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-3 * round(e.delta / 120), "units"))

        def choose(name):
            win.destroy()
            self.add_rule(name, limiter.default_limit(name), self.program_title(name))

        if not programs:
            tk.Label(rows, text=self.t("mem_pick_empty"), font=self.fonts["body"], fg=C["muted"], bg=C["bg"]).pack(
                anchor="w", padx=px(12), pady=px(10))
        for name, count, size in programs:
            row = tk.Frame(rows, bg=C["bg"])
            row.pack(fill="x")
            is_added = name in added
            title = self.program_title(name)
            label = tk.Label(row, text=title or name + ".exe", font=self.fonts["body"],
                             fg=C["dim"] if is_added else C["text"], bg=C["bg"], anchor="w")
            label.pack(side="left", padx=(px(12), 0), pady=px(6))
            info = tk.Label(row, text=self.t("mem_added") if is_added else
                            f"{self.size_text(size)}  ·  {self.t('mem_procs', n=count)}",
                            font=self.fonts["small"], fg=C["dim"] if is_added else C["muted"], bg=C["bg"])
            info.pack(side="right", padx=px(12))
            if is_added:
                continue
            parts = (row, label, info)

            def paint(color, parts=parts):
                for widget in parts:
                    widget.configure(bg=color)

            for widget in parts:
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", lambda e, n=name: choose(n))
                widget.bind("<Enter>", lambda e, p=paint: p(C["raised"]))
                widget.bind("<Leave>", lambda e, p=paint, r=row: None if self.pointer_inside(r) else p(C["bg"]))
        GradientButton(content, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", pady=(px(16), 0))
        self.present(win)

    # --- Tray ---

    def update_tray(self):
        """The tray icon is visible while the limiter works or the window is hidden."""
        active = self.limiter.active()
        if self.hidden or active:
            tip = self.t("tray_tip_on" if active else "tray_tip_off")
            if self.tray is None:
                self.tray = tray.TrayIcon(ICON_PATH, tip, self.tray_menu, self.on_tray_command, self.show_window,
                                          self.post)
            if self.tray.visible():
                self.tray.set_tooltip(tip)
            else:
                self.tray.tooltip = tip
                self.tray.show()
        elif self.tray and self.tray.visible():
            self.tray.hide()

    def tray_menu(self):
        # Called from the tray thread: only reads the settings
        return [(TRAY_OPEN, self.t("tray_open"), False),
                (TRAY_LIMITER, self.t("tray_limiter"), self.limiter.snapshot()["config"]["enabled"]),
                None, (TRAY_EXIT, self.t("tray_exit"), False)]

    def on_tray_command(self, command):
        if command == TRAY_OPEN:
            self.show_window()
        elif command == TRAY_LIMITER:
            self.set_limiter_enabled(not self.limiter.snapshot()["config"]["enabled"])
        elif command == TRAY_EXIT:
            self.quit()

    def show_window(self):
        self.hidden = False
        if self.root.state() == "withdrawn":
            self.fade_in_window(self.root)
        self.root.deiconify()
        if self.root.state() == "iconic":
            self.root.state("normal")
        self.root.lift()
        self.root.focus_force()
        self.update_memory_view()
        self.update_tray()

    def hide_to_tray(self):
        self.hidden = True
        self.root.withdraw()
        self.update_tray()
        if not self.settings.get("tray_hint_shown"):  # the tray hint is shown only the first time
            self.tray.balloon(self.t("tray_hidden_title"), self.t("tray_hidden_text"))
            self.settings["tray_hint_shown"] = True
            save_settings(self.settings)

    def on_close(self):
        """The window close button: with the limiter on, SimpleTool goes to the tray, otherwise it exits."""
        if self.limiter.active() and not self.acting:
            self.hide_to_tray()
        else:
            self.quit()

    def quit(self):
        if self.acting:  # an interrupted apply would leave the system half changed
            self.show_window()
            self.notify(self.t("busy_wait"), C["warn"], ICONS["warning"])
            return
        self.root.destroy()

    # --- Tweak pages ---

    def build_tweak_page(self, page):
        items = [t for t in tweaks.TWEAKS if t.category == page]
        self.build_progress(items)
        for tweak in items:
            self.cards[tweak.id] = self.build_tweak_card(tweak)

    def build_progress(self, items):
        """How much of the page is applied: a line of text and a thin gradient bar that fills up under it."""
        px = self.px
        row = tk.Frame(self.list_frame, bg=C["bg"])
        row.pack(fill="x", padx=px(2), pady=(0, px(12)))
        head = tk.Frame(row, bg=C["bg"])
        head.pack(fill="x")
        label = tk.Label(head, font=self.fonts["small_bold"], fg=C["muted"], bg=C["bg"], anchor="w")
        label.pack(side="left")
        percent = tk.Label(head, font=self.fonts["small"], fg=C["dim"], bg=C["bg"])
        percent.pack(side="right")
        bar = ProgressBar(row, self.scale, self.animator)
        bar.pack(fill="x", pady=(px(6), 0))
        self.progress = {"items": items, "label": label, "percent": percent, "bar": bar}
        self.update_progress(animate=True)

    def update_progress(self, animate=True):
        if not self.progress:
            return
        items, statuses = self.progress["items"], self.status_map()
        applied = sum(statuses.get(t.id) == "applied" for t in items)
        share = applied / len(items) if items else 0.0
        try:
            self.progress["label"].configure(text=self.t("progress", applied=applied, total=len(items)))
            self.progress["percent"].configure(text=f"{round(100 * share)}%")
            self.progress["bar"].set(share, animate)
        except tk.TclError:
            pass  # the page was replaced meanwhile

    def build_tweak_card(self, tweak):
        px = self.px
        name, short, _ = self.text("tweaks", tweak.id)
        card = Card(self.list_frame, self.scale)
        card.pack(fill="x", pady=(0, px(10)))
        body = card.body
        body.columnconfigure(1, weight=1)
        check = CheckBox(body, px(20), self.animator)
        check.grid(row=0, column=0, rowspan=2, sticky="n", padx=(px(12), px(14)), pady=(px(10), 0))
        title = tk.Label(body, text=name, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w", justify="left")
        title.grid(row=0, column=1, sticky="ew", pady=(px(7), 0))
        short_label = tk.Label(body, text=short, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w",
                               justify="left")
        short_label.grid(row=1, column=1, sticky="ew", pady=(px(2), 0))
        pill = Pill(body, self.fonts["pill"], self.scale, self.animator)
        pill.grid(row=2, column=2, sticky="e", padx=px(12), pady=(px(5), px(8)))  # on the "Details" line
        self.wrap(title, px(212))
        self.wrap(short_label, px(212))
        widgets = {"card": card, "check": check, "title": title, "pill": pill}
        for widget in (card, body, check, title, short_label, pill):
            widget.bind("<Button-1>", lambda e, t=tweak: self.toggle_select(t))
            widget.bind("<Enter>", lambda e, t=tweak: self.hover_card(t, True))
            widget.bind("<Leave>", lambda e, t=tweak, c=card: None if self.pointer_inside(c) else self.hover_card(t, False))
        self.details_toggle(body, widgets, ("t", tweak.id), lambda holder: self.build_tweak_details(holder, tweak),
                            column=1, indent=0)
        if tweak.id in tweaks.RECOMMENDED:  # on the "Details" line, next to the status
            mark = tk.Frame(body, bg=card.fill)
            mark.grid(row=2, column=1, sticky="e", pady=(px(5), px(8)))
            for text, font in ((ICONS["star"], "icon_tiny"), (self.t("recommended_mark"), "small")):
                label = tk.Label(mark, text=text, font=self.fonts[font], fg=C["accent"], bg=card.fill)
                label.pack(side="left", padx=(0, px(5)))
                label.bind("<Button-1>", lambda e, t=tweak: self.toggle_select(t))
        self.page_cards.append(card)
        self.cards[tweak.id] = widgets
        self.paint_card(tweak, animate=False)
        return widgets

    def details_toggle(self, body, widgets, key, builder, column=0, indent=12, row=2, span=3, sticky="w", pady=(5, 8)):
        """A "Details" link at (row, column) and an animated expanding block in the grid row under it."""
        px = self.px
        bg = body.cget("bg")
        link_row = row
        row = tk.Frame(body, bg=bg, cursor="hand2")
        row.grid(row=link_row, column=column, sticky=sticky, padx=(px(indent), 0), pady=(px(pady[0]), px(pady[1])))
        label = tk.Label(row, text=self.t("details_show"), font=self.fonts["small_bold"], fg=C["accent"], bg=bg,
                         cursor="hand2")
        label.pack(side="left")
        chevron = tk.Label(row, text=ICONS["down"], font=self.fonts["icon_tiny"], fg=C["accent"], bg=bg, cursor="hand2")
        chevron.pack(side="left", padx=(px(6), 0), pady=(px(2), 0))
        holder = tk.Frame(body, bg=bg, height=1)
        holder.grid(row=link_row + 1, column=0, columnspan=span, sticky="ew")
        holder.grid_remove()
        widgets.update(holder=holder, inner=None, toggle=label, chevron=chevron, builder=builder)
        for widget in (row, label, chevron):
            widget.bind("<Button-1>", lambda e: self.toggle_details(key, widgets))
        if key in self.expanded:
            self.expand(key, widgets, animate=False)

    def expand(self, key, widgets, animate=True):
        holder = widgets["holder"]
        if widgets["inner"] is None:
            widgets["inner"] = widgets["builder"](holder)
            widgets["inner"].pack(fill="x", anchor="n")
        widgets["toggle"].configure(text=self.t("details_hide"))
        widgets["chevron"].configure(text=ICONS["up"])
        holder.grid()
        if not animate:
            holder.pack_propagate(True)
            return
        holder.pack_propagate(False)
        holder.configure(height=1)
        self.root.update_idletasks()
        target = widgets["inner"].winfo_reqheight()
        self.animator.animate(("details", key), 0.34, lambda t: holder.configure(height=max(1, round(target * t))),
                              done=lambda: holder.pack_propagate(True), ease=ease_in_out)
        fade_in(self.animator, ("detailsfade", key), descendants(widgets["inner"]), delay=0.08, duration=0.35)

    def toggle_details(self, key, widgets):
        holder = widgets["holder"]
        if key not in self.expanded:
            self.expanded.add(key)
            self.expand(key, widgets)
            return
        self.expanded.discard(key)
        widgets["toggle"].configure(text=self.t("details_show"))
        widgets["chevron"].configure(text=ICONS["down"])
        start = holder.winfo_height()
        holder.pack_propagate(False)
        self.animator.animate(("details", key), 0.26, lambda t: holder.configure(height=max(1, round(start * (1 - t)))),
                              done=holder.grid_remove, ease=ease_in_out)

    def describe(self, op):
        if isinstance(op, engine.Value):
            data = op.data
            if callable(data):
                data = "‹" + self.t("op_label") + "›"
            elif isinstance(data, str):
                data = f'"{data}"'
            return self.t("op_value", path=op.path, name=op.name or self.t("op_default_name"), data=data)
        if isinstance(op, engine.OwnedKey):
            return self.t("op_key", path=op.path)
        if isinstance(op, engine.Service):
            return self.t("op_service", name=op.name)
        if isinstance(op, engine.Task):
            return self.t("op_task", path=op.path)
        if isinstance(op, engine.Shortcut):
            return self.t("op_shortcut", name=op.names[self.lang])
        return str(op)

    def build_tweak_details(self, holder, tweak):
        px = self.px
        bg = holder.cget("bg")
        inner = tk.Frame(holder, bg=bg)
        indent = (px(46), px(16))
        tk.Frame(inner, bg=C["border"], height=1).pack(fill="x", padx=(px(46), px(12)), pady=(0, px(12)))
        text = tk.Label(inner, text=self.text("tweaks", tweak.id)[2], font=self.fonts["body"], fg=C["text"], bg=bg,
                        anchor="w", justify="left")
        text.pack(fill="x", padx=indent)
        self.wrap(text, px(82))
        tk.Label(inner, text=self.t("what_changes"), font=self.fonts["small_bold"], fg=C["dim"], bg=bg, anchor="w").pack(
            fill="x", padx=indent, pady=(px(14), px(6)))

        rows = (self.scan["checks"][tweak.id][1] if self.scan and tweak.id in self.scan["checks"]
                else [(op, None, None) for op in tweak.ops])
        # Values inside owned keys (menu items) are not listed: the key itself is enough
        owned = [op.path + "\\" for op in tweak.ops if isinstance(op, engine.OwnedKey)]
        reasons = set()
        missing = sum(reason == "missing" for _, _, reason in rows)
        summarize = missing >= MISSING_SUMMARY  # a long "not on this PC" list collapses into one line
        for op, state, reason in rows:
            if isinstance(op, engine.Value) and any((op.path + "\\").startswith(prefix) for prefix in owned):
                continue
            if isinstance(op, engine.OwnedKey) and any(op.path.startswith(p) and op.path + "\\" != p for p in owned):
                continue  # an item of a nested submenu: showing the submenu itself is enough
            if reason == "missing" and summarize:
                continue
            if reason == "missing":
                glyph, color, suffix = ICONS["dash"], C["dim"], self.t("op_missing")
            elif reason:
                glyph, color, suffix = ICONS["unknown"], C["warn"], self.t("op_unknown")
                reasons.add(reason)
            elif state:
                glyph, color, suffix = ICONS["check"], C["ok"], ""
            else:
                glyph, color, suffix = ICONS["circle"], C["dim"], ""
            line = tk.Frame(inner, bg=bg)
            line.pack(fill="x", padx=indent, pady=px(2))
            tk.Label(line, text=glyph, font=self.fonts["icon_small"], fg=color, bg=bg, width=2).pack(side="left", anchor="n")
            label = tk.Label(line, text=self.describe(op) + (f"  — {suffix}" if suffix else ""), font=self.fonts["mono"],
                             fg=C["text"] if state else C["muted"], bg=bg, anchor="w", justify="left")
            label.pack(side="left", fill="x", expand=True, padx=(px(4), 0))
            self.wrap(label, px(122))
        if summarize:
            line = tk.Frame(inner, bg=bg)
            line.pack(fill="x", padx=indent, pady=px(2))
            tk.Label(line, text=ICONS["dash"], font=self.fonts["icon_small"], fg=C["dim"], bg=bg, width=2).pack(side="left")
            tk.Label(line, text=self.t("op_missing_many", n=missing), font=self.fonts["small"], fg=C["muted"],
                     bg=bg, anchor="w").pack(side="left", padx=(px(4), 0))

        note = tk.Frame(inner, bg=bg)
        note.pack(fill="x", padx=indent, pady=(px(12), 0))
        try:
            saved = tweak.id in engine.load_backup()
        except OSError:  # another program holds the file right now
            saved = False
        tk.Label(note, text=ICONS["info"], font=self.fonts["icon_small"], fg=C["accent"], bg=bg, width=2).pack(
            side="left", anchor="n")
        backup = tk.Label(note, text=self.t("backup_saved" if saved else "backup_none"), font=self.fonts["small"],
                          fg=C["muted"], bg=bg, anchor="w", justify="left")
        backup.pack(side="left", fill="x", expand=True, padx=(px(4), 0))
        self.wrap(backup, px(122))
        for reason in sorted(reasons):
            problem, tip = self.text("reasons", reason)
            hint = tk.Label(inner, text=f"{problem} {tip}", font=self.fonts["small"], fg=C["warn"], bg=bg, anchor="w",
                            justify="left")
            hint.pack(fill="x", padx=indent, pady=(px(8), 0))
            self.wrap(hint, px(82))
        tk.Frame(inner, bg=bg, height=px(12)).pack()
        return inner

    # --- Tweak state ---

    def card_state(self, tweak):
        if not self.scan or tweak.id not in self.scan["checks"]:
            return "checking"
        status = self.scan["checks"][tweak.id][0]
        if status != "unavailable" and tweak.admin and not self.admin:
            return "admin"
        return status

    def selectable(self, tweak):
        return not self.busy and self.card_state(tweak) in SELECTABLE

    def paint_card(self, tweak, animate=True):
        widgets = self.cards[tweak.id]
        state = self.card_state(tweak)
        enabled = self.selectable(tweak)
        selected = tweak.id in self.selected
        widgets["pill"].set(self.t("status_" + state), status_color(state), animate)
        widgets["check"].set(selected, state in SELECTABLE, animate)
        border = C["primary"] if selected else (C["border_hover"] if self.hovered == tweak.id and enabled else C["border"])
        card = widgets["card"]
        if animate:
            self.animator.color(("border", tweak.id), card.set_border, card.border, border, 0.2)
        else:
            card.set_border(border)
        card.set_accent(C[STATE_ACCENTS[state]] if state in STATE_ACCENTS else None)
        widgets["title"].configure(fg=C["dim"] if state in ("unavailable", "admin") else C["text"])
        for key in ("card", "check", "title", "pill"):
            widgets[key].configure(cursor="hand2" if enabled else "arrow")

    def hover_card(self, tweak, inside):
        self.hovered = tweak.id if inside else None
        if tweak.id in self.cards:
            self.paint_card(tweak)

    def toggle_select(self, tweak):
        if not self.selectable(tweak):
            return
        self.selected ^= {tweak.id}
        self.message = None
        self.paint_card(tweak)
        self.update_footer()

    def select_all(self):
        if self.busy:
            return
        self.selected |= {i for i in self.cards if self.selectable(self.tweak_by_id[i])}
        self.message = None
        for tweak_id in self.cards:
            self.paint_card(self.tweak_by_id[tweak_id])
        self.update_footer()

    def select_recommended(self):
        """Ticks the page's recommended tweaks that are not applied yet."""
        if self.busy:
            return
        chosen = {i for i in self.cards if i in tweaks.RECOMMENDED and self.selectable(self.tweak_by_id[i])
                  and self.card_state(self.tweak_by_id[i]) != "applied"}
        if not chosen:
            self.notify(self.t("recommended_done"), C["ok"], ICONS["check"])
            return
        self.selected |= chosen
        self.message = None
        for tweak_id in self.cards:
            self.paint_card(self.tweak_by_id[tweak_id])
        self.update_footer()

    def clear_selection(self):
        self.selected -= set(self.cards)
        self.message = None
        for tweak_id in self.cards:
            self.paint_card(self.tweak_by_id[tweak_id])
        self.update_footer()

    def message_text(self):
        """The footer's message in the language of the window. A part of it given as a function is read now: the
        language may have changed since."""
        key, kw = self.message
        return self.t(key, **{name: value() if callable(value) else value for name, value in kw.items()})

    def effects_text(self, effects):
        return "".join(self.t(key) for key in effect_keys(effects))

    def update_footer(self):
        programs = self.page == "programs"
        chosen = self.chosen_programs() if programs else []
        updates = self.page == "packages" and self.package_view == "updates" and bool(self.updates)
        ticked = self.chosen_updates() if updates else []
        if self.message:
            text = self.message_text()
        elif chosen:
            size = sum(program.size for program in chosen)
            text = self.t("prog_selected", n=len(chosen)) + (f"  ·  {self.size_text(size)}" if size else "")
        elif programs:
            text = self.t("store_footer" if self.program_source == "store" else "prog_footer")
        elif ticked:
            text = self.t("upd_selected", n=len(ticked))
        elif self.page in ("packages", "space"):
            text = self.t("space_footer" if self.page == "space" else
                          "win_footer" if self.package_view == "windows" else "pkg_footer")
        elif self.selected:
            text = self.t("selected", n=len(self.selected))
        elif self.page == "memory":
            text = self.t("mem_on" if self.limiter.active() else "mem_off")
        elif self.page == "diagnostics":
            text = self.t("diag_running" if self.diag_running else "diag_footer")
        elif self.page == "startup":
            text = self.t("startup_footer")
        elif self.page in ("overview", "snapshots"):
            text = self.t(self.page + "_footer")
        else:
            text = self.t("hint_select")
        self.message_label.configure(text=text)
        if self.busy or self.page == "diagnostics" and self.diag_running:
            if not self.spinner.winfo_ismapped():
                self.spinner.pack(side="left", padx=(0, self.px(10)), before=self.message_label)
            self.spinner.start()
        else:
            self.spinner.stop()
            self.spinner.pack_forget()
        # The footer buttons act on the ticked tweaks, and on the Programs page on the ticked programs; other pages
        # have nothing to tick and show none
        tweak_pair = (self.apply_button, self.revert_button)
        program_pair = (self.program_remove_button, self.program_clear_button)
        updates_pair = (self.updates_button, self.updates_clear_button)
        shown = (program_pair if programs else updates_pair if updates else
                 tweak_pair if self.page in tweaks.CATEGORIES + ["search"] else ())
        if not shown or not shown[0].winfo_manager():
            for button in tweak_pair + program_pair + updates_pair:
                if button not in shown:
                    button.pack_forget()
            if shown:
                shown[0].pack(side="right", before=self.message_label)
                shown[1].pack(side="right", padx=(0, self.px(10)), before=self.message_label)
            self.root.after_idle(self.layout)  # the message gets the width the buttons leave
        enabled = not self.busy and bool(self.selected)
        self.apply_button.set_enabled(enabled)
        self.revert_button.set_enabled(enabled)
        self.program_remove_button.set_enabled(not self.busy and bool(chosen))
        self.program_clear_button.set_enabled(not self.busy and bool(chosen))
        for button in updates_pair:
            button.set_enabled(not self.busy and bool(ticked))
        for button, needs_admin in self.action_buttons:
            try:
                button.set_enabled(not self.busy and (self.admin or not needs_admin))
            except tk.TclError:
                pass

    def refresh_view(self):
        """Updates the page after a new scan without rebuilding it unless needed."""
        if self.page in ("overview", "snapshots"):
            self.show_page(self.page)
            return
        if self.page in ("memory", "diagnostics", "programs", "startup", "packages", "space"):
            self.update_nav_counts()
            self.update_footer()
            return
        for tweak_id, widgets in self.cards.items():
            self.paint_card(self.tweak_by_id[tweak_id])
            if widgets["inner"] is not None:  # the details depend on the scan results
                widgets["inner"].destroy()
                widgets["inner"] = None
                if ("t", tweak_id) in self.expanded:
                    self.expand(("t", tweak_id), widgets, animate=False)
        self.update_progress()
        self.update_nav_counts()
        self.update_footer()

    # --- Window settings ---

    def set_language(self, lang):
        if lang != self.lang:
            self.lang = lang
            self.settings["lang"] = lang
            save_settings(self.settings)
            self.build()
            self.update_tray()

    def set_theme(self, name):
        if name != C["name"]:
            theme.use(name)
            theme.clear_cache()
            self.settings["theme"] = name
            save_settings(self.settings)
            theme.style_title_bar(self.root)
            self.build()

    def on_wheel(self, event):
        """Smooth mouse wheel scrolling."""
        try:
            if event.widget.winfo_toplevel() is not self.root:
                return
        except (AttributeError, KeyError, tk.TclError):
            return
        total, view = self.list_frame.winfo_height(), self.canvas.winfo_height()
        if total <= view:
            return
        top = self.canvas.yview()[0]
        base = getattr(self, "scroll_target", top) if "scroll" in self.animator.tweens else top
        target = min(max(base - event.delta / 120 * self.px(110) / total, 0.0), 1.0 - view / total)
        self.scroll_target = target
        self.animator.animate("scroll", 0.24, lambda t: self.canvas.yview_moveto(top + (target - top) * t))

    # --- Scan, apply, revert ---

    def start_scan(self):
        self.scan = None
        self.scan_done = set()
        self.scan_started = time.perf_counter()
        self.busy = True
        self.message = ("checking", {})
        if self.page == "overview":
            self.show_page("overview", animate=False)
        else:
            self.refresh_view()
        self.update_footer()
        self.run_job(lambda: collect_scan(lambda step: self.jobs.put((self.on_scan_step, step))), self.on_scan_done)

    def rescan(self):
        if not self.busy:
            self.start_scan()

    def on_scan_step(self, step):
        self.scan_done.add(step)
        self.mark_step(getattr(self, "scan_rows", {}), step)

    def on_scan_done(self, result):
        wait = MIN_SCAN_SECONDS - (time.perf_counter() - self.scan_started)
        if wait > 0:
            self.root.after(int(wait * 1000), lambda: self.finish_scan(result))
        else:
            self.finish_scan(result)

    def finish_scan(self, result):
        self.busy = False
        if self.message == ("checking", {}):
            self.message = None
        if isinstance(result, Exception):
            self.scan = {"services": {}, "checks": {}, "ctx": None}
            self.show_errors([str(result)])
        else:
            self.take_scan(result)
            # The original snapshot is kept forever, so it is taken only when everything can be read: with
            # administrator rights and the scheduled task list. Snapshots taken before that do not replace it
            has_initial = any(data.get("kind") == "initial" for _, data in self.snapshots)
            if not has_initial and self.admin and result["ctx"].tasks is not None:
                self.take_initial_snapshot()
        self.selected = {i for i in self.selected if self.selectable(self.tweak_by_id[i])}
        self.refresh_view()

    def take_scan(self, scan):
        self.scan = scan
        self.fresh_counts = {key: scan[key] for key in ("programs", "startup") if scan.get(key) is not None}

    def take_initial_snapshot(self):
        """The very first snapshot: how things were before SimpleTool. Taken in the background after the first scan."""
        ctx, statuses = self.scan["ctx"], self.status_map()

        def done(result):
            self.snapshots = engine.list_snapshots()
            if self.page == "snapshots" and not self.busy:
                self.refresh_view()
            else:
                self.update_nav_counts()

        self.run_job(lambda: engine.take_snapshot(tweaks.TWEAKS, ctx, "initial", statuses, VERSION), done)

    def apply_selected(self, ids=None):
        """Applies the ticked tweaks, or the tweaks of ids (a tweak set) without changing the ticks."""
        ticked = ids is None
        ids = self.selected if ticked else ids
        chosen = [t for t in tweaks.TWEAKS if t.id in ids and self.card_state(t) != "applied"]
        if not chosen:
            self.message = ("nothing_to_apply", {})
            self.update_footer()
            return

        def apply():
            lang, ctx = self.lang, self.scan["ctx"]
            if ticked and not self.busy:  # busy: nothing starts, so the ticks stay
                self.selected.clear()
            self.start_work(chosen, lambda t: engine.apply(t, lang, ctx), "working_apply", "done_apply",
                            "before_apply")

        self.ensure_restore_point(apply)

    def ensure_restore_point(self, proceed, kind=""):
        """Tweaks are applied, and programs removed (kind "_programs": the texts say so), only after a Windows
        restore point: one from the last 24 hours, a new one, or the user's explicit decision to go on without one."""
        if not self.admin:  # Windows lists and creates restore points only for administrators
            self.show_restore_point_dialog(proceed, kind=kind)
            return

        def recent():
            try:
                return engine.recent_restore_point()
            except (RuntimeError, OSError):  # OSError: PowerShell itself is blocked or missing
                return None  # cannot tell: the dialog offers to create one

        def done(point):
            self.message = None
            self.update_footer()
            if isinstance(point, datetime.datetime):  # and not an error on the way to it
                proceed()
            else:
                self.show_restore_point_dialog(proceed, kind=kind)

        self.run_action("rp_checking", recent, done, acting=False)

    def revert_selected(self):
        chosen = [t for t in tweaks.TWEAKS if t.id in self.selected and self.card_state(t) in REVERTIBLE]
        if not chosen:
            self.message = ("nothing_to_revert", {})
            self.update_footer()
            return
        ctx = self.scan["ctx"]
        if not self.busy:
            self.selected.clear()
        self.start_work(chosen, lambda t: engine.revert(t, ctx), "working_revert", "done_revert", "before_revert")

    def run_action(self, working_key, work, on_done, acting=True):
        """A long action in the background: the window is busy, the footer shows a spinner. While it is acting
        (changing the system) SimpleTool cannot be closed. False: another action is still running, nothing starts."""
        if self.busy:
            self.notify(self.t("update_busy"), C["warn"], ICONS["warning"])
            return False
        self.busy, self.acting = True, acting
        self.message = (working_key, {})
        for tweak_id in self.cards:
            self.paint_card(self.tweak_by_id[tweak_id])
        self.update_footer()

        def done(result):
            self.busy = self.acting = False
            on_done(result)
            if not self.busy:
                self.read_again()

        self.run_job(work, done)
        return True

    def start_work(self, chosen, action, working_key, done_key, snapshot_kind):
        """Takes a "before" snapshot, applies or reverts tweaks in the background, then scans the system again."""
        names = {t.id: self.text("tweaks", t.id)[0] for t in chosen}
        ctx, statuses, failed = self.scan["ctx"], self.status_map(), self.t("snap_failed")
        explorer_failed = self.t("explorer_restart_failed")

        def work():
            errors, broken = [], set()
            try:
                engine.take_snapshot(tweaks.TWEAKS, ctx or engine.Context(), snapshot_kind, statuses, VERSION)
            except OSError as exc:
                errors.append(f"{failed} {exc}")
            for tweak in chosen:
                try:
                    tweak_errors = action(tweak)
                except OSError as exc:  # the saved originals cannot be read or written: the other tweaks still go on
                    tweak_errors = [str(exc)]
                if tweak_errors:
                    broken.add(tweak.id)
                errors += [f"{names[tweak.id]}: {error}" for error in tweak_errors]
            engine.notify_shell()
            # What the changes still need before they show; a tweak that failed does not count
            effects, failure = settle_effects({t.effect for t in chosen if t.effect and t.id not in broken})
            if failure:
                errors.append(f"{explorer_failed} {failure}")
            return errors, effects, len(chosen) - len(broken), collect_scan()

        def done(result):
            self.selected -= {t.id for t in chosen}  # the ticks of the pages stay when a tweak set was applied
            self.snapshots = engine.list_snapshots()
            if isinstance(result, Exception):
                # The work stopped halfway: what was changed is unknown, so the system is read again
                self.start_scan()
                self.notify(self.t("errors_title"), C["warn"], ICONS["warning"])
                self.show_errors([str(result)])
                return
            errors, effects, n, scan = result
            self.take_scan(scan)
            self.message = (done_key, {"n": n, "after": lambda: self.effects_text(effects)})
            self.refresh_view()
            if errors:
                self.notify(self.t("errors_title"), C["warn"], ICONS["warning"])
                self.show_errors(errors)
            else:
                self.notify(self.message_text(), C["ok"], ICONS["check"])

        self.run_action(working_key, work, done)

    def run_job(self, work, done):
        def target():
            try:
                result = work()
            except Exception as exc:  # an error in the background must not silently leave the window busy
                log_error(traceback.format_exc())
                result = exc
            self.jobs.put((done, result))

        threading.Thread(target=target, daemon=True).start()

    def post(self, callback):
        """Runs callback on the window thread: other threads (tray, limiter) never touch Tk themselves."""
        self.jobs.put((lambda _: callback(), None))

    def poll(self):
        try:
            while True:
                try:
                    callback, payload = self.jobs.get_nowait()
                except queue.Empty:
                    break
                try:
                    callback(payload)
                except Exception:  # one failed callback must not stop the queue: the tray and the limiter use it too
                    self.report_error(*sys.exc_info())
            # Same thresholds as automatic garbage collection, but on the window thread
            counts, thresholds = gc.get_count(), gc.get_threshold()
            for generation in (2, 1, 0):
                if thresholds[generation] and counts[generation] > thresholds[generation]:
                    gc.collect(generation)
                    break
        finally:
            try:
                self.poll_job = self.root.after(40, self.poll)
            except tk.TclError:
                pass  # a callback closed the window

    def report_error(self, exc_type, exc, tb):
        """An unexpected error: it goes to error.log, and the first one in a session is also shown."""
        log_error("".join(traceback.format_exception(exc_type, exc, tb)))
        if self.error_shown:
            return
        self.error_shown = True
        try:
            self.show_errors([f"{exc_type.__name__}: {exc}", error_log_path()], "crash_title", "crash_intro",
                             report=True)
        except Exception:  # the window itself may be what is broken
            pass

    def on_destroy(self, event):
        # The window is closed: cancel the queue polling, otherwise Tk calls it after the window is gone
        if event.widget is self.root:
            self.animator.stop()
            for job in [getattr(self, "poll_job", None), getattr(self, "memory_job", None),
                        getattr(self, "update_job", None)] + self.start_jobs:
                if job:
                    self.root.after_cancel(job)
            # The limiter removes its hard caps, the icon leaves the tray
            self.limiter.stop()
            if self.tray:
                self.tray.hide()
            if self.instance:
                self.instance.release()
            gc.enable()  # background threads are stopped: garbage can be collected anywhere again

    # --- Dialogs ---

    def dialog(self, title, icon, color, heading, text, heading_color=None, image=None):
        """A blagotech-style window: icon (or an image: a program's own icon), heading, text. Returns (window,
        content frame)."""
        px = self.px
        win = tk.Toplevel(self.root, bg=C["surface"])
        win.withdraw()
        win.title(title)
        win.transient(self.root)
        win.resizable(False, False)
        body = tk.Frame(win, bg=C["surface"])
        body.pack(padx=px(28), pady=(px(24), px(22)))
        body.columnconfigure(1, weight=1)  # extra width goes to the text, not to the icon column
        badge = Card(body, self.scale, fill=mix(color, C["surface"], 0.14), border=mix(color, C["surface"], 0.4),
                     radius=14, pad=4)
        badge.grid(row=0, column=0, rowspan=2, sticky="nw")
        if image:
            tk.Label(badge.body, image=image, bg=badge.fill).pack(padx=px(7), pady=px(7))
            win.image = image  # kept while the window is open, even when the page reads the list again
        else:
            tk.Label(badge.body, text=icon, font=self.fonts["icon_big"], fg=color, bg=badge.fill).pack(padx=px(8),
                                                                                                         pady=px(6))
        win.heading = tk.Label(body, text=heading, font=self.fonts["dialog"], fg=heading_color or C["text"],
                               bg=C["surface"], anchor="w")  # a window that shows progress changes it
        win.heading.grid(row=0, column=1, sticky="w", padx=(px(16), 0))
        tk.Label(body, text=text, font=self.fonts["body"], fg=C["muted"], bg=C["surface"], justify="left", anchor="w",
                 wraplength=px(440)).grid(row=1, column=1, sticky="w", padx=(px(16), 0), pady=(px(6), 0))
        content = tk.Frame(body, bg=C["surface"])
        content.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(px(18), 0))
        return win, content

    def fade_in_window(self, win, duration=0.22):
        """A window appears smoothly: its opacity goes from 0 to 1."""
        try:
            win.attributes("-alpha", 0.0)
        except tk.TclError:
            return
        self.animator.animate(("window", str(win)), duration, lambda t: win.attributes("-alpha", t))

        def show():  # whatever happens to the animation, the window does not stay invisible
            try:
                win.attributes("-alpha", 1.0)
            except tk.TclError:
                pass

        self.root.after(int(duration * 1000) + 250, show)

    def present(self, win):
        """Shows a dialog over the window, whole and on the same screen, and gives it the input. A dialog that was
        open already gets the input back when this one closes: without that the window under it would take clicks."""
        win.update_idletasks()
        previous = self.root.grab_current()  # after a dialog closed just now has given its own back
        left, top, right, bottom = theme.work_area(self.root)
        width, height = win.winfo_reqwidth(), win.winfo_reqheight() + self.px(40)  # with the title bar
        if self.root.state() == "iconic":  # a minimized window has no place of its own
            x, y = (left + right - width) // 2, (top + bottom - height) // 3
        else:
            x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
            y = self.root.winfo_rooty() + (self.root.winfo_height() - win.winfo_reqheight()) // 3
        win.geometry(f"+{max(left, min(x, right - width))}+{max(top, min(y, bottom - height))}")
        theme.style_title_bar(win)
        theme.set_window_icon(win, ICON_PATH)
        win.bind("<Escape>", lambda e: win.destroy())
        self.fade_in_window(win, 0.16)
        win.deiconify()
        win.grab_set()
        win.focus_set()

        def give_back():
            if previous.winfo_exists() and not self.root.grab_current():
                previous.grab_set()
                previous.focus_set()

        if isinstance(previous, tk.Toplevel):
            win.bind("<Destroy>", lambda e: self.root.after_idle(give_back) if e.widget is win else None, add="+")

    def restart_as_admin(self, error_label=None):
        if self.acting:
            return
        # The new copy must not mistake this one for an already running copy and exit
        if self.instance:
            self.instance.release()
        code = relaunch_as_admin()
        if code > 32:
            self.root.destroy()
            return
        if self.instance and self.instance.acquire():
            self.instance.listen(lambda: self.post(self.show_window))
        if code != 5 and error_label is not None:  # 5 means the user cancelled the UAC prompt
            error_label.configure(text=self.t("admin_failed"))

    def show_admin_dialog(self):
        px = self.px
        win, content = self.dialog(self.t("admin_title"), ICONS["shield"], C["warn"], self.t("admin_title"),
                                   self.t("admin_text"))
        error = tk.Label(content, text="", font=self.fonts["small"], fg=C["warn"], bg=C["surface"], anchor="w")
        error.pack(fill="x")
        GradientButton(content, self.t("admin_restart"), lambda: self.restart_as_admin(error), self.fonts["button"],
                       self.scale, self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("admin_continue"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def startup_dialogs(self):
        """After the terms are accepted: what is new after an update, then a warning about another account or the
        offer of administrator rights. One window at a time: the next opens when the previous one closes."""
        if self.whats_new:
            notes, self.whats_new = self.whats_new, []
            self.show_whats_new(notes, then=self.startup_dialogs)
            return
        if self.other_account:
            self.show_other_account_dialog()
        elif not self.admin:
            self.show_admin_dialog()

    def show_whats_new(self, notes=None, then=None):
        """The notes of the versions that came with an update, newest first; from Help, this version's."""
        px = self.px
        notes = notes or whatsnew.since(None, VERSION)
        win, content = self.dialog(self.t("whatsnew_link"), ICONS["help"], C["accent"],
                                   self.t("whatsnew_title", version=VERSION), self.t("whatsnew_intro"))

        def fill(parent, indent=0):
            bg = parent.cget("bg")
            for version, texts in notes:
                if len(notes) > 1:
                    tk.Label(parent, text=version, font=self.fonts["small_bold"], fg=C["muted"], bg=bg,
                             anchor="w").pack(fill="x", padx=indent, pady=(px(6), px(2)))
                for line in texts.get(self.lang, texts["en"]):
                    row = tk.Frame(parent, bg=bg)
                    row.pack(fill="x", padx=indent, pady=(0, px(6)))
                    tk.Label(row, text="•", font=self.fonts["body"], fg=C["accent"], bg=bg).pack(
                        side="left", anchor="n", padx=(0, px(8)))
                    tk.Label(row, text=line, font=self.fonts["body"], fg=C["text"], bg=bg, anchor="w",
                             justify="left", wraplength=px(440)).pack(side="left", fill="x")

        plain = tk.Frame(content, bg=C["surface"])
        plain.pack(fill="x")
        fill(plain)
        plain.update_idletasks()
        area = theme.work_area(self.root)
        room = min(px(560), area[3] - area[1] - px(300))  # what the heading and the button leave of the screen
        if plain.winfo_reqheight() > room:  # several versions were skipped
            plain.destroy()
            fill(self.scroll_area(win, content, room, True, width=490), indent=px(10))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(12), 0))
        page = f"https://github.com/danilablagorodniy37/SimpleTool/releases/tag/v{VERSION}"
        self.link(buttons, self.t("whatsnew_all"), lambda: self.open_url(page), font="small").pack(side="left")
        GradientButton(buttons, self.t("whatsnew_ok"), win.destroy, self.fonts["button"], self.scale,
                       self.animator, pad=(18, 8)).pack(side="right")
        if then:
            # Whichever way the window closes (the button, Escape, the title bar), the next one follows
            win.bind("<Destroy>", lambda e: self.root.after(150, then) if e.widget is win else None)
        self.present(win)

    def show_other_account_dialog(self):
        running, signed_in = self.other_account
        win, content = self.dialog(self.t("other_account_title"), ICONS["warning"], C["warn"],
                                   self.t("other_account_title"),
                                   self.t("other_account_text", account=running, user=signed_in))
        GradientButton(content, self.t("close"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        self.present(win)

    def show_terms(self, first_run=False):
        """The terms of use. On the first run, and when the terms change, SimpleTool works only after "I accept"."""
        px = self.px
        text = terms.TERMS[self.lang]
        win, content = self.dialog(text["title"], ICONS["info"], C["accent"], text["title"], text["intro"])
        frame = tk.Frame(content, bg=C["bg"])
        frame.pack(fill="both", expand=True)
        box = tk.Text(frame, font=self.fonts["small"], fg=C["text"], bg=C["bg"], relief="flat", wrap="word", width=74,
                      height=min(18, max(10, (self.root.winfo_screenheight() - px(360)) // px(17))), padx=px(14),
                      pady=px(12), highlightthickness=0, cursor="arrow", spacing2=px(1))
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=box.yview, style="Brand.Vertical.TScrollbar")
        box.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        box.pack(side="left", fill="both", expand=True)
        box.tag_configure("muted", foreground=C["muted"])
        box.tag_configure("heading", font=self.fonts["small_bold"], spacing1=px(10), spacing3=px(3))
        box.insert("end", text["updated"], "muted")
        for number, (heading, body) in enumerate(text["sections"], 1):
            box.insert("end", f"\n{number}. {heading}\n", "heading")
            box.insert("end", body)
        box.configure(state="disabled")
        bottom = tk.Frame(content, bg=C["surface"])
        bottom.pack(fill="x", pady=(px(16), 0))
        # The terms in another language: the window opens again, and the whole program switches language
        for code, name in i18n.LANGUAGES:
            if code != self.lang:
                self.link(bottom, name, lambda c=code: self.reopen_terms(win, c, first_run), font="small").pack(
                    side="left", padx=(0, px(12)))
        if first_run:
            GradientButton(bottom, self.t("terms_accept"), lambda: self.accept_terms(win), self.fonts["button"],
                           self.scale, self.animator, pad=(18, 8)).pack(side="right")
            GradientButton(bottom, self.t("terms_exit"), self.quit, self.fonts["button"], self.scale, self.animator,
                           primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        else:
            GradientButton(bottom, self.t("close"), win.destroy, self.fonts["button"], self.scale, self.animator,
                           pad=(18, 8)).pack(side="right")
        self.present(win)
        if first_run:  # closing the window without accepting means not using SimpleTool
            win.protocol("WM_DELETE_WINDOW", self.quit)
            win.bind("<Escape>", lambda e: self.quit())

    def reopen_terms(self, win, lang, first_run):
        win.destroy()
        self.set_language(lang)
        self.show_terms(first_run)

    def accept_terms(self, win):
        self.settings["terms"] = terms.VERSION
        save_settings(self.settings)
        win.destroy()
        self.startup_dialogs()

    def show_errors(self, errors, title_key="errors_title", intro_key="errors_intro", report=False):
        px = self.px
        win, content = self.dialog(self.t(title_key), ICONS["warning"], C["warn"], self.t(title_key),
                                   self.t(intro_key, email=SUPPORT_EMAIL))
        text = tk.Text(content, font=self.fonts["small"], fg=C["text"], bg=C["bg"], relief="flat", wrap="word",
                       width=72, height=min(12, 2 * len(errors) + 1), padx=px(12), pady=px(10), highlightthickness=0)
        text.insert("1.0", "\n\n".join(errors))
        text.configure(state="disabled")
        text.pack(fill="x")
        GradientButton(content, self.t("close"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right", pady=(px(16), 0))
        if report:
            def report_it():
                win.destroy()
                self.show_report()

            GradientButton(content, self.t("report_link"), report_it, self.fonts["button"], self.scale,
                           self.animator, primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)),
                                                                          pady=(px(16), 0))
        self.present(win)

    # --- Restore point before Apply ---

    def show_restore_point_dialog(self, proceed, error=None, kind=""):
        """Asks for a restore point before tweaks are applied. Going on without one takes a second, scarier
        dialog (show_no_restore_point_dialog)."""
        px = self.px
        win, content = self.dialog(self.t("rp_gate_title"), ICONS["shield"], C["warn"], self.t("rp_gate_title"),
                                   self.t(("rp_gate_text" if self.admin else "rp_gate_admin_text") + kind))
        if error is not None:
            failure = tk.Label(content, text=self.t("rp_failed") + (f"\n{error}" if error else ""),
                               font=self.fonts["small"], fg=C["bad"], bg=C["surface"], anchor="w", justify="left",
                               wraplength=px(500))
            failure.pack(fill="x")
            self.link(content, self.t("rp_open_protection"), self.open_system_protection, font="small").pack(
                anchor="w", pady=(px(6), 0))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16) if error is not None else 0, 0))

        def create():
            win.destroy()
            self.create_restore_point(then=proceed,
                                      failed=lambda detail: self.show_restore_point_dialog(proceed, detail, kind))

        def skip():
            win.destroy()
            self.show_no_restore_point_dialog(proceed, kind)

        if self.admin:
            GradientButton(buttons, self.t("rp_gate_create" + kind), create, self.fonts["button"], self.scale,
                           self.animator, pad=(18, 8)).pack(side="right")
        else:
            error_label = tk.Label(content, text="", font=self.fonts["small"], fg=C["warn"], bg=C["surface"],
                                   anchor="w")
            error_label.pack(fill="x", before=buttons)
            GradientButton(buttons, self.t("admin_restart"), lambda: self.restart_as_admin(error_label),
                           self.fonts["button"], self.scale, self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.link(buttons, self.t("rp_gate_skip"), skip, font="small", color=C["dim"]).pack(side="left")
        self.present(win)

    def show_no_restore_point_dialog(self, proceed, kind=""):
        """Going on without a restore point: the risk is spelled out, and the button works only after the user
        ticks that they take it."""
        px = self.px
        red = GradientButton.DANGER[0]
        win, content = self.dialog(self.t("rp_skip_title"), ICONS["warning"], red, self.t("rp_skip_title"),
                                   self.t("rp_skip_text"), heading_color=red)
        row = tk.Frame(content, bg=C["surface"], cursor="hand2")
        row.pack(fill="x")
        box = CheckBox(row, px(18), self.animator)
        box.pack(side="left", anchor="n", pady=(px(2), 0))
        label = tk.Label(row, text=self.t("rp_skip_confirm"), font=self.fonts["small_bold"], fg=C["text"],
                         bg=C["surface"], anchor="w", justify="left", wraplength=px(470))
        label.pack(side="left", fill="x", padx=(px(10), 0))
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(18), 0))

        def go():
            win.destroy()
            proceed()

        def back():
            win.destroy()
            self.show_restore_point_dialog(proceed, kind=kind)

        apply = GradientButton(buttons, self.t("rp_skip_apply" + kind), go, self.fonts["button"], self.scale,
                               self.animator, pad=(18, 8), danger=True)
        apply.pack(side="right")
        apply.set_enabled(False)
        GradientButton(buttons, self.t("back"), back, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))

        def toggle(event=None):
            checked = box.progress < 0.5
            box.set(checked, True)
            apply.set_enabled(checked)

        for widget in (row, box, label):
            widget.bind("<Button-1>", toggle)
        self.present(win)

    def open_system_protection(self):
        """The System Protection tab of System Properties: turning it on, disk space, restore points."""
        try:
            subprocess.Popen(["SystemPropertiesProtection.exe"], creationflags=engine.CREATE_NO_WINDOW)
        except OSError as exc:
            self.show_errors([str(exc)])

    # --- Updates and problem reports ---

    def open_url(self, url):
        try:
            os.startfile(url)
            return True
        except OSError:
            return False

    def check_updates(self):
        """Asks blagotech.uk for the newest version, when the user asks."""
        self.notify(self.t("update_checking"), C["accent"], ICONS["refresh"])
        self.update_asked = True  # the daily check may be on its way already: then its answer is shown
        if self.checking_updates:
            return
        self.checking_updates = True

        def work():
            try:
                return updates.check(VERSION)
            except updates.CheckFailed as exc:
                return exc

        def done(result):
            self.checking_updates = False
            self.show_check_result(result)

        self.run_job(work, done)

    def show_check_result(self, result):
        """The answer to a check the user asked for."""
        self.update_asked = False
        if isinstance(result, Exception):
            self.show_update_failed(str(result))
        elif result["newer"]:
            self.set_available_update(result)
            self.show_update(result)
        else:
            self.notify(self.t("update_latest", version=VERSION), C["ok"], ICONS["check"])

    def daily_update_check(self):
        """Once a day, quietly: a newer version shows as a dot on Help and a notification, nothing more. Whether a day
        has passed is looked at from time to time, as SimpleTool may stay in the tray for weeks; a failed check is
        tried again then."""
        self.update_job = self.root.after(UPDATE_LOOK_MS, self.daily_update_check)
        if not self.settings.get("auto_update_check", True) or self.checking_updates:
            return
        now = datetime.datetime.now(datetime.timezone.utc)
        try:
            last = datetime.datetime.fromisoformat(self.settings.get("update_checked", ""))
        except (TypeError, ValueError):
            last = None
        if last and last.tzinfo and now - last < UPDATE_CHECK_EVERY:
            return
        self.checking_updates = True

        def work():
            try:
                return updates.check(VERSION)
            except updates.CheckFailed as exc:
                return exc

        def done(result):
            self.checking_updates = False
            if not isinstance(result, Exception):
                self.settings["update_checked"] = now.isoformat(timespec="seconds")
                save_settings(self.settings)
            if self.update_asked:
                self.show_check_result(result)
            elif not isinstance(result, Exception) and result["newer"]:
                self.set_available_update(result)
                self.notify(self.t("update_available_toast", version=result["version"]), C["ok"], ICONS["refresh"])

        self.run_job(work, done)

    def set_daily_check(self, on):
        self.settings["auto_update_check"] = bool(on)
        save_settings(self.settings)

    def set_available_update(self, info):
        self.available_update = info
        self.paint_update_badge()

    def paint_update_badge(self):
        try:
            self.help_badge.configure(text="●" if self.available_update else "")
        except (AttributeError, tk.TclError):
            pass

    def show_update(self, info):
        px = self.px
        installable = updater.can_install(info)
        win, content = self.dialog(self.t("update_title"), ICONS["refresh"], C["accent"],
                                   self.t("update_heading", version=info["version"]),
                                   self.t("update_text_install" if installable else "update_text", current=VERSION))
        site = updates.PAGES.get(self.lang, updates.PAGES["en"])

        def go():
            win.destroy()
            if installable:
                self.install_update(info)
            else:
                self.open_url(info["url"] or site)

        GradientButton(content, self.t("update_install" if installable else "update_download"), go,
                       self.fonts["button"], self.scale, self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("update_later"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.link(content, self.t("update_notes"), lambda: self.open_url(info["page"] or site), font="small").pack(
            side="left")
        self.present(win)

    def install_update(self, info):
        """Downloads and checks the new exe, puts it in place of this one and restarts into it. "Acting" all the
        way: closing SimpleTool halfway through the swap would leave no SimpleTool.exe in place."""
        if self.busy:
            self.notify(self.t("update_busy"), C["warn"], ICONS["warning"])
            return
        shown = [-1]

        def progress(done, total):
            percent = int(done * 100 / total) if total else 0
            if percent != shown[0]:
                shown[0] = percent
                self.post(lambda: self.show_progress(percent))

        def finished(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                self.show_install_failed(str(result), info)
                return
            if self.instance:  # the new copy must not take this one for an already running copy and exit
                self.instance.release()
            try:
                updater.start(result)
            except OSError as exc:
                if self.instance and self.instance.acquire():
                    self.instance.listen(lambda: self.post(self.show_window))
                self.show_errors([self.t("update_restart_failed", error=exc)])
                return
            self.root.destroy()

        def work():
            try:
                return updater.install(info, progress)
            except updater.UpdateFailed as exc:
                return exc

        self.run_action("update_preparing", work, finished)

    def show_progress(self, percent):
        if self.acting:
            self.message = ("update_downloading", {"percent": percent})
            self.update_footer()

    def show_install_failed(self, error, info):
        px = self.px
        win, content = self.dialog(self.t("update_install_failed_title"), ICONS["warning"], C["warn"],
                                   self.t("update_install_failed_title"),
                                   self.t("update_install_failed_text", error=error))

        def manual():
            win.destroy()
            self.open_url(info.get("url") or updates.PAGES.get(self.lang, updates.PAGES["en"]))

        GradientButton(content, self.t("update_download_manual"), manual, self.fonts["button"], self.scale,
                       self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("close"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def remove_previous_exe(self, tries=6):
        """After an update the previous exe is still exiting for a moment: its file goes once it is free."""
        if not updater.cleanup() and tries > 1:
            self.start_jobs.append(self.root.after(5000, lambda: self.remove_previous_exe(tries - 1)))

    def show_update_failed(self, error):
        px = self.px
        win, content = self.dialog(self.t("update_failed_title"), ICONS["warning"], C["warn"],
                                   self.t("update_failed_title"), self.t("update_failed_text", error=error))

        def site():
            win.destroy()
            self.open_url(updates.PAGES.get(self.lang, updates.PAGES["en"]))

        GradientButton(content, self.t("update_open_site"), site, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        GradientButton(content, self.t("close"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def show_report(self):
        """Where to send a bug report: an email to SUPPORT_EMAIL with the versions filled in, and the error log."""
        px = self.px
        win, content = self.dialog(self.t("report_title"), ICONS["info"], C["accent"], self.t("report_title"),
                                   self.t("report_text", email=SUPPORT_EMAIL))
        line = tk.Frame(content, bg=C["surface"])
        line.pack(fill="x")
        # A read-only field: the address can be selected and copied by hand too
        address = tk.Entry(line, font=self.fonts["mono"], fg=C["text"], bg=C["bg"], relief="flat",
                           readonlybackground=C["bg"], highlightthickness=0, width=len(SUPPORT_EMAIL) + 2)
        address.insert(0, SUPPORT_EMAIL)
        address.configure(state="readonly")
        address.pack(side="left", ipady=px(6), ipadx=px(8))
        self.link(line, self.t("report_copy"), self.copy_address, font="small").pack(side="left", padx=(px(12), 0))
        # What the letter will say about the PC, so nothing goes in it unseen
        specs = "\n".join(self.system_summary())
        head = tk.Frame(content, bg=C["surface"])
        head.pack(fill="x", pady=(px(14), px(4)))
        tk.Label(head, text=self.t("report_specs"), font=self.fonts["small_bold"], fg=C["muted"], bg=C["surface"],
                 anchor="w").pack(side="left")
        self.link(head, self.t("report_copy_specs"), lambda: self.copy_text(specs, self.t("report_copied_specs")),
                  font="small").pack(side="left", padx=(px(12), 0))
        box = tk.Text(content, font=self.fonts["mono"], fg=C["text"], bg=C["bg"], relief="flat", wrap="word",
                      width=72, height=min(9, specs.count("\n") + 1), padx=px(10), pady=px(8), highlightthickness=0)
        box.insert("1.0", specs)
        box.configure(state="disabled")
        box.pack(fill="x")
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(18), 0))

        def write():
            win.destroy()
            self.write_report()

        GradientButton(buttons, self.t("report_write"), write, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("report_log"), self.open_error_log, self.fonts["button"], self.scale,
                       self.animator, primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def system_summary(self):
        """SimpleTool's own state, then the PC's specifications (sysinfo)."""
        app = (f"SimpleTool: {VERSION}, {'administrator' if self.admin else 'limited mode'}, "
               f"scale {round(self.scale * 100)}%, language {self.lang}, theme {C['name']}")
        try:
            return sysinfo.summary(app)
        except Exception:  # a report must open even if Windows answers something unexpected
            log_error(traceback.format_exc())
            return [app, f"Windows {platform.version()}"]

    def write_report(self):
        subject = self.t("report_subject", version=VERSION)
        body = self.t("report_body", system="\n".join(self.system_summary()))
        url = f"mailto:{SUPPORT_EMAIL}?" + urllib.parse.urlencode({"subject": subject, "body": body},
                                                                  quote_via=urllib.parse.quote)
        if not self.open_url(url):  # no email program is set up: the address goes to the clipboard instead
            self.copy_address()

    def copy_address(self):
        self.copy_text(SUPPORT_EMAIL, self.t("report_copied", email=SUPPORT_EMAIL))

    def copy_text(self, text, message):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.notify(message, C["ok"], ICONS["check"])

    def open_error_log(self):
        """Shows error.log selected in File Explorer, or the data folder if there have been no errors."""
        path = error_log_path()
        try:
            if os.path.exists(path):
                subprocess.Popen(f'explorer.exe /select,"{path}"')
            else:
                os.startfile(engine.data_dir())
        except OSError as exc:
            self.show_errors([str(exc)])


def work_area(root):
    """(left, top, width, height) of the screen without the taskbar."""
    rect = wintypes.RECT()
    try:
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):  # SPI_GETWORKAREA
            return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top
    except (AttributeError, OSError):
        pass
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


def start_failed(exc):
    """SimpleTool could not open its window: a plain Windows message, because Tk itself may be what failed."""
    log_error(traceback.format_exc())
    lang = i18n.detect_language()
    text = i18n.TEXTS[lang]["ui"]["start_failed"].format(error=f"{type(exc).__name__}: {exc}", path=error_log_path(),
                                                         email=SUPPORT_EMAIL)
    ctypes.windll.user32.MessageBoxW(None, text, "SimpleTool", 0x10)  # MB_ICONERROR


def main():
    # Errors in background threads (the limiter, the tray) go to error.log: a windowed exe has no console
    threading.excepthook = lambda args: log_error("".join(traceback.format_exception(
        args.exc_type, args.exc_value, args.exc_traceback)))
    if updater.needs_fresh_start():
        # Started by 0.6.3's update, inside its temporary folder: start once more on our own and step aside
        try:
            updater.start(updater.target())
            return
        except OSError:
            log_error(traceback.format_exc())  # carry on as we are: it works, it only leaves the old exe behind
    instance = tray.SingleInstance()
    if not instance.acquire():
        return  # SimpleTool is already running: its window shows itself
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("blagotech.SimpleTool")
    except (AttributeError, OSError):
        pass
    try:
        root = tk.Tk()
        root.withdraw()
        try:
            root.iconbitmap(default=ICON_PATH)
        except tk.TclError:
            pass
        app = App(root, instance)
    except Exception as exc:
        start_failed(exc)
        return
    # The window fits the screen without the taskbar; px(40) is the title bar and the frame
    left, top, area_width, area_height = work_area(root)
    width = min(app.px(1080), area_width - app.px(40))
    height = min(app.px(740), area_height - app.px(48))
    root.minsize(min(app.px(900), width), min(app.px(580), height))
    root.geometry(f"{width}x{height}+{left + (area_width - width) // 2}+{top + max(0, (area_height - height - app.px(40)) // 3)}")
    theme.style_title_bar(root)
    theme.set_window_icon(root, ICON_PATH)
    app.fade_in_window(root, 0.3)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
