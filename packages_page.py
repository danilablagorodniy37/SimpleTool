"""The Packages page: components programs miss, newer versions of the installed programs, and what Windows Update has.

A part of main.App (a mixin): it uses the window's fonts, cards, dialogs and background jobs.
"""
import datetime
import os
import threading
import tkinter as tk
import tkinter.filedialog as filedialog
import traceback

import advisories
import components
import uninstaller
import winget
import winupdate
from theme import C, CATEGORY_COLORS, mix
from widgets import Card, CheckBox, GradientButton, Pill, ProgressBar, Segmented

VIEWS = ("missing", "updates", "windows")
ICON = 32
APP_INSTALLER = "ms-windows-store://pdp/?ProductId=9NBLGGH4NNS1"  # App Installer, which brings winget
NAMED = 3  # programs named on a component's line; the details have them all


class PackagesPage:
    def init_packages(self):
        self.package_view = "missing"
        self.found_components = None   # the answer of components.scan(); read when the page is opened
        self.components_loading = False
        self.component_status = None   # (label, bar) of the page while the scan runs
        self.updates = None            # [winget.Update]; asked for only when the user presses the button
        self.updates_loading = False
        self.updates_error = None      # (kind, text) of the last search
        self.updates_time = None
        self.updates_selected = set()  # ids ticked to be updated together
        self.updates_shown_hidden = False
        self.update_boxes = {}         # id -> CheckBox of the page
        self.update_programs = {}      # id -> uninstaller.Program of the installed list
        self.update_icons = {}         # id -> PhotoImage
        self.offers = None             # [winupdate.Offer]
        self.offers_loading = False
        self.offers_error = None

    # --- The page ---

    def build_packages_page(self):
        px = self.px
        self.update_boxes, self.component_status = {}, None
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(12)))
        self.page_cards.append(card)
        Segmented(card.body, [(view, self.t("pkg_view_" + view)) for view in VIEWS], self.package_view,
                  self.fonts["small_bold"], self.scale, self.animator, command=self.switch_package_view).pack(
            anchor="w", padx=px(12), pady=(px(12), 0))
        note = tk.Label(card.body, text=self.t("pkg_about_" + self.package_view), font=self.fonts["small"],
                        fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        note.pack(fill="x", padx=px(12), pady=(px(10), px(12)))
        self.wrap(note, px(62))
        {"missing": self.build_components, "updates": self.build_updates, "windows": self.build_offers}[
            self.package_view](card)

    def switch_package_view(self, view):
        if view != self.package_view:
            self.package_view = view
            self.message = None
            self.show_page("packages", animate=False)

    def reload_packages(self):
        """The header's link and F5: the view shown is read again."""
        if self.busy:
            return
        {"missing": lambda: self.load_components(force=True), "updates": self.load_updates,
         "windows": self.load_offers}[self.package_view]()

    def show_package_view(self, view):
        """Builds the page again after a background read, if that view is the one on the screen."""
        self.update_nav_counts()
        if self.page == "packages" and self.package_view == view:
            self.show_page("packages", animate=False, keep_scroll=True)

    def package_note(self, card, text, color="muted", font="body"):
        label = tk.Label(card.body, text=text, font=self.fonts[font], fg=C[color], bg=card.fill, anchor="w",
                         justify="left")
        label.pack(fill="x", padx=self.px(12), pady=(0, self.px(12)))
        self.wrap(label, self.px(62))
        return label

    def package_start(self, card, key, command):
        """The button that goes online: nothing is asked before it is pressed."""
        GradientButton(card.body, self.t(key), command, self.fonts["button"], self.scale, self.animator,
                       pad=(18, 8)).pack(anchor="w", padx=self.px(12), pady=(0, self.px(14)))

    def package_all_clear(self, title, text):
        px = self.px
        card = Card(self.list_frame, self.scale, border=mix(C["ok"], C["surface"], 0.5), radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(10)))
        head = tk.Frame(card.body, bg=card.fill)
        head.pack(fill="x", padx=px(12), pady=(px(10), 0))
        tk.Label(head, text=self.ICONS["check"], font=self.fonts["icon"], fg=C["ok"], bg=card.fill).pack(side="left")
        tk.Label(head, text=title, font=self.fonts["h2"], fg=C["text"], bg=card.fill).pack(side="left", padx=(px(10), 0))
        label = tk.Label(card.body, text=text, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w",
                         justify="left")
        label.pack(fill="x", padx=(px(40), px(12)), pady=(px(2), px(12)))
        self.wrap(label, px(90))
        self.page_cards.append(card)

    # --- Missing components ---

    def component_folders(self):
        """Folders the user added to the search: games and programs that are only unpacked."""
        folders = self.settings.get("component_folders")
        return [folder for folder in folders if isinstance(folder, str)] if isinstance(folders, list) else []

    def add_component_folder(self):
        if self.components_loading:
            return
        folder = filedialog.askdirectory(parent=self.root, title=self.t("comp_add_folder"), mustexist=True)
        if not folder:
            return
        folder = os.path.normpath(folder)
        if components.too_broad(folder):
            self.notify(self.t("comp_folder_broad"), C["warn"], self.ICONS["warning"])
            return
        folders = self.component_folders()
        if os.path.normcase(folder) not in map(os.path.normcase, folders):
            self.settings["component_folders"] = folders + [folder]
            self.save_settings()
        self.load_components(force=True)

    def load_components(self, force=False):
        if self.components_loading or self.found_components is not None and not force:
            return
        self.components_loading = True
        self.found_components = None
        folders = self.component_folders()

        def report(done, total):
            self.post(lambda: self.paint_component_progress(done, total))

        def done(result):
            self.components_loading = False
            if isinstance(result, Exception):
                self.found_components = {"missing": [], "installed": [], "programs": 0, "files": 0, "error": True}
                self.show_errors([str(result)])
            else:
                self.found_components = result
            self.show_package_view("missing")

        self.run_job(lambda: components.scan(report, where=components.places(extra=folders)), done)

    def paint_component_progress(self, done, total):
        if self.component_status and self.page == "packages" and self.package_view == "missing":
            label, bar = self.component_status
            try:
                label.configure(text=self.t("comp_scanning", done=done, n=total))
                bar.set(done / max(total, 1), animate=False)
            except tk.TclError:
                pass

    def build_components(self, card):
        px = self.px
        found = self.found_components
        if found is None:
            label = self.package_note(card, self.t("comp_scanning", done=0, n="…"))
            bar = ProgressBar(card.body, self.scale, self.animator)
            bar.pack(fill="x", padx=px(12), pady=(0, px(14)))
            self.component_status = (label, bar)
            self.load_components()
            return
        if found.get("error"):  # an unread PC is not a healthy one
            self.package_note(card, self.t("comp_error"), "warn")
            return
        self.package_note(card, self.t("comp_count", files=found["files"], n=found["programs"]), font="small")
        missing = found["missing"]
        if not missing:
            self.package_all_clear(self.t("comp_clear_title"), self.t("comp_clear_text"))
        else:
            self.section_head(self.ICONS["warning"], f"{self.t('comp_sec_missing')}  ·  {len(missing)}")
            for component in missing:
                self.build_component_card(component)
            installable = [component for component in missing if component.winget]
            if len(installable) > 1:
                button = GradientButton(self.list_frame, self.t("comp_install_all", n=len(installable)),
                                        lambda: self.confirm_components(installable), self.fonts["button"], self.scale,
                                        self.animator, pad=(18, 8))
                button.pack(anchor="e", pady=(px(2), px(6)))
                self.action_buttons.append((button, False))
        if found["installed"]:
            self.section_head(self.ICONS["check"], f"{self.t('comp_sec_installed')}  ·  {len(found['installed'])}")
            self.build_installed_components(found["installed"])

    def users_text(self, users):
        """"A, B, C and 4 more" of the programs that need something."""
        names = sorted(users, key=str.lower)
        text = ", ".join(names[:NAMED])
        return self.t("comp_more", names=text, n=len(names) - NAMED) if len(names) > NAMED else text

    def build_component_card(self, component):
        px = self.px
        card = Card(self.list_frame, self.scale)
        card.pack(fill="x", pady=(0, px(10)))
        card.set_accent(C["warn"])
        body = card.body
        body.columnconfigure(1, weight=1)
        badge = Card(body, self.scale, fill=mix(C["warn"], card.fill, 0.2), border=mix(C["warn"], card.fill, 0.45),
                     radius=12, pad=3)
        badge.grid(row=0, column=0, rowspan=2, sticky="nw", padx=px(12), pady=(px(10), 0))
        tk.Label(badge.body, text=self.ICONS["packages"], font=self.fonts["icon"], fg=C["warn"], bg=badge.fill).pack(
            padx=px(7), pady=px(5))
        title = tk.Label(body, text=component.name, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w",
                         justify="left")
        title.grid(row=0, column=1, sticky="ew", pady=(px(9), 0))
        line = tk.Label(body, text=self.t("comp_needed", names=self.users_text(component.users)),
                        font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w", justify="left")
        line.grid(row=1, column=1, sticky="ew", pady=(px(1), 0))
        self.wrap(title, px(290))
        self.wrap(line, px(290))
        key = "comp_install" if component.winget else "comp_page" if component.page else "comp_enable"
        button = GradientButton(body, self.t(key), lambda: self.get_component(component), self.fonts["button"],
                                self.scale, self.animator, pad=(16, 7))
        button.grid(row=0, column=2, rowspan=2, padx=px(12), pady=(px(10), 0))
        self.action_buttons.append((button, False))
        self.details_toggle(body, {"card": card}, ("c", component.key),
                            lambda holder: self.build_component_details(holder, component), column=1, indent=0)
        self.hover_border(card)
        self.page_cards.append(card)

    def build_component_details(self, holder, component):
        px = self.px
        inner = tk.Frame(holder, bg=holder.cget("bg"))
        bg = inner.cget("bg")
        indent = (px(66), px(16))
        tk.Frame(inner, bg=C["border"], height=1).pack(fill="x", padx=(indent[0], px(12)), pady=(0, px(10)))
        texts = [self.t("comp_details")]
        if component.ended and component.ended < datetime.date.today():
            texts.append(self.t("comp_ended", date=self.format_day(component.ended)))
        for text in texts:
            label = tk.Label(inner, text=text, font=self.fonts["body"], fg=C["text"], bg=bg, anchor="w", justify="left")
            label.pack(fill="x", padx=indent, pady=(0, px(8)))
            self.wrap(label, px(102))
        for title in sorted(component.users, key=str.lower):
            exes = component.users[title]
            shown = list(exes.items())[:4]
            lines = [f"{exe}: {', '.join(what)}" for exe, what in shown]
            if len(exes) > len(shown):
                lines.append(self.t("comp_more_files", n=len(exes) - len(shown)))
            head = tk.Label(inner, text=title, font=self.fonts["small_bold"], fg=C["text"], bg=bg, anchor="w")
            head.pack(fill="x", padx=indent)
            label = tk.Label(inner, text="\n".join(lines), font=self.fonts["small"], fg=C["muted"], bg=bg, anchor="w",
                             justify="left")
            label.pack(fill="x", padx=indent, pady=(0, px(8)))
            self.wrap(label, px(102))
        tk.Frame(inner, bg=bg, height=px(6)).pack()
        return inner

    def build_installed_components(self, installed):
        """One card with a line per package: its version, who uses it, and whether it still gets fixes."""
        px = self.px
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(10)))
        body = card.body
        body.columnconfigure(1, weight=1)
        today = datetime.date.today()
        for index, component in enumerate(installed):
            ended = component.ended and component.ended < today
            if index:
                tk.Frame(body, bg=C["border"], height=1).grid(row=2 * index, column=0, columnspan=3, sticky="ew",
                                                              padx=px(12))
            tk.Label(body, text=self.ICONS["info" if ended else "check"], font=self.fonts["icon_small"],
                     fg=C["warn" if ended else "ok"], bg=card.fill).grid(row=2 * index + 1, column=0, sticky="n",
                                                                         padx=(px(14), px(10)), pady=px(9))
            texts = tk.Frame(body, bg=card.fill)
            texts.grid(row=2 * index + 1, column=1, sticky="ew", pady=px(7))
            tk.Label(texts, text=component.name, font=self.fonts["small_bold"], fg=C["text"], bg=card.fill,
                     anchor="w").pack(fill="x")
            parts = [self.t("comp_used", names=self.users_text(component.users)) if component.users
                     else self.t("comp_unused")]
            if ended:
                parts.insert(0, self.t("comp_ended_short", date=self.format_day(component.ended)))
            info = tk.Label(texts, text="  ·  ".join(parts), font=self.fonts["small"], fg=C["muted"], bg=card.fill,
                            anchor="w", justify="left")
            info.pack(fill="x")
            self.wrap(info, px(200))
            tk.Label(body, text=component.version, font=self.fonts["small"], fg=C["dim"], bg=card.fill).grid(
                row=2 * index + 1, column=2, sticky="e", padx=px(14))
        self.page_cards.append(card)

    def get_component(self, component):
        if component.winget:
            self.confirm_components([component])
        elif component.page:
            self.open_url(component.page)
        elif not self.shell_open(*components.NETFX35):  # Windows' own window that turns the feature on
            self.notify(self.t("diag_open_failed"), C["warn"], self.ICONS["warning"])

    def confirm_components(self, chosen):
        jobs = [(component.key, uninstaller.Program(component.key, component.name), None,
                 lambda c=component: winget.install(c.winget, c.arch if c.package.startswith("dotnet-") else ""), "")
                for component in chosen]
        self.confirm_packages("comp", jobs, lambda done: self.reload_components())

    def reload_components(self):
        self.load_components(force=True)
        self.show_package_view("missing")

    # --- Program updates ---

    def hidden_updates(self):
        """{id: version} of the updates the user does not want offered."""
        hidden = self.settings.get("updates_hidden")
        return hidden if isinstance(hidden, dict) else {}

    def visible_updates(self):
        hidden = self.hidden_updates()
        return [item for item in self.updates or [] if hidden.get(item.id) != item.available]

    def load_updates(self):
        if self.updates_loading or self.busy:
            return
        self.updates_loading, self.updates_error = True, None
        size = self.px(ICON)

        def work():
            found = winget.updates()
            installed = {program.key.lower(): program for program in uninstaller.installed_programs()}
            known, icons = {}, {}
            for item in found:
                program = installed.get((item.key or "").lower())
                if program:
                    known[item.id] = program
                    if program.icon:
                        try:
                            data = uninstaller.icon_png(program.icon[0], program.icon[1], size)
                        except OSError:
                            data = None
                        if data:
                            icons[item.id] = data
            return found, known, icons

        def done(result):
            self.updates_loading = False
            if isinstance(result, Exception):
                self.updates_error = (getattr(result, "kind", "failed"), str(result))
            else:
                self.updates, self.update_programs, icons = result
                self.updates_time = datetime.datetime.now()
                self.updates_selected &= {item.id for item in self.updates}
                self.update_icons = {}
                for id, data in icons.items():
                    try:
                        self.update_icons[id] = tk.PhotoImage(data=data)
                    except tk.TclError:
                        pass  # an icon Tk cannot read gets the generic one
            self.show_package_view("updates")

        self.run_job(work, done)
        self.show_package_view("updates")

    def installed_version(self, item):
        """The version as the program itself tells it; winget knows some only as older than the newest."""
        program = self.update_programs.get(item.id)
        return program.version if program and program.version else item.version.lstrip("< ")

    def urgency(self, item):
        """Sorts the holes used in attacks first, then the other known ones, then by name."""
        hole = self.danger(item)
        return 0 if hole and hole[2] else 1 if hole else 2, item.name.lower()

    def danger(self, item):
        """The known hole of the installed version, or None."""
        program = self.update_programs.get(item.id)
        return advisories.vulnerable(program.name, program.version) if program else None

    def build_updates(self, card):
        px = self.px
        if self.updates_loading:
            self.package_note(card, self.t("upd_loading"))
            return
        if self.updates_error:
            kind, text = self.updates_error
            self.package_note(card, self.t("upd_error_" + kind) + (f"\n{text}" if text and kind == "failed" else ""),
                              "warn")
            if kind == "missing":
                self.package_start(card, "upd_get_winget", lambda: self.shell_open(APP_INSTALLER))
            else:
                self.package_start(card, "upd_again", self.load_updates)
            return
        if self.updates is None:
            self.package_start(card, "upd_check", self.load_updates)
            return
        visible = self.visible_updates()
        items = self.updates if self.updates_shown_hidden else visible
        hidden = len(self.updates) - len(visible)
        row = tk.Frame(card.body, bg=card.fill)
        row.pack(fill="x", padx=px(12), pady=(0, px(12)))
        tk.Label(row, text=self.t("upd_count", n=len(items), time=f"{self.updates_time:%H:%M}"),
                 font=self.fonts["small_bold"], fg=C["text"], bg=card.fill).pack(side="left")
        if hidden:
            self.link(row, self.t("upd_hide_hidden" if self.updates_shown_hidden else "upd_show_hidden", n=hidden),
                      self.toggle_hidden_updates, font="small", color=C["dim"]).pack(side="left", padx=(px(14), 0))
        if items:
            self.link(row, self.t("upd_tick"), self.tick_updates, font="small").pack(side="right")
        if self.other_account:
            self.package_note(card, self.t("upd_other_account", account=self.other_account[0]), "warn", "small")
        if not items:
            self.package_all_clear(self.t("upd_clear_title"), self.t("upd_clear_text"))
        for item in sorted(items, key=self.urgency):
            self.build_update_card(item)

    def build_update_card(self, item):
        px = self.px
        card = Card(self.list_frame, self.scale, radius=12, pad=4)
        card.pack(fill="x", pady=(0, px(8)))
        body = card.body
        body.columnconfigure(2, weight=1)
        hidden = self.hidden_updates().get(item.id) == item.available
        box = CheckBox(body, px(20), self.animator)
        box.set(item.id in self.updates_selected, True, animate=False)
        box.grid(row=0, column=0, rowspan=3, padx=(px(12), 0))
        self.update_boxes[item.id] = box
        program = self.update_programs.get(item.id) or uninstaller.Program(item.id, item.name)
        icon = self.program_icon(body, card.fill, program, self.update_icons.get(item.id))
        icon.grid(row=0, column=1, rowspan=3, padx=px(12), pady=px(10))
        name = tk.Label(body, text=program.name, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w",
                        justify="left")
        name.grid(row=0, column=2, sticky="ew", pady=(px(10), 0))
        self.wrap(name, px(330))
        line = "  ·  ".join(part for part in (f"{self.installed_version(item)}  →  {item.available}", program.publisher)
                            if part)
        info = tk.Label(body, text=line, font=self.fonts["small"], fg=C["muted"], bg=card.fill, anchor="w",
                        justify="left")
        info.grid(row=1, column=2, sticky="ew", pady=(px(2), 0))
        self.wrap(info, px(330))
        marks = tk.Frame(body, bg=card.fill)
        marks.grid(row=2, column=2, sticky="w", pady=(px(4), px(8)))
        hole = self.danger(item)
        if hole:
            fixed, cve, attacked = hole
            card.set_accent(C["bad" if attacked else "warn"])
            self.mark(marks, self.t("upd_attacked" if attacked else "upd_hole", cve=cve), "bad" if attacked else "warn")
        if item.early:
            self.mark(marks, self.t("upd_early"), "warn")
        elif item.major:
            self.mark(marks, self.t("upd_major"), "accent")
        for widget in (box, icon, name, info):
            widget.configure(cursor="hand2")
            widget.bind("<Button-1>", lambda e: self.toggle_update(item))
        actions = tk.Frame(body, bg=card.fill)
        actions.grid(row=0, column=3, rowspan=3, sticky="e", padx=px(12))
        self.link(actions, self.t("upd_unhide" if hidden else "upd_hide"), lambda: self.hide_update(item, not hidden),
                  font="small", color=C["dim"]).pack(side="left", padx=(0, px(14)))
        button = GradientButton(actions, self.t("upd_update"), lambda: self.confirm_updates([item]), self.fonts["button"],
                                self.scale, self.animator, primary=False, pad=(14, 6))
        button.pack(side="left")
        self.action_buttons.append((button, False))
        self.hover_border(card)
        self.page_cards.append(card)

    def mark(self, parent, text, color):
        pill = Pill(parent, self.fonts["pill"], self.scale, self.animator)
        pill.set(text, C[color], animate=False)
        pill.pack(side="left", padx=(0, self.px(6)))

    def toggle_hidden_updates(self):
        self.updates_shown_hidden = not self.updates_shown_hidden
        self.show_page("packages", animate=False)

    def hide_update(self, item, hide):
        """This version is not offered any more; the next one is."""
        hidden = dict(self.hidden_updates())
        if hide:
            hidden[item.id] = item.available
            self.updates_selected.discard(item.id)
        else:
            hidden.pop(item.id, None)
        self.settings["updates_hidden"] = hidden
        self.save_settings()
        self.show_package_view("updates")

    def toggle_update(self, item):
        if self.busy:
            return
        self.updates_selected ^= {item.id}
        box = self.update_boxes.get(item.id)
        if box:
            box.set(item.id in self.updates_selected, True)
        self.message = None
        self.update_footer()

    def tick_updates(self):
        """Every update that stays within the program's main version; test versions and new main ones are left to the
        user."""
        if self.busy:
            return
        self.updates_selected = {item.id for item in self.visible_updates() if not item.early and not item.major}
        self.paint_update_boxes()

    def clear_updates(self):
        if not self.busy:
            self.updates_selected.clear()
            self.paint_update_boxes()

    def paint_update_boxes(self):
        for id, box in self.update_boxes.items():
            box.set(id in self.updates_selected, True)
        self.message = None
        self.update_footer()

    def chosen_updates(self):
        return [item for item in self.updates or [] if item.id in self.updates_selected]

    def confirm_updates(self, chosen=None):
        chosen = chosen or self.chosen_updates()
        if not chosen:
            return
        jobs = [(item.id, self.update_programs.get(item.id) or uninstaller.Program(item.id, item.name),
                 self.update_icons.get(item.id), lambda i=item: winget.update(i), item.available) for item in chosen]

        def finished(done):
            self.updates_selected -= done
            self.programs = None  # their versions have changed: the Programs page reads them again
            self.load_updates()

        self.confirm_packages("upd", jobs, finished)

    # --- Installing: one window for components and updates ---

    def confirm_packages(self, kind, jobs, finished):
        """jobs: [(id, program, image, work, note)]; work() returns (outcome, detail). kind: "comp" or "upd"."""
        if self.busy:
            return
        px = self.px
        win, content = self.dialog(self.t(kind + "_batch_title"), self.ICONS["packages"], CATEGORY_COLORS["packages"],
                                   self.t(kind + "_batch_heading", n=len(jobs)), self.t(kind + "_batch_text"))
        rows = self.scroll_area(win, content, min(px(300), px(46) * len(jobs) + px(12)), len(jobs) > 6)
        for id, program, image, work, note in jobs:
            self.program_row(rows, program, note, image)
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def go():
            win.destroy()
            self.ensure_restore_point(lambda: self.start_packages(kind, jobs, finished), kind="_packages")

        GradientButton(buttons, self.t(kind + "_batch_go", n=len(jobs)), go, self.fonts["button"], self.scale,
                       self.animator, pad=(18, 8)).pack(side="right")
        GradientButton(buttons, self.t("cancel"), win.destroy, self.fonts["button"], self.scale, self.animator,
                       primary=False, pad=(18, 8)).pack(side="right", padx=(0, px(10)))
        self.present(win)

    def start_packages(self, kind, jobs, finished):
        """Runs the installers one after another in a window that shows how far it got."""
        if self.busy:
            return
        px = self.px
        total, stop = len(jobs), threading.Event()
        win, content = self.dialog(self.t(kind + "_batch_title"), self.ICONS["packages"], CATEGORY_COLORS["packages"],
                                   self.t("pkg_running", done=0, n=total), self.t("pkg_running_text"))
        win.protocol("WM_DELETE_WINDOW", lambda: None)  # the installers are running
        bar = ProgressBar(content, self.scale, self.animator)
        bar.pack(fill="x", pady=(0, px(12)))
        rows = self.scroll_area(win, content, min(px(320), px(46) * total + px(12)), total > 6)
        states = [self.program_row(rows, program, self.t("prog_state_waiting"), image)
                  for id, program, image, work, note in jobs]
        buttons = tk.Frame(content, bg=C["surface"])
        buttons.pack(fill="x", pady=(px(16), 0))

        def stop_after():
            stop.set()
            stop_button.set_enabled(False)

        stop_button = GradientButton(buttons, self.t("prog_batch_stop"), stop_after, self.fonts["button"], self.scale,
                                     self.animator, primary=False, pad=(18, 8))
        stop_button.pack(side="right")
        self.present(win)
        win.unbind("<Escape>")
        finished_count = [0]

        def mark(index, state):  # on the window thread
            texts = {"running": ("pkg_state_running", "accent"), "skipped": ("prog_state_skipped", "dim"),
                     "done": ("pkg_state_done", "ok"), "restart": ("pkg_state_restart", "ok"),
                     "current": ("pkg_state_current", "ok")}
            key, color = texts.get(state, ("prog_state_failed", "bad"))
            try:
                states[index].configure(text=self.t(key), fg=C[color])
                if state != "running":
                    finished_count[0] += 1
                    bar.set(finished_count[0] / total)
                    win.heading.configure(text=self.t("pkg_running", done=finished_count[0], n=total))
            except tk.TclError:
                pass

        def run():
            results = []
            for index, (id, program, image, work, note) in enumerate(jobs):
                if stop.is_set():
                    outcome, detail = "skipped", ""
                else:
                    self.post(lambda i=index: mark(i, "running"))
                    try:
                        outcome, detail = work()
                    except winget.WingetError as exc:
                        outcome, detail = "failed", self.t("upd_error_" + exc.kind)
                    except Exception as exc:  # one failed installer must not stop the others
                        self.log_error(traceback.format_exc())
                        outcome, detail = "failed", str(exc)
                self.post(lambda i=index, s=outcome: mark(i, s))
                results.append((id, program, outcome, detail))
            return results

        def done(result):
            self.message = None
            self.update_footer()
            if isinstance(result, Exception):
                win.destroy()
                self.show_errors([str(result)])
                return
            good = {id for id, program, outcome, detail in result if outcome in winget.SUCCESS}
            restart = any(outcome == "restart" for id, program, outcome, detail in result)
            bar.set(1.0)
            win.heading.configure(text=self.t("pkg_finished", done=len(good), n=total) +
                                  (" " + self.t("pkg_restart") if restart else ""))
            stop_button.destroy()

            def close():
                win.destroy()
                finished(good)

            GradientButton(buttons, self.t("prog_batch_close"), close, self.fonts["button"], self.scale, self.animator,
                           pad=(18, 8)).pack(side="right")
            win.protocol("WM_DELETE_WINDOW", close)
            errors = [f"{program.name}: {self.outcome_text(outcome, detail)}" for id, program, outcome, detail in result
                      if outcome not in tuple(winget.SUCCESS) + ("skipped",)]
            if errors:
                self.show_errors(errors, "pkg_errors_title", "pkg_errors_intro")

        self.run_action("pkg_working", run, done)

    def outcome_text(self, outcome, detail):
        if outcome == "failed":
            return detail or self.t("prog_state_failed")
        return self.t("pkg_out_" + outcome)

    # --- Windows Update ---

    def load_offers(self):
        if self.offers_loading or self.busy:
            return
        self.offers_loading, self.offers_error = True, None

        def done(result):
            self.offers_loading = False
            if isinstance(result, Exception):
                self.offers_error = str(result)
            else:
                self.offers = result
            self.show_package_view("windows")

        self.run_job(winupdate.search, done)
        self.show_package_view("windows")

    def build_offers(self, card):
        px = self.px
        if self.offers_loading:
            self.package_note(card, self.t("win_loading"))
            return
        if self.offers_error is not None:
            self.package_note(card, self.t("win_error") + (f"\n{self.offers_error}" if self.offers_error else ""), "warn")
            self.package_start(card, "upd_again", self.load_offers)
            return
        if self.offers is None:
            self.package_start(card, "win_check", self.load_offers)
            return
        if not self.offers:
            self.package_all_clear(self.t("win_clear_title"), self.t("win_clear_text"))
            return
        for driver, key, icon, page in ((False, "win_sec_updates", "refresh", "ms-settings:windowsupdate"),
                                        (True, "win_sec_drivers", "drive", "ms-settings:windowsupdate-optionalupdates")):
            group = [offer for offer in self.offers if offer.driver == driver]
            if not group:
                continue
            self.section_head(self.ICONS[icon], f"{self.t(key)}  ·  {len(group)}")
            block = Card(self.list_frame, self.scale, radius=14, pad=6)
            block.pack(fill="x", pady=(0, px(10)))
            for index, offer in enumerate(group):
                if index:
                    tk.Frame(block.body, bg=C["border"], height=1).pack(fill="x", padx=px(12))
                name = tk.Label(block.body, text=offer.title, font=self.fonts["small_bold"], fg=C["text"], bg=block.fill,
                                anchor="w", justify="left")
                name.pack(fill="x", padx=px(14), pady=(px(8), 0))
                self.wrap(name, px(60))
                parts = [offer.device, offer.maker, self.format_day(offer.date) if offer.date else "",
                         self.size_text(offer.size) if offer.size else ""]
                info = tk.Label(block.body, text="  ·  ".join(part for part in parts if part), font=self.fonts["small"],
                                fg=C["muted"], bg=block.fill, anchor="w", justify="left")
                info.pack(fill="x", padx=px(14), pady=(0, px(8)))
                self.wrap(info, px(60))
            GradientButton(block.body, self.t("win_open_drivers" if driver else "win_open_updates"),
                           lambda target=page: self.shell_open(target), self.fonts["button"], self.scale, self.animator,
                           primary=False, pad=(14, 6)).pack(anchor="w", padx=px(12), pady=(px(4), px(12)))
            self.page_cards.append(block)
