"""The Disk space page: what takes the space on each drive, and how to free it. A part of main.App (a mixin)."""
import os
import threading
import tkinter as tk
import tkinter.font as tkfont

import space
from theme import C, mix
from widgets import Card, GradientButton, ProgressBar, descendants

LOW = 0.1  # a drive with less than this share free is shown in the warning color
TOOLS = {"cleanmgr.exe": "cleanup", "ms-settings:storagesense": "storage", "shell:RecycleBinFolder": "bin",
         "SystemPropertiesPerformance.exe": "memory", "SystemPropertiesProtection.exe": "protection"}


class SpacePage:
    def init_space(self):
        self.space_drives = None    # [(drive, total, free)]
        self.space_drive = os.environ.get("SystemDrive", "C:").upper()
        self.space_reports = {}     # drive -> space.Report
        self.space_running = None   # the drive being read
        self.space_stop = threading.Event()
        self.space_status = None    # (label, bar) of the page while a drive is read

    def build_space_page(self):
        px = self.px
        self.space_status = None
        self.space_drives = space.drives()
        if self.space_drives and self.space_drive not in [drive for drive, total, free in self.space_drives]:
            self.space_drive = self.space_drives[0][0]
        self.build_drive_tiles()
        report = self.space_reports.get(self.space_drive)
        if self.space_running or report is None:
            card = Card(self.list_frame, self.scale, radius=14, pad=6)
            card.pack(fill="x", pady=(px(10), 0))
            self.page_cards.append(card)
            text = self.t("space_reading", drive=self.space_running, files=0, size=self.size_text(0)) \
                if self.space_running else self.t("space_intro", drive=self.space_drive)
            label = tk.Label(card.body, text=text, font=self.fonts["body"], fg=C["muted"], bg=card.fill, anchor="w",
                             justify="left")
            label.pack(fill="x", padx=px(12), pady=px(12))
            self.wrap(label, px(62))
            if self.space_running:
                bar = ProgressBar(card.body, self.scale, self.animator)
                bar.pack(fill="x", padx=px(12), pady=(0, px(12)))
                self.space_status = (label, bar)
            GradientButton(card.body, self.t("space_stop") if self.space_running else
                           self.t("space_start", drive=self.space_drive),
                           self.space_stop.set if self.space_running else self.start_space, self.fonts["button"],
                           self.scale, self.animator, primary=not self.space_running, pad=(18, 8)).pack(
                anchor="w", padx=px(12), pady=(0, px(14)))
        if report is not None and self.space_running != self.space_drive:
            self.build_space_report(report)

    def build_drive_tiles(self):
        px = self.px
        row = tk.Frame(self.list_frame, bg=C["bg"])
        row.pack(fill="x")
        columns = 4
        for index, (drive, total, free) in enumerate(self.space_drives or []):
            chosen = drive == self.space_drive
            line, column = divmod(index, columns)
            row.columnconfigure(column, weight=1, uniform="drive")
            low = free < total * LOW
            color = C["warn"] if low else C["accent"]
            card = Card(row, self.scale, radius=14, pad=6, fill=mix(color, C["surface"], 0.12) if chosen else None,
                        border=mix(color, C["surface"], 0.6) if chosen else None)
            card.grid(row=line, column=column, sticky="nsew", padx=(0 if column == 0 else px(8), 0),
                      pady=(px(8) if line else 0, 0))
            tk.Label(card.body, text=drive, font=self.fonts["h2"], fg=C["text"], bg=card.fill, anchor="w").pack(
                fill="x", padx=px(12), pady=(px(8), px(4)))
            bar = ProgressBar(card.body, self.scale, self.animator)
            bar.pack(fill="x", padx=px(12))
            bar.set((total - free) / total)
            text = tk.Label(card.body, text=self.t("space_free", free=self.size_text(free), total=self.size_text(total)),
                            font=self.fonts["small"], fg=C["warn"] if low else C["muted"], bg=card.fill, anchor="w",
                            justify="left", wraplength=px(150))
            text.pack(fill="x", padx=px(12), pady=(px(6), px(10)))
            text.bind("<Configure>", lambda e, label=text: label.configure(wraplength=max(px(80), e.width - px(4))))
            for widget in [card] + list(descendants(card)):
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", lambda e, d=drive: self.choose_drive(d))
            self.hover_border(card)
            self.page_cards.append(card)

    def choose_drive(self, drive):
        if drive != self.space_drive:
            self.space_drive = drive
            self.show_page("space", animate=False)

    def start_space(self):
        """Reads the chosen drive in the background; the window stays usable and the reading can be stopped."""
        if self.space_running:
            return
        drive = self.space_running = self.space_drive
        self.space_stop.clear()
        used = next((total - free for name, total, free in self.space_drives or [] if name == drive), 0)

        def paint(files, taken):
            if self.space_status:
                label, bar = self.space_status
                try:
                    label.configure(text=self.t("space_reading", drive=drive, files=files, size=self.size_text(taken)))
                    bar.set(taken / used if used else 0, animate=False)
                except tk.TclError:
                    pass

        def done(result):
            self.space_running = None
            if isinstance(result, Exception):
                self.show_errors([str(result)])
            elif not result.stopped:  # half a drive would name the wrong folders
                self.space_reports[drive] = result
            if self.page == "space":
                self.show_page("space", animate=False)

        self.run_job(lambda: space.scan(drive, lambda files, taken: self.post(lambda: paint(files, taken)),
                                        self.space_stop.is_set), done)
        self.show_page("space", animate=False)

    def build_space_report(self, report):
        for kind in space.KINDS:
            rows = [(self.text("space", place.key)[0], place.size, place) for place in report.places if place.kind == kind]
            if kind == "yours":  # spread over the folders of many projects
                rows += [(self.text("space", name)[0], size, name)
                         for name, (size, count) in report.projects.items() if size >= space.PLACE_MIN]
                rows.sort(key=lambda row: -row[1])
            if rows:
                total = self.size_text(sum(size for name, size, place in rows))
                icon = {"cache": "refresh", "yours": "folder", "windows": "shield"}[kind]
                self.section_head(self.ICONS[icon], f"{self.t('space_sec_' + kind)}  ·  {total}")
                self.build_space_card(rows, report, kind)
        for key, icon, items in (("folders", "folder", report.folders), ("files", "drive", report.large)):
            if items:
                self.section_head(self.ICONS[icon], self.t("space_sec_" + key))
                self.build_path_card(items)
        if report.unread:
            note = tk.Label(self.list_frame, text=self.t("space_unread", n=report.unread), font=self.fonts["small"],
                            fg=C["dim"], bg=C["bg"], anchor="w", justify="left")
            note.pack(fill="x", padx=self.px(18), pady=(self.px(6), 0))
            self.wrap(note, self.px(36))

    def build_space_card(self, rows, report, kind):
        """One card with a line per known place: its name, a bar against the largest one, its size and Details."""
        px = self.px
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(6)))
        body = card.body
        body.columnconfigure(0, weight=1)
        # Room for the longer "Hide details": the other columns do not move when a line is opened
        body.columnconfigure(3, minsize=tkfont.Font(font=self.fonts["small_bold"]).measure(self.t("details_hide")) + px(48))
        largest = max(size for name, size, place in rows)
        color = {"cache": C["ok"], "yours": C["accent"], "windows": C["muted"]}[kind]
        for index, (name, size, place) in enumerate(rows):
            top = 3 * index
            if index:
                tk.Frame(body, bg=C["border"], height=1).grid(row=top, column=0, columnspan=4, sticky="ew", padx=px(12))
            tk.Label(body, text=name, font=self.fonts["small_bold"], fg=C["text"], bg=card.fill, anchor="w").grid(
                row=top + 1, column=0, sticky="ew", padx=(px(14), px(10)), pady=px(8))
            bar = tk.Canvas(body, width=px(110), height=px(6), bg=mix(C["raised"], card.fill, 0.9), highlightthickness=0)
            bar.create_rectangle(0, 0, max(px(3), round(px(110) * size / largest)), px(6), fill=color, width=0)
            bar.grid(row=top + 1, column=1, padx=(0, px(12)))
            tk.Label(body, text=self.size_text(size), font=self.fonts["small_bold"], fg=C["text"], bg=card.fill, width=9,
                     anchor="e").grid(row=top + 1, column=2, sticky="e")
            key = place if isinstance(place, str) else place.key
            widgets = {"card": card}
            self.details_toggle(body, widgets, ("s", report.drive, key),
                                lambda holder, p=place: self.build_place_details(holder, p, report), column=3, indent=14,
                                row=top + 1, span=4, sticky="e", pady=(6, 6))
            widgets["toggle"].master.grid_configure(padx=px(14))
        self.page_cards.append(card)

    def build_place_details(self, holder, place, report):
        px = self.px
        bg = holder.cget("bg")
        inner = tk.Frame(holder, bg=bg)
        indent = (px(14), px(16))
        spread = isinstance(place, str)
        about = self.text("space", place if spread else place.key)[1]
        if spread:
            about = about.format(n=report.projects[place][1])
        text = tk.Label(inner, text=about, font=self.fonts["body"], fg=C["text"], bg=bg, anchor="w", justify="left")
        text.pack(fill="x", padx=indent)
        self.wrap(text, px(56))
        if not spread:
            paths = tk.Label(inner, text="\n".join(place.paths[:6]) + ("\n…" if len(place.paths) > 6 else ""),
                             font=self.fonts["small"], fg=C["muted"], bg=bg, anchor="w", justify="left")
            paths.pack(fill="x", padx=indent, pady=(px(8), 0))
            self.wrap(paths, px(56))
            buttons = tk.Frame(inner, bg=bg)
            buttons.pack(fill="x", padx=indent, pady=(px(12), 0))
            for label, action in self.place_actions(place):
                GradientButton(buttons, label, action, self.fonts["button"], self.scale, self.animator, primary=False,
                               pad=(14, 6)).pack(side="left", padx=(0, px(8)))
        tk.Frame(inner, bg=bg, height=px(12)).pack()
        return inner

    def place_actions(self, place):
        """[(text, action)] of a known place. Nothing is deleted by SimpleTool: the tools and commands do that."""
        actions = []
        if place.how and place.how[0] == "open":
            actions.append((self.t("space_tool_" + TOOLS[place.how[1]]), lambda: self.open_space_tool(place.how[1:])))
        elif place.how:
            command = place.how[1]
            actions.append((self.t("space_copy", command=command),
                            lambda: self.copy_text(command, self.t("space_copied"))))
        if place.key not in ("recycle_bin", "restore_points"):  # Windows lets nobody look into these two
            actions.append((self.t("space_open"), lambda: self.reveal_path(place.paths[0])))
        return actions

    def open_space_tool(self, how):
        if not self.shell_open(*how):
            self.notify(self.t("diag_open_failed"), C["warn"], self.ICONS["warning"])

    def reveal_path(self, path):
        """A folder opened, or a file selected, in File Explorer."""
        if os.path.isdir(path):
            opened = self.shell_open(path)
        else:
            explorer = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "explorer.exe")
            opened = os.path.lexists(path) and self.shell_open(explorer, f'/select,"{path}"')
        if not opened:
            self.notify(self.t("prog_location_missing"), C["warn"], self.ICONS["warning"])

    def build_path_card(self, items):
        px = self.px
        card = Card(self.list_frame, self.scale, radius=14, pad=6)
        card.pack(fill="x", pady=(0, px(6)))
        body = card.body
        body.columnconfigure(0, weight=1)
        for index, (path, size) in enumerate(items):
            if index:
                tk.Frame(body, bg=C["border"], height=1).grid(row=2 * index, column=0, columnspan=3, sticky="ew",
                                                              padx=px(12))
            label = tk.Label(body, text=path, font=self.fonts["small"], fg=C["text"], bg=card.fill, anchor="w",
                             justify="left")
            label.grid(row=2 * index + 1, column=0, sticky="ew", padx=(px(14), px(10)), pady=px(7))
            self.wrap(label, px(210))
            tk.Label(body, text=self.size_text(size), font=self.fonts["small_bold"], fg=C["text"], bg=card.fill).grid(
                row=2 * index + 1, column=1, sticky="e")
            self.link(body, self.t("space_show"), lambda p=path: self.reveal_path(p), font="small").grid(
                row=2 * index + 1, column=2, sticky="e", padx=px(14))
        self.page_cards.append(card)
