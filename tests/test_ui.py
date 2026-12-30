"""The SimpleTool window: every page, details, language and theme opens without errors, the column is aligned.

The scan reads the real system (read-only). Apply, revert, snapshot restore, restore points and
any change to process memory are blocked by a tripwire during the test: the window cannot change anything.
Nothing goes online either: the update check and opened addresses are replaced.
"""
import datetime
import json
import os
import re
import shutil
import tempfile
import threading
import time
import tkinter as tk
import unittest
import urllib.parse
from unittest import mock

import components
import diagnostics
import engine
import i18n
import limiter
import main
import space
import startup
import storeapps
import terms
import theme
import tweaks
import uninstaller
import updater
import updates
import whatsnew
import winget
import winupdate
from tests.test_diagnostics import event, healthy
from widgets import GradientButton

PROFILE = r"C:\Users\A"  # a made-up user profile for the tests, secret-scan: allow


def forbidden(*args, **kwargs):
    raise AssertionError("the UI test must never change the system")


class Settings(unittest.TestCase):
    def test_settings_that_cannot_be_read_are_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(engine, "data_dir", lambda: tmp):
            path = os.path.join(tmp, "settings.json")
            self.assertEqual(main.load_settings(), {})
            main.save_settings({"lang": "uk"})
            self.assertEqual(main.load_settings(), {"lang": "uk"})
            with mock.patch.object(engine, "when_free", side_effect=PermissionError(13, "in use")):
                self.assertEqual(main.load_settings(), {})
            main.save_settings({"seen_version": "1"})
            with open(path, encoding="utf-8") as f:
                self.assertEqual(json.load(f), {"lang": "uk"}, "the language, theme and terms are still there")
            self.assertEqual(main.load_settings(), {"lang": "uk"})
            main.save_settings({"lang": "en"})
            self.assertEqual(main.load_settings(), {"lang": "en"})


class UiSmoke(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="simpletool-ui-test-")
        # No pop-up notifications, the terms are already accepted
        self.settings = {"lang": "en", "theme": "navy", "tray_hint_shown": True, "terms": terms.VERSION,
                         "seen_version": main.VERSION,
                         "update_checked": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        self.other_account = None
        self.opened = []  # addresses SimpleTool asked Windows to open: a website, an email
        self.started = []  # Windows tools troubleshooting opened
        # Troubleshooting reads made-up facts: a PC with a few problems, read at once
        self.facts = healthy()
        self.facts.update(cpu={"load": 91.0, "top": [("game.exe", 80.0)]}, startup=[f"App {i}" for i in range(14)],
                          events=[event("Microsoft-Windows-Kernel-Power", 41, level=1, args=["0"])],
                          devices=[{"name": "Wi-Fi adapter", "code": 28}], restart_pending=None)
        # Programs: made-up entries; the icon and the "uninstaller" of the first are an existing Windows file
        self.notepad = notepad = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "notepad.exe")
        uninstall = r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
        self.good_folder = os.path.join(self.tmp, "Good Tool")  # its install folder, for "Open file location"
        os.makedirs(self.good_folder)
        self.programs = [
            uninstaller.Program(r"HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\GoodTool", "Good Tool",
                                "Acme", "2.1", 5 * 2 ** 20, datetime.date(2026, 10, 1), location=self.good_folder,
                                icon=(notepad, 0), uninstall=f'"{notepad}" /uninstall', user=True),
            uninstaller.Program(uninstall + r"\Edge", "Microsoft Edge", "Microsoft Corporation", "130.0",
                                removable=False),
            uninstaller.Program(uninstall + r"\OldTool", "Old Tool", size=40 * 2 ** 20,
                                uninstall=r'"C:\nowhere-at-all\unins000.exe"'),
        ]
        # Startup: made-up entries; turning them on and off is recorded instead of written
        self.startup_changes = []
        run = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
        approved = rf"HKCU\{startup.APPROVED}\Run"
        self.startup_entries = [
            startup.Entry(f"run:{run}:Notes", "Notes", f'"{notepad}" /min', notepad, "run", "HKCU", True,
                          (approved, "Notes"), run),
            startup.Entry(f"run:{run}:Gone", "Gone", r'"C:\nowhere-at-all\gone.exe"', r"C:\nowhere-at-all\gone.exe",
                          "run", "HKCU", True, (approved, "Gone"), run),
            startup.Entry("run:HKLM:Tray", "Tray", notepad, notepad, "run", "HKLM", False, (r"HKLM\x", "Tray"),
                          r"HKLM\x"),
            startup.Entry("app:Pkg\\Task", "Store App", "Pkg_1.0_x64__x", "", "app", "HKCU", True, policy=True),
        ]
        self.startup_entries[0].impact = {"cpu": 2500, "disk": 4 * 2 ** 20, "starts": 5}
        # Microsoft Store apps: made-up ones, without logos
        family = "8wekyb3d8bbwe"
        self.store = [storeapps.StoreApp(name, f"{name}_1.0.0.0_x64__{family}", f"{name}_{family}", title, publisher,
                                         "1.0.0.0", size, datetime.date(2026, 9, 1))
                      for name, title, publisher, size in (("Contoso.Notes", "Contoso Notes", "Contoso", 30 * 2 ** 20),
                                                           ("Fabrikam.Paint", "Paint Studio", "Fabrikam", 8 * 2 ** 20),
                                                           ("Contoso.Weather", "Weather", "Contoso", 2 * 2 ** 20))]
        # Packages: two components are missing, one of them comes from a web page
        self.folders = []  # the folders added by the user that each scan got
        runtime, directx, present = (components.Component("dotnet-desktop-6", "x64"), components.Component("directx"),
                                     components.Component("vc2015", "x64", "14.50.35719"))
        runtime.add("Some Game", "loader.exe", "6.0.0")
        for i in range(5):
            directx.add(f"Old Game {i}", "game.exe", "d3dx9_43.dll")
        self.components = {"missing": [directx, runtime], "installed": [present], "programs": 12, "files": 90}
        self.patches = [
            mock.patch.object(startup, "entries", lambda impact=None: list(self.startup_entries)),
            mock.patch.object(startup, "set_enabled", lambda entry, on: self.startup_changes.append((entry.name, on))
                              or setattr(entry, "enabled", on)),
            mock.patch.object(startup, "remove", lambda entry: self.startup_changes.append((entry.name, "removed"))),
            mock.patch.object(engine, "data_dir", lambda: self.tmp),
            mock.patch.object(engine, "apply", forbidden),
            mock.patch.object(engine, "revert", forbidden),
            mock.patch.object(engine, "restore_snapshot", forbidden),
            mock.patch.object(engine, "create_restore_point", forbidden),
            mock.patch.object(main, "relaunch_as_admin", forbidden),
            mock.patch.object(limiter.WindowsApi, "trim", forbidden),
            mock.patch.object(limiter.WindowsApi, "set_hard_limit", forbidden),
            mock.patch.object(limiter.WindowsApi, "clear_hard_limit", forbidden),
            mock.patch.object(main, "load_settings", lambda: dict(self.settings)),
            mock.patch.object(main, "save_settings", lambda s: self.settings.update(s)),
            mock.patch.object(engine, "other_account", lambda: self.other_account),
            mock.patch.object(engine, "recent_restore_point", lambda: None),
            mock.patch.object(updates, "check", forbidden),
            mock.patch.object(main.App, "open_url", lambda app, url: self.opened.append(url) or True),
            mock.patch.object(main.App, "shell_open", lambda app, target, args=None:
                              self.started.append((target, args)) or True),
            mock.patch.object(diagnostics, "gather", self.fake_gather),
            mock.patch.object(uninstaller, "installed_programs", lambda: list(self.programs)),
            mock.patch.object(uninstaller, "find_leftovers", lambda program, others=(): []),
            mock.patch.object(uninstaller, "run_uninstaller", forbidden),
            mock.patch.object(uninstaller, "remove_leftovers", forbidden),
            mock.patch.object(uninstaller, "to_recycle_bin", forbidden),
            mock.patch.object(storeapps, "installed_apps", lambda sizes=True: list(self.store)),
            mock.patch.object(storeapps, "remove", forbidden),
            # Packages: made-up components and updates; winget and Windows Update are never started
            mock.patch.object(components, "places", lambda installed=None, extra=(): self.folders.append(extra)),
            mock.patch.object(components, "scan", lambda report=None, system=None, where=None: self.components),
            mock.patch.object(winget, "run", forbidden),
            mock.patch.object(winupdate, "search", forbidden),
            mock.patch.object(space, "scan", forbidden),
        ]
        for patch in self.patches:
            patch.start()

    def fake_gather(self, report=lambda step: None, api=None, component_folders=()):
        for group in diagnostics.GROUPS:
            report(group)
        return dict(self.facts)

    def tearDown(self):
        for patch in reversed(self.patches):
            patch.stop()
        theme.use("navy")
        theme.clear_cache()  # the images belong to a closed Tk window, the next test needs its own
        shutil.rmtree(self.tmp, ignore_errors=True)

    def pump(self, root, seconds):
        end = time.time() + seconds
        while time.time() < end:
            root.update()
            time.sleep(0.01)

    def open_app(self, admin):
        errors = []
        with mock.patch.object(engine, "is_admin", lambda: admin):
            root = tk.Tk()
            root.geometry("1080x740+40+40")
            app = main.App(root)
        # Errors are collected instead of being shown in a window and written to error.log
        app.report_error = lambda kind, value, tb: errors.append(f"{kind.__name__}: {value}")
        root.report_callback_exception = app.report_error
        deadline = time.time() + 30
        while app.busy and time.time() < deadline:
            self.pump(root, 0.1)
        self.assertFalse(app.busy, "the scan did not finish")
        self.pump(root, 0.5)
        return root, app, errors

    def dialogs(self, root):
        return [w for w in root.winfo_children() if isinstance(w, tk.Toplevel)]

    def widgets(self, parent):
        for child in parent.winfo_children():
            yield child
            yield from self.widgets(child)

    def button(self, dialog, text):
        """The button with this text in a dialog."""
        found = [w for w in self.widgets(dialog) if isinstance(w, GradientButton) and w.itemcget(w.text, "text") == text]
        self.assertEqual(len(found), 1, f"button {text!r}")
        return found[0]

    def click_text(self, dialog, text):
        """Clicks a link or label with this text."""
        found = [w for w in self.widgets(dialog) if isinstance(w, tk.Label) and w.cget("text") == text]
        self.assertEqual(len(found), 1, f"label {text!r}")
        found[0].event_generate("<Button-1>")

    def wait(self, root, condition, seconds=10):
        deadline = time.time() + seconds
        while not condition() and time.time() < deadline:
            self.pump(root, 0.05)
        self.assertTrue(condition(), "timed out")

    def press_apply(self, root, app):
        """Selects one tweak that is not applied yet and presses Apply. Returns the list Apply would act on."""
        started = []
        app.start_work = lambda chosen, *args: started.append([t.id for t in chosen])
        tweak = next(t for t in tweaks.TWEAKS if app.selectable(t) and app.card_state(t) in ("not_applied", "partial"))
        app.show_page(tweak.category, animate=False)  # its card must be on screen to be selected
        self.pump(root, 0.1)
        app.toggle_select(tweak)
        app.apply_selected()
        self.wait(root, lambda: started or self.dialogs(root))
        self.pump(root, 0.1)
        return started, tweak

    def check_every_page(self, root, app):
        for page in main.PAGES:
            app.show_page(page)
            self.pump(root, 0.15)
            if page == "diagnostics":  # the first visit starts the check: its results are shown a moment later
                self.wait(root, lambda: app.diag is not None and app.diag_cards)
            for key, widgets in list(app.cards.items()) + [(k, w) for k, w in app.service_cards.items()]:
                kind = "t" if key in app.cards else "s"
                app.toggle_details((kind, key), widgets)
            for check, widgets in app.diag_cards.items():
                app.toggle_details(("d", check), widgets)
            self.pump(root, 0.4)

    def test_admin_mode(self):
        root, app, errors = self.open_app(admin=True)
        try:
            self.assertEqual(self.dialogs(root), [], "no dialog expected when running as administrator")
            self.assertEqual(set(app.scan["checks"]), {t.id for t in tweaks.TWEAKS})
            self.check_every_page(root, app)
            # column: the right edges of the header buttons, the first card and the Apply button match
            app.show_page("privacy", animate=False)
            self.pump(root, 0.3)
            x0 = root.winfo_rootx()
            card = next(iter(app.cards.values()))["card"]
            edges = {app.controls.winfo_rootx() + app.controls.winfo_width() - x0,
                     card.winfo_rootx() + card.winfo_width() - x0,
                     app.apply_button.winfo_rootx() + app.apply_button.winfo_width() - x0}
            self.assertLessEqual(max(edges) - min(edges), 1, f"right edges differ: {edges}")
            # selecting a tweak enables the buttons, but nothing is pressed: the tripwire would block any apply
            app.toggle_select(tweaks.TWEAKS[0])
            self.assertTrue(app.apply_button.enabled)
            for lang, _ in i18n.LANGUAGES:
                app.set_language(lang)
                self.pump(root, 0.2)
            for name in theme.THEMES:
                app.set_theme(name)
                self.pump(root, 0.2)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_limited_mode(self):
        root, app, errors = self.open_app(admin=False)
        try:
            self.assertEqual(len(self.dialogs(root)), 1, "the administrator dialog must open")
            for dialog in self.dialogs(root):
                dialog.destroy()
            admin_tweak = next(t for t in tweaks.TWEAKS if t.admin and app.status_map()[t.id] != "unavailable")
            self.assertEqual(app.card_state(admin_tweak), "admin")
            self.assertFalse(app.selectable(admin_tweak))
            self.assertEqual(engine.list_snapshots(), [], "no original-state snapshot without administrator rights")
            self.check_every_page(root, app)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_terms_on_first_run(self):
        del self.settings["terms"]
        root, app, errors = self.open_app(admin=False)
        try:
            self.assertEqual(len(self.dialogs(root)), 1, "only the terms: the administrator dialog waits for them")
            self.assertEqual(self.dialogs(root)[0].title(), terms.TERMS["en"]["title"])
            app.reopen_terms(self.dialogs(root)[0], "uk", True)  # the terms in another language
            self.pump(root, 0.2)
            self.assertEqual([d.title() for d in self.dialogs(root)], [terms.TERMS["uk"]["title"]])
            app.accept_terms(self.dialogs(root)[0])
            self.pump(root, 0.2)
            self.assertEqual(self.settings["terms"], terms.VERSION)
            self.assertEqual([d.title() for d in self.dialogs(root)], [i18n.TEXTS["uk"]["ui"]["admin_title"]])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_whats_new_after_an_update(self):
        ui = i18n.TEXTS["en"]["ui"]
        del self.settings["seen_version"]  # 0.6.1 did not record its version: an update from it
        root, app, errors = self.open_app(admin=False)
        try:
            self.assertEqual([d.title() for d in self.dialogs(root)], [ui["whatsnew_link"]],
                             "What's new first, alone")
            self.assertEqual(self.settings["seen_version"], main.VERSION, "shown once")
            self.button(self.dialogs(root)[0], ui["whatsnew_ok"])._click(None)
            self.pump(root, 0.4)
            self.assertEqual([d.title() for d in self.dialogs(root)], [ui["admin_title"]], "then the next window")
            for dialog in self.dialogs(root):
                dialog.destroy()
            app.show_whats_new()  # Help → What's new
            self.pump(root, 0.2)
            self.assertEqual([d.title() for d in self.dialogs(root)], [ui["whatsnew_link"]])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_no_whats_new_on_a_first_run(self):
        del self.settings["seen_version"]
        del self.settings["terms"]
        root, app, errors = self.open_app(admin=True)
        try:
            app.accept_terms(self.dialogs(root)[0])
            self.pump(root, 0.3)
            self.assertEqual(self.dialogs(root), [], "a new user has nothing to compare with")
            self.assertEqual(self.settings["seen_version"], main.VERSION)
        finally:
            root.destroy()

    def test_declining_the_terms_exits(self):
        del self.settings["terms"]
        root, app, errors = self.open_app(admin=True)
        dialog = self.dialogs(root)[0]
        root.tk.call(dialog.protocol("WM_DELETE_WINDOW"))  # the close button of the terms window
        self.assertNotIn("terms", self.settings)
        with self.assertRaises(tk.TclError):
            root.winfo_exists()

    def test_another_account_is_reported(self):
        self.other_account = ("Admin", "Child")
        root, app, errors = self.open_app(admin=True)
        try:
            self.assertEqual([d.title() for d in self.dialogs(root)], [i18n.TEXTS["en"]["ui"]["other_account_title"]])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_apply_after_a_recent_restore_point(self):
        root, app, errors = self.open_app(admin=True)
        try:
            recent = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)
            with mock.patch.object(engine, "recent_restore_point", lambda: recent):
                started, tweak = self.press_apply(root, app)
            self.assertEqual(started, [[tweak.id]])
            self.assertEqual(self.dialogs(root), [])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_apply_creates_a_restore_point_first(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            started, tweak = self.press_apply(root, app)
            self.assertEqual(started, [], "nothing is applied before the restore point")
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["rp_gate_title"])
            # Windows refuses: the dialog comes back with its reason, and Apply still waits
            with mock.patch.object(engine, "create_restore_point", lambda: (False, "Turned off by policy", False)):
                self.button(dialog, ui["rp_gate_create"])._click(None)
                self.wait(root, lambda: self.dialogs(root) and not app.busy)
            dialog = self.dialogs(root)[0]
            texts = " ".join(w.cget("text") for w in self.widgets(dialog) if isinstance(w, tk.Label))
            self.assertIn("Turned off by policy", texts)
            self.assertEqual(started, [])
            with mock.patch.object(engine, "create_restore_point", lambda: (True, "", True)):
                self.button(dialog, ui["rp_gate_create"])._click(None)
                self.wait(root, lambda: started)
            self.assertEqual(started, [[tweak.id]])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_apply_without_a_restore_point_needs_the_tick(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            started, tweak = self.press_apply(root, app)
            self.click_text(self.dialogs(root)[0], ui["rp_gate_skip"])
            self.pump(root, 0.2)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["rp_skip_title"])
            apply = self.button(dialog, ui["rp_skip_apply"])
            self.assertFalse(apply.enabled, "the button works only after the tick")
            apply._click(None)
            self.assertEqual(started, [])
            self.click_text(dialog, ui["rp_skip_confirm"])
            self.assertTrue(apply.enabled)
            apply._click(None)
            self.pump(root, 0.1)
            self.assertEqual(started, [[tweak.id]])
            self.assertEqual(self.dialogs(root), [])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_limited_mode_asks_for_administrator_rights_before_apply(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=False)
        try:
            for dialog in self.dialogs(root):
                dialog.destroy()
            started, tweak = self.press_apply(root, app)
            self.assertEqual(started, [])
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["rp_gate_title"])
            self.button(dialog, ui["admin_restart"])  # restarting is the way to a restore point
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_update_check(self):
        ui = i18n.TEXTS["en"]["ui"]
        exe = "https://github.com/danilablagorodniy37/SimpleTool/releases/download/v9.9/SimpleTool.exe"
        root, app, errors = self.open_app(admin=True)
        try:
            newer = {"version": "9.9", "newer": True, "url": exe, "page": None}
            with mock.patch.object(updates, "check", lambda current: newer):
                app.check_updates()
                self.wait(root, lambda: self.dialogs(root))
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["update_title"])
            self.button(dialog, ui["update_download"])._click(None)
            self.assertEqual(self.opened, [exe])

            def offline(current):
                raise updates.CheckFailed("getaddrinfo failed")

            with mock.patch.object(updates, "check", offline):
                app.check_updates()
                self.wait(root, lambda: self.dialogs(root))
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["update_failed_title"])
            self.button(dialog, ui["update_open_site"])._click(None)
            self.assertEqual(self.opened[-1], updates.PAGES["en"])

            with mock.patch.object(updates, "check", lambda current: dict(newer, newer=False)):
                app.check_updates()
                self.wait(root, lambda: not app.checking_updates)
            self.pump(root, 0.1)
            self.assertEqual(self.dialogs(root), [], "the latest version is only a notification")
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_daily_update_check(self):
        ui = i18n.TEXTS["en"]["ui"]
        del self.settings["update_checked"]  # never checked: due now
        newer = {"version": "9.9", "newer": True, "url": None, "page": None, "sha256": None, "size": None}
        asked = []
        root, app, errors = self.open_app(admin=True)
        try:
            with mock.patch.object(updates, "check", lambda current: asked.append(current) or newer):
                app.daily_update_check()
                self.wait(root, lambda: not app.checking_updates)
                self.pump(root, 0.1)
                self.assertEqual(asked, [main.VERSION])
                self.assertEqual(app.help_badge.cget("text"), "●", "a dot on Help, no window")
                self.assertEqual(self.dialogs(root), [])
                self.assertIn("update_checked", self.settings)
                menu = app.help_menu()
                labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
                          if menu.type(i) != "separator"]
                self.assertIn("● " + ui["update_install_menu"].format(version="9.9"), labels)
                app.daily_update_check()  # checked a moment ago: not again today
                self.pump(root, 0.2)
                self.assertEqual(len(asked), 1)
                app.set_daily_check(False)
                del self.settings["update_checked"]
                app.daily_update_check()
                self.pump(root, 0.2)
                self.assertEqual(len(asked), 1, "turned off in Help")
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_update_in_one_click(self):
        ui = i18n.TEXTS["en"]["ui"]
        info = {"version": "9.9", "newer": True, "url": updater.RELEASES + "v9.9/SimpleTool.exe", "page": None,
                "sha256": "a" * 64, "size": 10}
        started = []
        exe = "C:/Tools/SimpleTool.exe"
        root, app, errors = self.open_app(admin=True)
        try:
            with mock.patch.object(updater, "can_install", lambda i: True), \
                    mock.patch.object(updater, "install", lambda i, progress: (progress(5, 10), exe)[1]), \
                    mock.patch.object(updater, "start", started.append):
                # It fails first: the window says so, and the running version stays
                with mock.patch.object(updater, "install", mock.Mock(side_effect=updater.UpdateFailed("no space"))):
                    app.show_update(info)
                    self.button(self.dialogs(root)[0], ui["update_install"])._click(None)
                    self.wait(root, lambda: self.dialogs(root))
                self.assertEqual(self.dialogs(root)[0].title(), ui["update_install_failed_title"])
                self.assertEqual(started, [])
                for dialog in self.dialogs(root):
                    dialog.destroy()
                app.show_update(info)
                self.button(self.dialogs(root)[0], ui["update_install"])._click(None)
                self.wait(root, lambda: started)
                self.pump(root, 0.2)
            self.assertEqual(started, [exe])
            with self.assertRaises(tk.TclError):
                root.winfo_exists()  # this copy exits for the new one
        finally:
            try:
                root.destroy()
            except tk.TclError:
                pass

    def test_report_a_problem(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_report()
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["report_title"])
            shown = [w.get("1.0", "end").strip() for w in self.widgets(dialog) if isinstance(w, tk.Text)]
            self.button(dialog, ui["report_write"])._click(None)
            self.assertTrue(self.opened[-1].startswith(f"mailto:{main.SUPPORT_EMAIL}?subject=SimpleTool%20"))
            self.assertIn(main.VERSION, self.opened[-1])
            # The letter carries the specifications the window showed
            body = urllib.parse.unquote(self.opened[-1].split("body=", 1)[1])
            self.assertTrue(shown and "Processor: " in shown[0] and shown[0] in body, body)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_troubleshooting(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=False)
        try:
            for dialog in self.dialogs(root):
                dialog.destroy()
            self.assertIsNone(app.diag, "the check waits until its page is opened")
            self.assertEqual(app.nav["diagnostics"]["count"].cget("text"), "")
            app.show_page("diagnostics")
            self.pump(root, 0.1)
            self.assertTrue(app.diag_running)
            self.assertEqual(app.message_label.cget("text"), ui["diag_running"])
            self.assertEqual(set(app.diag_rows), set(diagnostics.STEPS), "the scan screen lists the live tests too")
            self.wait(root, lambda: not app.diag_running and app.diag_cards)
            found = {f.check: f.severity for f in app.diag if f.severity != "ok"}
            self.assertEqual(found, {"cpu_load": "warning", "startup_apps": "warning", "crashes": "warning",
                                     "devices": "warning", "pending_restart": "unknown"})
            self.assertEqual(app.nav["diagnostics"]["count"].cget("text"), "4")
            self.assertEqual(set(app.diag_cards), {f.check for f in app.diag})
            # The live tests have their own group, icon and cards; their buttons open Windows tools too
            live = {f.check for f in app.diag if f.group == "live"}
            self.assertEqual(live, {c for c, g in diagnostics.CHECKS if g == "live"} - {"dead_shares"})
            self.assertIn(main.GROUP_ICONS["live"], main.ICONS)
            app.toggle_details(("d", "connection"), app.diag_cards["connection"])
            self.pump(root, 0.5)
            lines = [w.cget("text") for w in self.widgets(app.diag_cards["connection"]["inner"])
                     if isinstance(w, tk.Label)]
            self.assertTrue(any(line.startswith("Router 192.168.1.1: 0% lost, 1 ms on average") for line in lines), lines)
            self.button(app.diag_cards["connection"]["inner"], ui["act_network_status"])._click(None)
            self.assertEqual(self.started, [("ms-settings:network-status", None)])
            self.started.clear()
            app.toggle_details(("d", "disk_latency"), app.diag_cards["disk_latency"])
            self.pump(root, 0.5)
            self.button(app.diag_cards["disk_latency"]["inner"], ui["act_resmon"])._click(None)
            self.assertEqual(self.started, [("resmon.exe", None)])
            self.started.clear()
            # Details show the explanation, the lines and the buttons; a button opens its Windows tool
            app.toggle_details(("d", "devices"), app.diag_cards["devices"])
            self.pump(root, 0.5)
            inner = app.diag_cards["devices"]["inner"]
            self.button(inner, ui["act_devices"])._click(None)
            self.assertEqual(self.started, [("devmgmt.msc", None)])
            app.toggle_details(("d", "cpu_load"), app.diag_cards["cpu_load"])
            self.pump(root, 0.5)
            self.click_text(app.diag_cards["cpu_load"]["inner"], "game.exe — 80%")
            # A suggestion inside SimpleTool goes to its page
            app.toggle_details(("d", "ram_load"), app.diag_cards["ram_load"])
            self.pump(root, 0.5)
            self.button(app.diag_cards["ram_load"]["inner"], ui["act_memory"])._click(None)
            self.pump(root, 0.2)
            self.assertEqual(app.page, "memory")
            # Scan again reads the system once more; another language keeps the results
            self.facts["cpu"] = {"load": 5.0, "top": []}
            app.show_page("diagnostics")
            app.rescan_diagnostics()
            self.assertIsNone(app.diag)
            self.wait(root, lambda: not app.diag_running and app.diag_cards)
            self.assertEqual(app.nav["diagnostics"]["count"].cget("text"), "3")
            for lang, _ in i18n.LANGUAGES:
                app.set_language(lang)
                self.pump(root, 0.2)
                self.assertTrue(app.diag_cards)
            for name in theme.THEMES:
                app.set_theme(name)
                self.pump(root, 0.2)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_changes_that_need_explorer(self):
        with mock.patch.object(engine, "restart_explorer", return_value=True) as restart:
            self.assertEqual(main.settle_effects({"restart"}), ({"restart"}, None))
            restart.assert_not_called()
            self.assertEqual(main.settle_effects({"explorer", "signout"}), ({"explorer", "signout"}, None))
            restart.assert_called_once()
        with mock.patch.object(engine, "restart_explorer", return_value=False):
            self.assertEqual(main.settle_effects({"explorer"}), ({"signout"}, None))
        with mock.patch.object(engine, "restart_explorer", side_effect=OSError("denied")):
            self.assertEqual(main.settle_effects({"explorer", "restart"}), ({"signout", "restart"}, "denied"))

    def test_restoring_a_snapshot_says_what_the_changes_need(self):
        """Like Apply and Revert: Explorer is restarted for the tweaks that need it, and only when they changed."""
        root, app, errors = self.open_app(admin=True)
        try:
            tweak = next(t for t in tweaks.TWEAKS if t.effect == "explorer" and t.id in app.scan["checks"])
            before = app.scan["checks"][tweak.id][0]
            after = "not_applied" if before == "applied" else "applied"
            real = main.collect_scan

            def scan(changed):
                def collect(report=lambda step: None):
                    found = real(report)
                    found["checks"] = dict(app.scan["checks"])
                    if changed:
                        found["checks"][tweak.id] = (after, *found["checks"][tweak.id][1:])
                    return found
                return collect

            for changed in (True, False):
                with mock.patch.object(engine, "restore_snapshot", lambda tweaks, data, ctx: []), \
                        mock.patch.object(engine, "take_snapshot", lambda *args: None), \
                        mock.patch.object(engine, "notify_shell", lambda: None), \
                        mock.patch.object(engine, "restart_explorer", return_value=True) as restart, \
                        mock.patch.object(main, "collect_scan", scan(changed)):
                    app.restore_snapshot({"tweaks": {}, "created": "2026-10-01T10:00:00"})
                    self.wait(root, lambda: not app.busy, seconds=40)
                self.assertEqual(restart.called, changed)
                self.assertEqual(app.message[0], "snap_restored")
                explorer = i18n.TEXTS["en"]["ui"]["after_explorer"]
                self.assertEqual(app.message[1]["after"](), explorer if changed else "")
                self.assertEqual(explorer in app.message_label.cget("text"), changed)
                app.scan["checks"][tweak.id] = (before, *app.scan["checks"][tweak.id][1:])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_one_tweak_that_cannot_save_its_original_does_not_stop_the_others(self):
        root, app, errors = self.open_app(admin=True)
        try:
            chosen, tried, shown = tweaks.TWEAKS[:2], [], []
            app.show_errors = shown.extend

            def action(tweak):
                tried.append(tweak.id)
                if len(tried) == 1:
                    raise OSError("the file is in use")
                return []

            with mock.patch.object(engine, "take_snapshot", lambda *args: None), \
                    mock.patch.object(engine, "notify_shell", lambda: None), \
                    mock.patch.object(engine, "restart_explorer", return_value=True):
                app.start_work(chosen, action, "working_apply", "done_apply", "before_apply")
                self.wait(root, lambda: not app.busy, seconds=40)
            self.assertEqual(tried, [t.id for t in chosen])
            self.assertEqual(app.message[1]["n"], 1, "the one that failed does not count as applied")
            self.assertEqual(len(shown), 1)
            self.assertIn("the file is in use", shown[0])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_an_error_in_the_restore_point_check_is_not_a_restore_point(self):
        """PowerShell blocked by a policy: the gate stays closed, whatever goes wrong behind it."""
        root, app, errors = self.open_app(admin=True)
        try:
            for problem in (PermissionError(13, "blocked"), RuntimeError("too slow"), ValueError("odd answer")):
                with mock.patch.object(engine, "recent_restore_point", side_effect=problem):
                    started, tweak = self.press_apply(root, app)
                self.assertEqual(started, [], problem)
                dialog, = self.dialogs(root)
                self.assertEqual(dialog.title(), i18n.TEXTS["en"]["ui"]["rp_gate_title"])
                dialog.destroy()
                app.clear_selection()
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_a_dialog_under_another_one_gets_the_input_back(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_whats_new()
            first, = self.dialogs(root)
            app.show_errors(["one"])
            second = next(w for w in self.dialogs(root) if w is not first)
            self.assertIs(root.grab_current(), second)
            second.destroy()
            self.pump(root, 0.1)
            self.assertIs(root.grab_current(), first, "otherwise the window under it takes clicks")
            # A button that closes its dialog and opens another in the same click
            app.show_errors(["two"])
            second = next(w for w in self.dialogs(root) if w is not first)
            second.destroy()
            app.show_errors(["three"])
            third = next(w for w in self.dialogs(root) if w is not first)
            third.destroy()
            self.pump(root, 0.1)
            self.assertIs(root.grab_current(), first)
            first.destroy()
            self.pump(root, 0.1)
            self.assertIsNone(root.grab_current())
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_one_action_at_a_time(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.busy = True
            ran = []
            self.assertFalse(app.run_action("working_apply", lambda: ran.append(1), lambda result: None))
            app.start_batch_uninstall(self.programs[:1])
            app.start_store_batch(self.store[:1])
            self.assertEqual(self.dialogs(root), [], "a window without a close button must not stay")
            self.assertEqual(ran, [])
            # What was refused keeps its ticks
            ticked = tweaks.TWEAKS[5].id
            app.selected = {ticked}
            with mock.patch.object(app, "ensure_restore_point", lambda proceed: proceed()), \
                    mock.patch.object(app, "card_state", lambda tweak: "available"):
                app.apply_selected()
            with mock.patch.object(app, "card_state", lambda tweak: "applied"):
                app.revert_selected()
            self.assertEqual(app.selected, {ticked})
            app.busy = False
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_dialogs_fit_the_screen(self):
        """The notes of many skipped versions scroll; a window left of the main screen keeps its dialogs there."""
        root, app, errors = self.open_app(admin=True)
        try:
            app.set_language("ru")
            app.show_whats_new(whatsnew.since("0.5", main.VERSION))
            dialog, = self.dialogs(root)
            self.pump(root, 0.3)
            left, top, right, bottom = theme.work_area(root)
            self.assertGreaterEqual(dialog.winfo_rooty(), top)
            self.assertLessEqual(dialog.winfo_rooty() + dialog.winfo_height(), bottom)
            dialog.destroy()
            with mock.patch.object(theme, "work_area", lambda window: (-1920, 0, 0, 1040)), \
                    mock.patch.object(root, "winfo_rootx", lambda: -1500):
                app.show_errors(["one"])
            dialog, = self.dialogs(root)
            x = int(re.search(r"\+(-?\d+)\+-?\d+$", dialog.geometry()).group(1))
            self.assertTrue(-1920 <= x < 0, dialog.geometry())
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_shortcuts_with_a_russian_layout(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("privacy", animate=False)

            def press(keycode, widget=root, keysym="??", state=4):
                app.other_layout(mock.Mock(keysym=keysym, keycode=keycode, widget=widget, state=state))
                self.pump(root, 0.05)

            press(65, keysym="a")
            self.assertEqual(app.selected, set(), "a Latin letter has its own binding")
            press(65, state=4 | 0x20000)
            self.assertEqual(app.selected, set(), "AltGr is not Ctrl")
            press(65)
            self.assertTrue(app.selected)
            with mock.patch.object(app.search_entry, "focus_set") as focus:
                press(70)
            focus.assert_called_once()
            entry = app.search_entry
            entry.insert(0, "abc")
            press(65, entry)
            self.assertEqual(entry.selection_get(), "abc")
            press(88, entry)
            self.assertEqual(entry.get(), "")
            press(86, entry)
            self.assertEqual(entry.get(), "abc")
            self.assertTrue(root.bind_all("<Control-KeyPress>"))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_the_footer_message_belongs_to_its_page_and_language(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("privacy", animate=False)
            app.message = ("done_apply", {"n": 3, "after": lambda: app.effects_text({"restart"})})
            app.set_language("ru")
            ru = i18n.TEXTS["ru"]["ui"]
            self.assertEqual(app.message_label.cget("text"), ru["done_apply"].format(n=3, after=ru["after_restart"]))
            app.show_page("memory", animate=False)
            self.assertNotIn(ru["after_restart"], app.message_label.cget("text"))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_a_tweak_set_leaves_the_ticks(self):
        root, app, errors = self.open_app(admin=True)
        try:
            chosen, ticked = tweaks.TWEAKS[0], tweaks.TWEAKS[5]
            app.selected = {ticked.id}
            with mock.patch.object(engine, "take_snapshot", lambda *args: None), \
                    mock.patch.object(engine, "notify_shell", lambda: None), \
                    mock.patch.object(engine, "restart_explorer", return_value=True), \
                    mock.patch.object(app, "selectable", lambda tweak: True):
                app.start_work([chosen], lambda tweak: [], "working_apply", "done_apply", "before_apply")
                self.wait(root, lambda: not app.busy, seconds=40)
            self.assertEqual(app.selected, {ticked.id})
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_a_list_that_changes_while_it_is_read_is_read_again(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("programs", animate=False)
            self.wait(root, lambda: app.programs is not None and not app.programs_loading)
            gate, reads = threading.Event(), []

            def slow():
                reads.append(len(self.programs))
                found = list(self.programs)
                gate.wait(10)
                return found

            with mock.patch.object(uninstaller, "installed_programs", slow):
                app.load_programs(force=True)
                self.wait(root, lambda: reads)
                self.programs.pop()  # a second program is removed while the list is read
                app.load_programs(force=True)
                gate.set()
                self.wait(root, lambda: not app.programs_loading and len(reads) == 2)
            self.assertEqual(len(app.programs), 2)
            # Someone typing in the search field goes on typing in the new page
            app.program_entry.insert(0, "good")
            app.program_entry.icursor(2)
            with mock.patch.object(root, "focus_get", lambda: app.program_entry):
                app.show_programs_again()
            self.assertEqual((app.program_entry.get(), app.program_entry.index("insert")), ("good", 2))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_the_overview_counts_follow_a_new_scan(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("programs", animate=False)
            self.wait(root, lambda: app.programs is not None and not app.programs_loading)
            self.assertEqual(app.installed_count(), 3)
            self.programs.pop()
            app.show_page("overview", animate=False)
            app.rescan()
            self.wait(root, lambda: not app.busy, seconds=40)
            self.assertEqual(app.installed_count(), 2)
            app.load_startup()
            self.wait(root, lambda: app.startup is not None)
            self.assertEqual(app.startup_counts(), (3, 4))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_an_update_check_the_user_asks_for_is_always_answered(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            gate, said = threading.Event(), []
            app.notify = lambda text, *args: said.append(text)

            def check(version):
                gate.wait(10)
                return {"newer": False, "version": version}

            app.settings["auto_update_check"] = True
            app.settings.pop("update_checked", None)
            with mock.patch.object(updates, "check", check):
                app.daily_update_check()
                app.check_updates()  # while the daily check is on its way
                gate.set()
                self.wait(root, lambda: not app.checking_updates)
            self.assertEqual(said, [ui["update_checking"], ui["update_latest"].format(version=main.VERSION)])
            self.assertIn("update_checked", app.settings)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_details_opened_and_closed_quickly_keep_their_colors(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("privacy", animate=False)
            self.pump(root, 0.3)
            tweak_id, widgets = next(iter(app.cards.items()))
            app.toggle_details(("t", tweak_id), widgets)
            self.pump(root, 1.0)
            colors = [w.cget("fg") for w in self.widgets(widgets["inner"]) if isinstance(w, tk.Label)]
            for _ in range(6):
                app.toggle_details(("t", tweak_id), widgets)
                self.pump(root, 0.06)
            self.pump(root, 1.0)
            self.assertEqual([w.cget("fg").lower() for w in self.widgets(widgets["inner"]) if isinstance(w, tk.Label)],
                             [color.lower() for color in colors])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_deleting_a_snapshot_asks_first(self):
        ui = i18n.TEXTS["en"]["ui"]
        path = os.path.join(engine.snapshots_dir(), "manual-test.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"kind": "manual", "created": "2026-10-20T12:00:00", "tweaks": {}}, f)
        root, app, errors = self.open_app(admin=True)
        try:
            data = next(d for p, d in app.snapshots if p == path)
            app.confirm_delete(path, data)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["snap_delete_title"])
            self.assertTrue(os.path.exists(path), "nothing is deleted before the answer")
            self.button(dialog, ui["snap_delete_ok"])._click(None)
            self.assertFalse(os.path.exists(path))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def shown_programs(self, app):
        """The names of the program cards on the Programs page, top to bottom."""
        cards = {card: program.name for program, card in app.program_rows}
        return [cards[w] for w in app.list_frame.pack_slaves() if w in cards]

    def program_card(self, app, name):
        return next(card for program, card in app.program_rows if program.name == name)

    def texts(self, parent):
        return [w.cget("text") for w in self.widgets(parent) if isinstance(w, tk.Label)]

    def open_programs(self, admin):
        root, app, errors = self.open_app(admin=admin)
        for dialog in self.dialogs(root):  # the administrator dialog of the limited mode
            dialog.destroy()
        app.show_page("programs", animate=False)
        self.wait(root, lambda: app.program_rows)
        return root, app, errors

    def test_recommended(self):
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("privacy", animate=False)
            self.pump(root, 0.2)  # the links take clicks once they are drawn
            self.click_text(app.links, i18n.TEXTS["en"]["ui"]["recommended"])
            expected = {t.id for t in tweaks.TWEAKS if t.category == "privacy" and t.id in tweaks.RECOMMENDED
                        and app.selectable(t) and app.card_state(t) != "applied"}
            self.assertEqual(app.selected, expected)
            app.clear_selection()
            app.show_page("context", animate=False)
            self.assertNotIn(i18n.TEXTS["en"]["ui"]["recommended"], self.texts(app.links), "no recommended menus")
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_tweak_sets(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("snapshots", animate=False)
            self.pump(root, 0.1)
            # Saving: the applied tweaks go to the file the user picks
            target = os.path.join(self.tmp, "set.json")
            with mock.patch("tkinter.filedialog.asksaveasfilename", lambda **kw: target):
                self.button(app.list_frame, ui["set_export"])._click(None)
            with open(target, encoding="utf-8") as f:
                saved = json.load(f)
            applied = [t.id for t in tweaks.TWEAKS if app.card_state(t) == "applied"]
            self.assertEqual((saved["simpletool"], saved["tweaks"]), ("tweak set", applied))
            # Applying a set: only the tweaks not applied here are offered; unknown ids are left out
            todo = [t.id for t in tweaks.TWEAKS if app.selectable(t) and app.card_state(t) == "not_applied"][:3]
            with open(target, "w", encoding="utf-8") as f:
                json.dump({"simpletool": "tweak set", "version": 1, "tweaks": todo + applied[:1] + ["no_such"]}, f)
            chosen = []
            app.apply_selected = lambda ids=None: chosen.append(set(app.selected) if ids is None else ids)
            app.show_tweak_set(target)
            dialog = self.dialogs(root)[-1]
            self.assertIn(ui["set_heading"].format(n=len(todo)), self.texts(dialog))
            self.button(dialog, ui["set_apply"].format(n=len(todo)))._click(None)
            self.assertEqual(chosen, [set(todo)])
            self.assertEqual(app.selected, set(), "the ticks of the pages stay as they were")
            # Not a set: nothing opens
            with open(target, "w", encoding="utf-8") as f:
                f.write("{}")
            count = len(self.dialogs(root))
            app.show_tweak_set(target)
            self.assertEqual(len(self.dialogs(root)), count)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_search(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            app.show_page("system", animate=False)
            app.search_var.set("  CONTEXT   menu ")
            self.wait(root, lambda: app.page == "search")
            names = {i18n.TEXTS["en"]["tweaks"][t.id][0] for t in app.search_matches("context menu")}
            self.assertEqual(set(app.cards), {t.id for t in app.search_matches("context menu")})
            self.assertTrue(names and all(app.text("tweaks", i) for i in app.cards))
            self.assertEqual(app.header.itemcget(app.h_title, "text"), ui["search_title"])
            self.assertTrue(app.apply_button.winfo_manager(), "found tweaks are applied from here")
            self.assertFalse(app.indicator.winfo_manager(), "no menu item is marked")
            # Ticking a found tweak works as on its own page
            tweak = next(app.tweak_by_id[i] for i in app.cards if app.selectable(app.tweak_by_id[i]))
            app.toggle_select(tweak)
            self.assertIn(tweak.id, app.selected)
            app.clear_selection()
            # Pages by their names, and the English names of tweaks in every language
            self.assertEqual(app.search_pages("startup"), ["startup"])
            app.lang = "ru"
            self.assertIn("widgets", [t.id for t in app.search_matches("widgets")])
            app.lang = "en"
            # Nothing found
            app.search_var.set("zzzz-no-such-tweak")
            self.wait(root, lambda: not app.cards)
            self.assertIn(ui["search_none"].format(query="zzzz-no-such-tweak"), self.texts(app.list_frame))
            # Clearing the field goes back to the page the search started from
            app.search_var.set("")
            self.wait(root, lambda: app.page == "system")
            # A page's heading in the results opens that page
            app.search_var.set("clock")  # a word of a tweak, not of the page's name: the heading is the only link
            self.wait(root, lambda: app.page == "search")
            self.click_text(app.list_frame, i18n.TEXTS["en"]["categories"]["taskbar"][0])
            self.wait(root, lambda: app.page == "taskbar")
            self.assertEqual(app.search_var.get(), "")
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_startup_page(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=False)
        try:
            for dialog in self.dialogs(root):  # the administrator dialog of the limited mode
                dialog.destroy()
            app.show_page("startup", animate=False)
            self.wait(root, lambda: app.startup_rows)
            cards = {entry.name: card for entry, card in app.startup_rows}
            names = {card: name for name, card in cards.items()}
            self.assertEqual([names[w] for w in app.list_frame.pack_slaves() if w in names],
                             ["Gone", "Notes", "Store App", "Tray"], "dead entries first, then those that start")
            self.assertEqual(app.nav["startup"]["count"].cget("text"), "3/4")
            self.assertEqual(app.startup_count.cget("text"), ui["startup_count"].format(on=3, n=4))
            self.assertIn(ui["startup_high"], [w.itemcget(w.label, "text") for w in self.widgets(cards["Notes"])
                                               if isinstance(w, main.Pill)])
            self.assertIn(ui["startup_missing"], self.texts(cards["Gone"]))
            self.assertIn(ui["startup_policy"], self.texts(cards["Store App"]))
            self.assertIn(ui["startup_admin"], self.texts(app.list_frame))
            self.assertFalse(app.apply_button.winfo_manager(), "nothing to apply on this page")
            # Turning a program off; one for every account needs the rights
            toggles = {name: next(w for w in self.widgets(cards[name]) if isinstance(w, main.Toggle))
                       for name in ("Notes", "Tray")}
            toggles["Notes"]._click(None)
            self.assertEqual(self.startup_changes, [("Notes", False)])
            self.assertEqual(app.nav["startup"]["count"].cget("text"), "2/4")
            toggles["Tray"]._click(None)
            self.assertEqual(self.startup_changes, [("Notes", False)], "not changed without the rights")
            self.assertFalse(toggles["Tray"].on)
            # The filter shows the ones that are off
            app.filter_startup("off")
            self.assertEqual({names[w] for w in app.list_frame.pack_slaves() if w in names}, {"Notes", "Tray"})
            app.filter_startup("all")
            # A dead entry is removed with one click; the page is built again without it
            self.button(cards["Gone"], ui["startup_remove"])._click(None)
            self.assertEqual(self.startup_changes[-1], ("Gone", "removed"))
            self.assertEqual(sorted(e.name for e, c in app.startup_rows), ["Notes", "Store App", "Tray"])
            self.pump(root, 0.2)  # the rebuilt page is drawn before its links take clicks
            self.click_text(app.links, ui["startup_settings"])
            self.assertEqual(self.started[-1], ("ms-settings:startupapps", None))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_programs(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_programs(admin=True)
        try:
            self.assertEqual(self.shown_programs(app), ["Good Tool", "Microsoft Edge", "Old Tool"])
            self.assertEqual(app.nav["programs"]["count"].cget("text"), "3")
            self.assertIn(self.programs[0].key, app.program_icons, "its own icon")
            # "Open file location": the folder of a program whose place is known; none for one whose place is not
            good = self.program_card(app, "Good Tool")
            self.assertNotIn(ui["prog_location"], self.texts(self.program_card(app, "Microsoft Edge")))
            self.click_text(good, ui["prog_location"])
            self.assertEqual(self.started[-1], (self.good_folder, None))
            self.assertEqual(app.program_count.cget("text"),
                             ui["prog_count"].format(n=3, size=app.size_text(45 * 2 ** 20)))
            edge = self.program_card(app, "Microsoft Edge")
            self.assertIn(ui["prog_not_removable"], self.texts(edge))
            self.assertFalse([w for w in self.widgets(edge) if isinstance(w, GradientButton)], "no button")
            self.button(self.program_card(app, "Old Tool"), ui["prog_clean_up"])
            # Search and order work on the cards already built
            app.program_search.set("acme")
            self.assertEqual(self.shown_programs(app), ["Good Tool"])
            self.assertEqual(app.program_count.cget("text"), ui["prog_found"].format(n=1, total=3))
            app.program_search.set("")
            app.sort_programs("size")
            self.assertEqual(self.shown_programs(app), ["Old Tool", "Good Tool", "Microsoft Edge"])
            app.sort_programs("name")
            # Uninstalling: a question first, the restore point check, the uninstaller, then what it left
            recent = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)
            calls, removed = [], []
            leftovers = [{"kind": "folder", "path": rf"{PROFILE}\AppData\Roaming\Good Tool", "name": "", "size": 2048},
                         {"kind": "key", "path": r"HKCU\Software\Good Tool", "name": "", "size": 0}]

            def run(program):
                calls.append(("run", program.name))
                self.programs.remove(program)
                return 0

            def find(program, others):
                calls.append(("find", sorted(p.name for p in others)))
                return leftovers

            self.button(self.program_card(app, "Good Tool"), ui["prog_uninstall"])._click(None)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["prog_confirm_title"])
            with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                    mock.patch.object(uninstaller, "run_uninstaller", run), \
                    mock.patch.object(uninstaller, "still_installed", lambda program: False), \
                    mock.patch.object(uninstaller, "find_leftovers", find):
                self.button(dialog, ui["prog_uninstall"])._click(None)
                self.wait(root, lambda: self.dialogs(root) and self.dialogs(root)[0].title() == ui["prog_left_title"])
            self.assertEqual(calls, [("run", "Good Tool"), ("find", ["Microsoft Edge", "Old Tool"])])
            # Everything is ticked; what is unticked stays
            dialog = self.dialogs(root)[0]
            self.click_text(dialog, r"HKCU\Software\Good Tool")
            with mock.patch.object(uninstaller, "remove_leftovers",
                                   lambda program, items: removed.append(items) or (self.tmp, [])):
                self.button(dialog, ui["prog_left_remove"])._click(None)
                self.wait(root, lambda: removed and not app.busy)
            self.assertEqual(removed, [leftovers[:1]])
            self.assertIn(ui["prog_left_done"].format(n=1), self.texts(app.toaster.card))
            # The list is read again: the program is gone
            self.wait(root, lambda: not app.programs_loading and len(app.programs) == 2 and app.program_rows)
            self.assertEqual(self.shown_programs(app), ["Microsoft Edge", "Old Tool"])
            # An entry whose uninstaller is gone: only the leftovers are looked for, nothing is run (tripwire)
            self.button(self.program_card(app, "Old Tool"), ui["prog_clean_up"])._click(None)
            dialog = self.dialogs(root)[0]
            self.assertIn(ui["prog_confirm_missing"], self.texts(dialog))
            with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                    mock.patch.object(uninstaller, "find_leftovers", lambda program, others: []):
                self.button(dialog, ui["prog_clean_up"])._click(None)
                self.wait(root, lambda: not app.busy and not self.dialogs(root))
            self.assertIn(ui["prog_clean"].format(name="Old Tool"), self.texts(app.toaster.card))
            self.wait(root, lambda: not app.programs_loading)  # the list is read again after each removal
            # The uninstaller was cancelled: the program stays, nothing is looked for
            self.programs[:] = [uninstaller.Program("k", "Kept Tool", uninstall=f'"{self.notepad}" /uninstall',
                                                    user=True)]
            app.load_programs(force=True)
            self.wait(root, lambda: not app.programs_loading and self.shown_programs(app) == ["Kept Tool"])
            self.button(self.program_card(app, "Kept Tool"), ui["prog_uninstall"])._click(None)
            with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                    mock.patch.object(uninstaller, "run_uninstaller", lambda program: 1602), \
                    mock.patch.object(uninstaller, "still_installed", lambda program: True):
                self.button(self.dialogs(root)[0], ui["prog_uninstall"])._click(None)
                self.wait(root, lambda: not app.busy and not self.dialogs(root))
            self.assertIn(ui["prog_kept"].format(name="Kept Tool"), self.texts(app.toaster.card))
            # Every language and theme on this page
            for lang, _ in i18n.LANGUAGES:
                app.set_language(lang)
                self.pump(root, 0.2)
            for name in theme.THEMES:
                app.set_theme(name)
                self.pump(root, 0.2)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_leftovers_of_programs_removed_without_simpletool(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_programs(admin=True)  # SimpleTool keeps the list it read
        try:
            recent = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)
            # Two programs are removed through Windows' settings; one of them left a folder
            old = self.programs.pop(2)
            edge = self.programs.pop(1)
            left = {old.key: [{"kind": "folder", "path": rf"{PROFILE}\AppData\Roaming\Old Tool", "name": "",
                               "size": 4096}],
                    edge.key: [{"kind": "key", "path": r"HKCU\Software\Edge Helper", "name": "", "size": 0}]}
            # Stopped by tearDown before the patches of setUp, so that the real search comes back
            finding = mock.patch.object(uninstaller, "find_leftovers",
                                        lambda program, others: left.get(program.key, []))
            self.patches.append(finding)
            finding.start()
            app.load_programs(force=True)
            self.wait(root, lambda: not app.programs_loading and len(app.programs_gone) == 2)
            self.assertIn(ui["prog_gone_title"], self.texts(app.list_frame))
            self.assertEqual(self.shown_programs(app), ["Good Tool"])
            # What one left is shown first, and removed after the restore point check
            removed = []
            buttons = [w for w in self.widgets(app.list_frame) if isinstance(w, GradientButton)
                       and w.itemcget(w.text, "text") == ui["prog_clean_up"]]
            self.assertEqual(len(buttons), 2)
            card = next(card for card in app.page_cards if old.name in self.texts(card))
            self.button(card, ui["prog_clean_up"])._click(None)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["prog_left_title"])
            with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                    mock.patch.object(uninstaller, "remove_leftovers",
                                      lambda program, items: removed.append((program.name, items)) or (self.tmp, [])):
                self.button(dialog, ui["prog_left_remove"])._click(None)
                self.wait(root, lambda: removed and not app.busy and not app.programs_loading)
            self.assertEqual(removed, [("Old Tool", left[old.key])])
            self.assertEqual([entry[0].name for entry in app.programs_gone], ["Microsoft Edge"])
            # The other one: the user keeps what it left, and it is not offered again
            self.click_text(app.list_frame, ui["prog_gone_hide"])
            self.assertEqual(app.programs_gone, [])
            self.assertNotIn(ui["prog_gone_title"], self.texts(app.list_frame))
            app.load_programs(force=True)
            self.wait(root, lambda: not app.programs_loading)
            self.assertEqual(app.programs_gone, [])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_several_programs_at_once(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_programs(admin=True)
        try:
            recent = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)
            good, edge, old = self.programs
            # Ticked by the check box or the name; Edge cannot be removed, so it cannot be ticked
            self.assertFalse(app.program_boxes[edge.key].enabled)
            self.click_text(self.program_card(app, "Good Tool"), "Good Tool")
            app.program_boxes[old.key].event_generate("<Button-1>")
            self.assertEqual(app.program_selected, {good.key, old.key})
            # The footer, in sight wherever the list is scrolled, says how many and offers to uninstall them
            self.assertEqual(app.message_label.cget("text"),
                             ui["prog_selected"].format(n=2) + "  ·  " + app.size_text(45 * 2 ** 20))
            self.assertTrue(app.program_remove_button.winfo_manager() and app.program_remove_button.enabled)
            self.assertFalse(app.apply_button.winfo_manager(), "Apply is for tweaks")
            calls, removed = [], []
            left = {good.key: [{"kind": "folder", "path": rf"{PROFILE}\AppData\Roaming\Good Tool", "name": "",
                                "size": 2048}],
                    old.key: [{"kind": "key", "path": r"HKCU\Software\Old Tool", "name": "", "size": 0},
                              {"kind": "folder", "path": rf"{PROFILE}\AppData\Local\Old Tool", "name": "",
                               "size": 4096}]}

            def run(program):
                calls.append(program.name)
                self.programs.remove(program)
                return 0

            app.program_remove_button._click(None)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["prog_batch_title"])
            self.assertTrue({"Good Tool", "Old Tool"} <= set(self.texts(dialog)))
            done = ui["prog_batch_finished"].format(removed=2, n=2)
            with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                    mock.patch.object(uninstaller, "run_uninstaller", run), \
                    mock.patch.object(uninstaller, "still_installed", lambda program: False), \
                    mock.patch.object(uninstaller, "find_leftovers", lambda program, others: left.get(program.key, [])):
                self.button(dialog, ui["prog_batch_go"].format(n=2))._click(None)
                self.wait(root, lambda: self.dialogs(root) and done in self.texts(self.dialogs(root)[0]))
            self.assertEqual(calls, ["Good Tool"], "the uninstaller of Old Tool is gone: only its leftovers")
            progress = self.dialogs(root)[0]
            self.assertEqual(self.texts(progress).count(ui["prog_state_removed"]), 2)
            # Everything both left, in one list; what is unticked stays
            self.button(progress, ui["prog_batch_next"])._click(None)
            dialog = self.dialogs(root)[0]
            self.assertIn(ui["prog_batch_left_heading"].format(n=2), self.texts(dialog))
            self.click_text(dialog, r"HKCU\Software\Old Tool")
            with mock.patch.object(uninstaller, "remove_leftovers",
                                   lambda program, items: removed.append((program.name, items)) or (self.tmp, [])):
                self.button(dialog, ui["prog_left_remove"])._click(None)
                self.wait(root, lambda: removed and not app.busy and not app.programs_loading)
            self.assertEqual(removed, [("Good Tool", left[good.key]), ("Old Tool", left[old.key][1:])])
            self.assertEqual(app.program_selected, set())
            self.assertFalse(app.program_remove_button.enabled, "nothing is ticked any more")
            # Other pages get Apply and Revert back
            app.show_page("privacy", animate=False)
            self.assertTrue(app.apply_button.winfo_manager())
            self.assertFalse(app.program_remove_button.winfo_manager())
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_microsoft_store_apps(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_programs(admin=False)  # Store apps need no administrator rights
        try:
            app.switch_program_source("store")
            self.wait(root, lambda: not app.store_loading and app.program_rows
                      and app.program_rows[0][0] in self.store)
            self.assertEqual(self.shown_programs(app), ["Contoso Notes", "Paint Studio", "Weather"])
            self.assertEqual(app.program_count.cget("text"),
                             ui["store_count"].format(n=3, size=app.size_text(40 * 2 ** 20)))
            self.assertIn(ui["store_note"], self.texts(app.list_frame))
            self.assertNotIn(ui["prog_admin"], self.texts(app.list_frame))
            self.assertEqual(app.nav["programs"]["count"].cget("text"), "3", "the count of the desktop programs")
            self.assertEqual(app.message_label.cget("text"), ui["store_footer"])
            self.pump(root, 0.1)
            self.click_text(self.program_card(app, "Paint Studio"), ui["store_page"])
            self.assertEqual(self.started[-1], ("ms-windows-store://pdp/?PFN=Fabrikam.Paint_8wekyb3d8bbwe", None))
            app.program_search.set("contoso")
            self.assertEqual(self.shown_programs(app), ["Contoso Notes", "Weather"])
            app.program_search.set("")
            app.sort_programs("size")
            self.assertEqual(self.shown_programs(app), ["Contoso Notes", "Paint Studio", "Weather"])
            app.sort_programs("name")
            notes, paint, weather = self.store
            # One app: a question, then Remove-AppxPackage; the list read again says it is gone
            removed = []

            def remove(item):
                removed.append(item.full_name)
                self.store.remove(item)

            self.assertTrue(self.button(self.program_card(app, "Weather"), ui["prog_uninstall"]).enabled)
            self.button(self.program_card(app, "Weather"), ui["prog_uninstall"])._click(None)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["store_confirm_title"])
            self.assertIn(ui["store_confirm_text"], self.texts(dialog))
            with mock.patch.object(storeapps, "remove", remove), \
                    mock.patch.object(storeapps, "still_installed", lambda item: item in self.store):
                self.button(dialog, ui["prog_uninstall"])._click(None)
                self.wait(root, lambda: not app.busy and not app.store_loading and len(app.program_rows) == 2)
            self.assertEqual(removed, [weather.full_name], "no restore point: it would not bring a Store app back")
            self.assertIn(ui["store_removed"].format(name="Weather"), self.texts(app.toaster.card))
            # Several at once, ticked by the box or the name; Windows keeps one of them
            app.program_boxes[notes.key].event_generate("<Button-1>")
            self.click_text(self.program_card(app, "Paint Studio"), "Paint Studio")
            self.assertEqual(app.store_selected, {notes.key, paint.key})
            self.assertEqual(app.program_selected, set(), "the desktop programs keep their own ticks")
            self.assertEqual(app.message_label.cget("text"),
                             ui["prog_selected"].format(n=2) + "  ·  " + app.size_text(38 * 2 ** 20))
            app.program_remove_button._click(None)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["store_batch_title"])
            self.assertTrue({"Contoso Notes", "Paint Studio"} <= set(self.texts(dialog)))
            done = ui["store_batch_finished"].format(removed=1, n=2)

            def remove_some(item):
                removed.append(item.full_name)
                if item is notes:
                    self.store.remove(item)

            with mock.patch.object(storeapps, "remove", remove_some), \
                    mock.patch.object(storeapps, "still_installed", lambda item: item in self.store):
                self.button(dialog, ui["prog_batch_go"].format(n=2))._click(None)
                self.wait(root, lambda: self.dialogs(root) and done in self.texts(self.dialogs(root)[0]))
                progress = self.dialogs(root)[0]
                self.assertEqual(self.texts(progress).count(ui["prog_state_removed"]), 1)
                self.assertEqual(self.texts(progress).count(ui["prog_state_kept"]), 1)
                self.button(progress, ui["prog_batch_close"])._click(None)
                self.wait(root, lambda: not app.busy and not app.store_loading)
            self.assertEqual(removed[1:], [notes.full_name, paint.full_name])
            self.assertEqual(app.store_selected, {paint.key}, "the one Windows kept stays ticked")
            self.assertEqual(self.shown_programs(app), ["Paint Studio"])
            # A failure is shown, not raised
            with mock.patch.object(storeapps, "remove", lambda item: (_ for _ in ()).throw(OSError("0x80073CFA"))):
                self.button(self.program_card(app, "Paint Studio"), ui["prog_uninstall"])._click(None)
                self.button(self.dialogs(root)[0], ui["prog_uninstall"])._click(None)
                self.wait(root, lambda: not app.busy and self.dialogs(root))
            self.assertIn(ui["store_failed"].format(name="Paint Studio"), self.texts(app.toaster.card))
            for dialog in self.dialogs(root):
                dialog.destroy()
            self.wait(root, lambda: not app.store_loading)
            # Back to the programs, with their own list; every language and theme on the Store view
            app.switch_program_source("desktop")
            self.assertEqual(self.shown_programs(app), ["Good Tool", "Microsoft Edge", "Old Tool"])
            app.switch_program_source("store")
            for lang, _ in i18n.LANGUAGES:
                app.set_language(lang)
                self.pump(root, 0.2)
            for name in theme.THEMES:
                app.set_theme(name)
                self.pump(root, 0.2)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_store_apps_of_another_account(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_programs(admin=True)
        try:
            with mock.patch.object(storeapps, "installed_apps", lambda sizes=True: None):
                app.switch_program_source("store")
                self.wait(root, lambda: not app.store_loading and app.store_apps is not None)
            self.pump(root, 0.2)
            self.assertIn(ui["store_other_account"], self.texts(app.list_frame))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_missing_components(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            self.assertIsNone(app.found_components, "nothing is read before the page is opened")
            app.show_page("packages", animate=False)
            self.wait(root, lambda: app.found_components and not app.components_loading)
            self.pump(root, 0.2)
            texts = self.texts(app.list_frame)
            self.assertIn(".NET Desktop Runtime 6 (x64)", texts)
            self.assertIn(ui["comp_needed"].format(names="Some Game"), texts)
            self.assertIn(ui["comp_needed"].format(
                names=ui["comp_more"].format(names="Old Game 0, Old Game 1, Old Game 2", n=2)), texts)
            self.assertEqual(app.nav["packages"]["count"].cget("text"), "2")
            self.button(app.list_frame, ui["comp_page"])._click(None)
            self.assertEqual(self.opened, [components.PAGES["directx"]])
            # Installing: what is about to happen, a restore point, then winget with exactly this package
            asked = []
            recent = datetime.datetime.now(datetime.timezone.utc)
            with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                    mock.patch.object(winget, "run", lambda arguments, timeout: asked.append(arguments) or (0, "")):
                self.button(app.list_frame, ui["comp_install"])._click(None)
                dialog, = self.dialogs(root)
                self.assertIn(ui["comp_batch_text"], self.texts(dialog))
                self.assertEqual(asked, [])
                self.components = {"missing": [], "installed": [], "programs": 12, "files": 90}
                self.button(dialog, ui["comp_batch_go"].format(n=1))._click(None)
                done = ui["pkg_finished"].format(done=1, n=1)
                self.wait(root, lambda: self.dialogs(root) and done in self.texts(self.dialogs(root)[0]))
            self.assertEqual([a[a.index("--id") + 1] for a in asked], ["Microsoft.DotNet.DesktopRuntime.6"])
            self.button(self.dialogs(root)[0], ui["prog_batch_close"])._click(None)
            self.wait(root, lambda: ui["comp_clear_title"] in self.texts(app.list_frame))
            self.assertEqual(app.nav["packages"]["count"].cget("text"), "")
            # A folder of an unpacked game is remembered and read; a folder of everything is refused
            with mock.patch("tkinter.filedialog.askdirectory", lambda **kw: self.good_folder):
                app.add_component_folder()
            self.wait(root, lambda: not app.components_loading)
            self.assertEqual(self.settings["component_folders"], [self.good_folder])
            self.assertEqual(self.folders[-1], [self.good_folder])
            with mock.patch("tkinter.filedialog.askdirectory", lambda **kw: os.environ["ProgramFiles"]):
                app.add_component_folder()
            self.assertEqual(self.settings["component_folders"], [self.good_folder])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_a_failed_component_scan_is_not_a_clean_one(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=True)
        try:
            with mock.patch.object(components, "scan", mock.Mock(side_effect=OSError("no"))):
                app.show_page("packages", animate=False)
                self.wait(root, lambda: app.found_components)
            self.pump(root, 0.2)
            self.assertIn(ui["comp_error"], self.texts(app.list_frame))
            self.assertNotIn(ui["comp_clear_title"], self.texts(app.list_frame))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_program_updates(self):
        ui = i18n.TEXTS["en"]["ui"]
        good = self.programs[0]
        good.name, good.version = "WinRAR 7.01 (64-bit)", "7.01.0"
        found = [winget.Update("RARLab.WinRAR", good.name, "7.01.0", "7.30", local=r"ARP\User\X64\GoodTool"),
                 winget.Update("A.Tool", "A Tool", "1.0", "1.1"), winget.Update("B.Tool", "B Tool", "1.0", "2.0"),
                 winget.Update("C.Tool", "C Tool", "1.0", "1.1 beta")]
        root, app, errors = self.open_app(admin=True)
        try:
            app.package_view = "updates"
            app.show_page("packages", animate=False)
            self.pump(root, 0.2)
            self.assertIsNone(app.updates, "nothing goes online before the button is pressed")
            self.assertFalse(app.updates_button.winfo_manager())
            # winget is not there: the page says where to get it
            with mock.patch.object(winget, "updates", mock.Mock(side_effect=winget.WingetError("missing"))):
                self.button(app.list_frame, ui["upd_check"])._click(None)
                self.wait(root, lambda: app.updates_error)
            self.button(app.list_frame, ui["upd_get_winget"])._click(None)
            self.assertTrue(self.started[-1][0].startswith("ms-windows-store:"))
            with mock.patch.object(winget, "updates", lambda: list(found)):
                app.load_updates()
                self.wait(root, lambda: app.updates)
                self.pump(root, 0.2)
                texts = self.texts(app.list_frame)
                self.assertLess(texts.index(good.name), texts.index("A Tool"), "the dangerous version comes first")
                self.assertTrue(app.danger(found[0]))
                self.click_text(app.list_frame, ui["upd_tick"])
                self.assertEqual(app.updates_selected, {"RARLab.WinRAR", "A.Tool"}, "no test and new main versions")
                self.assertEqual(app.message_label.cget("text"), ui["upd_selected"].format(n=2))
                # An update that is hidden stays away until the next version
                app.hide_update(found[1], True)
                self.pump(root, 0.2)
                self.assertNotIn("A Tool", self.texts(app.list_frame))
                self.assertEqual(app.updates_selected, {"RARLab.WinRAR"})
                self.assertEqual(self.settings["updates_hidden"], {"A.Tool": "1.1"})
                app.hide_update(found[1], False)
                self.pump(root, 0.2)
                app.toggle_update(found[1])
                asked, recent = [], datetime.datetime.now(datetime.timezone.utc)

                def run(arguments, timeout):
                    asked.append(arguments[arguments.index("--id") + 1])
                    return (0, "") if asked[-1] == "A.Tool" else (0x8A150101, "The application is running")

                with mock.patch.object(engine, "recent_restore_point", lambda: recent), \
                        mock.patch.object(winget, "run", run):
                    app.updates_button._click(None)
                    self.button(self.dialogs(root)[0], ui["upd_batch_go"].format(n=2))._click(None)
                    done = ui["pkg_finished"].format(done=1, n=2)
                    self.wait(root, lambda: any(done in self.texts(d) for d in self.dialogs(root)))
                self.assertEqual(sorted(asked), ["A.Tool", "RARLab.WinRAR"])
                # The one that failed is explained, stays ticked, and the list is read again
                self.assertTrue(any(ui["pkg_out_in_use"] in text for d in self.dialogs(root) for text in self.shown(d)))
                found.pop(1)
                progress = next(d for d in self.dialogs(root) if done in self.texts(d))
                self.button(progress, ui["prog_batch_close"])._click(None)
                self.wait(root, lambda: app.updates and len(app.updates) == 3)
            self.assertEqual(app.updates_selected, {"RARLab.WinRAR"})
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def shown(self, dialog):
        """Every text of a dialog, the ones in text boxes too."""
        return self.texts(dialog) + [w.get("1.0", "end") for w in self.widgets(dialog) if isinstance(w, tk.Text)]

    def test_windows_update_search(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_app(admin=False)
        try:
            app.package_view = "windows"
            app.show_page("packages", animate=False)
            self.pump(root, 0.2)
            with mock.patch.object(winupdate, "search", mock.Mock(side_effect=winupdate.SearchError("No service"))):
                self.button(app.list_frame, ui["win_check"])._click(None)
                self.wait(root, lambda: app.offers_error)
            self.assertTrue(any("No service" in text for text in self.texts(app.list_frame)))
            offers = [winupdate.Offer("KB1", size=5 * 2 ** 20),
                      winupdate.Offer("Monitor", True, 1024, "Dell", "AW", datetime.date(2022, 3, 23))]
            with mock.patch.object(winupdate, "search", lambda: offers):
                self.button(app.list_frame, ui["upd_again"])._click(None)
                self.wait(root, lambda: app.offers)
            self.pump(root, 0.2)
            self.button(app.list_frame, ui["win_open_drivers"])._click(None)
            self.assertEqual(self.started, [("ms-settings:windowsupdate-optionalupdates", None)])
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_disk_space(self):
        ui, texts = i18n.TEXTS["en"]["ui"], i18n.TEXTS["en"]["space"]
        root, app, errors = self.open_app(admin=False)
        try:
            for dialog in self.dialogs(root):  # the offer to restart as administrator holds the clicks
                dialog.destroy()
            app.show_page("space", animate=False)
            self.pump(root, 0.2)
            drive = app.space_drive
            report = space.Report(drive)
            report.total, report.free, report.files, report.unread = 100 * 2 ** 30, 9 * 2 ** 30, 1000, 3
            report.places = [space.Place("docker", "yours", 20 * 2 ** 30, [self.tmp], ("command", "docker system prune")),
                             space.Place("temp", "cache", 2 * 2 ** 30, [self.tmp], ("open", "ms-settings:storagesense")),
                             space.Place("windows", "windows", 15 * 2 ** 30, [self.tmp], None)]
            report.folders, report.large = [(self.good_folder, 5 * 2 ** 30)], [(self.notepad, 2 ** 30)]
            report.projects = {"venv": (3 * 2 ** 30, 4), "node_modules": (5, 1)}

            def scan(name, progress, stop):
                progress(500, 2 ** 30)
                return report

            with mock.patch.object(space, "scan", scan):
                self.button(app.list_frame, ui["space_start"].format(drive=drive))._click(None)
                self.wait(root, lambda: app.space_reports)
            self.pump(root, 0.3)
            shown = self.texts(app.list_frame)
            for key in ("docker", "temp", "windows", "venv"):
                self.assertIn(texts[key][0], shown)
            self.assertNotIn(texts["node_modules"][0], shown, "too small to name")
            self.assertIn(ui["space_unread"].format(n=3), shown)
            links = [w for w in self.widgets(app.list_frame) if isinstance(w, tk.Label)
                     and w.cget("text") == ui["details_show"]]
            for link in links:
                link.event_generate("<Button-1>")
            self.pump(root, 0.6)
            self.assertEqual(errors, [])
            self.assertIn(texts["venv"][1].format(n=4), self.texts(app.list_frame))
            self.button(app.list_frame, ui["space_copy"].format(command="docker system prune"))._click(None)
            self.assertEqual(root.clipboard_get(), "docker system prune")
            self.button(app.list_frame, ui["space_tool_storage"])._click(None)
            self.assertEqual(self.started, [("ms-settings:storagesense", None)])
            app.reveal_path(self.notepad)
            self.assertIn("/select,", self.started[-1][1])
            # A reading that was stopped does not replace the finished one
            stopped = space.Report(drive)
            stopped.stopped = True
            with mock.patch.object(space, "scan", lambda *args: stopped):
                app.start_space()
                self.wait(root, lambda: not app.space_running)
            self.assertIs(app.space_reports[drive], report)
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_the_programs_page_keeps_its_place(self):
        # Reading the list again (after an uninstall) does not throw the page back to its top
        self.programs += [uninstaller.Program(f"k{i}", f"Tool {i:02}", uninstall=f'"{self.notepad}"', user=True)
                          for i in range(40)]
        root, app, errors = self.open_programs(admin=True)
        try:
            app.canvas.yview_moveto(0.5)
            self.pump(root, 0.2)
            top = app.canvas.canvasy(0)
            self.assertGreater(top, 0)
            app.load_programs(force=True)
            self.wait(root, lambda: not app.programs_loading)
            self.pump(root, 0.3)
            self.assertAlmostEqual(app.canvas.canvasy(0), top, delta=app.px(4))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_programs_without_administrator_rights(self):
        ui = i18n.TEXTS["en"]["ui"]
        root, app, errors = self.open_programs(admin=False)
        try:
            self.assertIn(ui["prog_admin"], self.texts(app.list_frame))
            # Installed for this account only: it can go; installed for every account: it needs the rights
            self.assertTrue(self.button(self.program_card(app, "Good Tool"), ui["prog_uninstall"]).enabled)
            self.assertFalse(self.button(self.program_card(app, "Old Tool"), ui["prog_clean_up"]).enabled)
            # Windows creates restore points only for administrators: the dialog says so, for a program
            self.button(self.program_card(app, "Good Tool"), ui["prog_uninstall"])._click(None)
            self.button(self.dialogs(root)[0], ui["prog_uninstall"])._click(None)
            self.pump(root, 0.1)
            dialog = self.dialogs(root)[0]
            self.assertEqual(dialog.title(), ui["rp_gate_title"])
            self.assertIn(ui["rp_gate_admin_text_programs"], self.texts(dialog))
            self.assertEqual(errors, [])
        finally:
            root.destroy()

    def test_memory_limiter_and_tray(self):
        root, app, errors = self.open_app(admin=True)
        destroyed = False
        try:
            for dialog in self.dialogs(root):
                dialog.destroy()
            app.show_page("memory")
            deadline = time.time() + 30
            while app.installed is None and time.time() < deadline:  # programs are found in the background
                self.pump(root, 0.1)
            self.assertIsInstance(app.installed, list)
            self.pump(root, 0.3)
            if len(app.installed) > main.INSTALLED_VISIBLE:
                app.toggle_installed()
                self.pump(root, 0.3)
            self.assertFalse(app.limiter.active())
            self.assertIsNone(app.tray, "no tray icon while the limiter is off")
            # A program name no process has: the limiter has nothing to change
            app.add_rule("simpletool-test-absent.exe", 700)
            app.add_rule("explorer.exe", 700)  # a system process cannot be added
            rules = app.limiter.snapshot()["config"]["rules"]
            self.assertEqual([r["name"] for r in rules], ["simpletool-test-absent"])
            app.change_rule("simpletool-test-absent", title="Test program")
            app.rebuild_memory()
            self.pump(root, 0.3)
            self.pump(root, 0.3)
            app.mem["toggle"]._click(None)
            self.pump(root, 0.3)
            self.assertTrue(app.limiter.active())
            self.assertTrue(app.tray.visible(), "the tray icon shows while the limiter works")
            self.assertEqual(app.nav["memory"]["count"].cget("text"), "1")
            # The close button hides the window to the tray, Open in the icon menu brings it back
            app.on_close()
            self.pump(root, 0.2)
            self.assertTrue(app.hidden)
            self.assertEqual(root.state(), "withdrawn")
            app.on_tray_command(main.TRAY_OPEN)
            self.pump(root, 0.2)
            self.assertFalse(app.hidden)
            self.assertEqual(root.state(), "normal")
            # Exiting is not allowed while tweaks are being applied
            app.acting = True
            app.on_tray_command(main.TRAY_EXIT)
            self.pump(root, 0.2)
            self.assertTrue(root.winfo_exists())
            app.acting = False
            for lang, _ in i18n.LANGUAGES:
                app.set_language(lang)
                self.pump(root, 0.2)
            self.assertEqual(errors, [])
            tray_icon, worker = app.tray, app.limiter._thread
            app.on_tray_command(main.TRAY_EXIT)
            destroyed = True
            self.assertFalse(tray_icon.visible())
            self.assertFalse(worker.is_alive(), "the limiter stops with the window")
        finally:
            if not destroyed:
                root.destroy()


if __name__ == "__main__":
    unittest.main()
