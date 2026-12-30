"""Updates of the installed programs and missing packages through winget, Windows' own package manager.

winget compares the programs of this PC with Microsoft's public catalogue and installs with the makers' own
installers. SimpleTool runs it only when the user asks: looking for updates downloads the catalogue from Microsoft,
and installing accepts the licence terms of the chosen package.
"""
import datetime
import os
import re
import shutil
import subprocess

import engine

LIST_TIMEOUT = 180
INSTALL_TIMEOUT = 3600  # a big program on a slow line; the window can be left alone meanwhile
COMMON = ["--accept-source-agreements", "--disable-interactivity"]
SILENT = ["--silent", "--accept-package-agreements"]

# https://github.com/microsoft/winget-cli/blob/master/doc/windows/package-manager/winget/returnCodes.md
BAD_ARGUMENTS = 0x8A150002
NOTHING_FOUND = 0x8A150014
OUTCOMES = {0: "done", 0x8A150109: "restart", 0x8A15010B: "restart", 0x8A15010A: "restart_first",
            0x8A15002B: "current", 0x8A15004F: "current", 0x8A150061: "current", 0x8A15010D: "current",
            0x8A15010E: "current", 0x8A150101: "in_use", 0x8A150103: "in_use", 0x8A150111: "in_use",
            0x8A150102: "busy", 0x8A150105: "disk_full", 0x8A150107: "offline", 0x8A15010C: "cancelled",
            0x8A15010F: "policy", 0x8A150011: "hash", 0x8A150056: "no_admin", 0x8A150019: "need_admin",
            NOTHING_FOUND: "not_found"}
SUCCESS = ("done", "restart", "current")

# Programs whose second number is a main version too: 8.0 -> 8.4 converts the data for good
LINES_BY_TWO = {"Oracle.MySQL", "MySQL.MySQL", "MongoDB.Server"}

UNINSTALL = r"Microsoft\Windows\CurrentVersion\Uninstall"
EARLY = re.compile(r"(alpha|beta|preview|nightly|canary|insider|\bdev\b|\brc\d*\b)", re.IGNORECASE)


class WingetError(Exception):
    """winget is missing or could not answer. kind: "missing", "failed" or "timeout"."""

    def __init__(self, kind, text=""):
        super().__init__(text or kind)
        self.kind = kind


class Update:
    """A newer version of an installed program."""

    def __init__(self, id, name, version, available, source="winget", local=""):
        self.id = id
        self.name = name
        self.version = version      # installed, as winget reads it
        self.available = available
        self.source = source
        self.local = local          # winget's name of the installed entry: ARP\Machine\X64\<uninstall key>

    def __repr__(self):
        return f"Update({self.id!r}, {self.version!r} -> {self.available!r})"

    @property
    def key(self):
        """The registry key of the program in the list of installed programs, or None (a Store package)."""
        parts = self.local.split("\\", 3)
        if len(parts) < 4 or parts[0].upper() != "ARP":
            return None
        if parts[1].lower() == "user":
            return rf"HKCU\Software\{UNINSTALL}\{parts[3]}"
        view = "SOFTWARE" if parts[2].upper() != "X86" else r"SOFTWARE\WOW6432Node"
        return rf"HKLM\{view}\{UNINSTALL}\{parts[3]}"

    @property
    def early(self):
        """A test version: an update from a finished version to it is the user's own choice."""
        return bool(EARLY.search(self.available) or EARLY.search(self.id)) and not EARLY.search(self.version)

    @property
    def major(self):
        """A new main version (8.0 -> 9.0), which can change how the program works or need its data converted."""
        old, new = (re.match(r"\D*(\d+)(?:\.(\d+))?", text) for text in (self.version, self.available))
        if not old or not new:
            return False
        before, after = int(old.group(1)), int(new.group(1))
        year = datetime.date.today().year % 100
        if 15 <= before < after <= year:
            return False  # numbered by the year (7-Zip 24.09 -> 26.07): only a newer one
        if self.id in LINES_BY_TWO:
            return (before, int(old.group(2) or 0)) < (after, int(new.group(2) or 0))
        return after > before


def path():
    """winget.exe, or None: it comes with App Installer from Microsoft Store."""
    found = shutil.which("winget")
    if found:
        return found
    alias = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WindowsApps", "winget.exe")
    return alias if os.path.lexists(alias) else None


def run(arguments, timeout):
    """(exit code as an unsigned number, output). Raises WingetError when winget is missing or does not finish."""
    exe = path()
    if not exe:
        raise WingetError("missing")
    try:
        done = subprocess.run([exe] + arguments, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=timeout, creationflags=engine.CREATE_NO_WINDOW,
                              env=engine.clean_env())
    except subprocess.TimeoutExpired:
        raise WingetError("timeout") from None
    except OSError as exc:
        raise WingetError("failed", str(exc)) from None
    return done.returncode & 0xFFFFFFFF, done.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")


def updates():
    """[Update] of the programs winget knows a newer version of, by name."""
    code, text = run(["list", "--upgrade-available", "--details", "--source", "winget", "--output-locale", "en-US"]
                     + COMMON, LIST_TIMEOUT)
    if code == BAD_ARGUMENTS:  # an older winget: only the table
        code, text = run(["upgrade", "--source", "winget"] + COMMON, LIST_TIMEOUT)
        found = parse_table(text)
    else:
        found = parse_details(text)
    if code == NOTHING_FOUND or code == 0:
        return sorted(found, key=lambda u: u.name.lower())
    raise WingetError("failed", last_line(text) or f"0x{code:08X}")


def parse_details(text):
    """The answer of "winget list --details": a heading "(1/43) Name [Id]" and lines "Field: value" per program."""
    found, fields = [], None

    def finish():
        if not fields or not fields.get("available"):
            return
        source, version = fields["available"]
        found.append(Update(fields["id"], fields["name"], fields.get("version", ""), version, source,
                            fields.get("local identifier", "")))

    upgrades = False
    for line in text.split("\n"):
        line = line.rsplit("\r", 1)[-1]  # the progress spinner writes over its own line
        heading = re.match(r"(?:\(\d+/\d+\) )?(.+) \[([^\[\]\s]+)\]\s*$", line)
        if heading and not line.startswith(" "):
            finish()
            fields, upgrades = {"name": heading.group(1).strip(), "id": heading.group(2)}, False
            continue
        if fields is None:
            continue
        if line.startswith("Available Upgrades:"):
            upgrades = True
        elif upgrades and line.startswith(" "):
            entry = re.match(r"\s+(\S+) \[(.+)\]\s*$", line)
            if entry and "available" not in fields:
                fields["available"] = entry.groups()
        else:
            upgrades = False
            name, colon, value = line.partition(":")
            if colon:
                fields.setdefault(name.strip().lower(), value.strip())
    finish()
    return found


def parse_table(text):
    """The table of "winget upgrade" of older versions. Its headings are translated, so the columns go by where the
    headings start: name, id, version, available, source."""
    lines = [line.rsplit("\r", 1)[-1].rstrip() for line in text.split("\n")]
    ruler = next((i for i, line in enumerate(lines) if len(line) > 20 and set(line) == {"-"}), None)
    if not ruler:
        return []
    starts = [match.start() for match in re.finditer(r"\S+", lines[ruler - 1])]
    if len(starts) not in (4, 5):
        return []
    found = []
    for line in lines[ruler + 1:]:
        if len(line) <= starts[3]:
            break  # the line that counts the updates, then other tables
        cells = [line[a:b].strip() for a, b in zip(starts, starts[1:] + [None])]
        if not cells[1] or " " in cells[1] or not cells[3]:
            break
        found.append(Update(cells[1], cells[0], cells[2], cells[3], cells[4] if len(cells) > 4 else "winget"))
    return found


def update(item):
    """Installs the newer version. Returns (outcome, detail): an outcome of OUTCOMES or "failed"."""
    return _install(["upgrade", "--id", item.id, "--exact", "--source", item.source])


def install(id, arch=""):
    """Installs a package that is missing."""
    return _install(["install", "--id", id, "--exact", "--source", "winget"] +
                    (["--architecture", arch] if arch else []))


def _install(arguments):
    code, text = run(arguments + SILENT + COMMON, INSTALL_TIMEOUT)
    outcome = OUTCOMES.get(code, "failed")
    return outcome, "" if outcome in SUCCESS else failure(code, text)


def last_line(text):
    lines = [line.rsplit("\r", 1)[-1].strip() for line in text.split("\n")]
    return next((line for line in reversed(lines) if re.search(r"\w{3}", line)), "")


def failure(code, text):
    """What winget said about a failure, for the user: its last line, and the code to search for."""
    line = last_line(text)
    return f"{line} (0x{code:08X})" if line else f"0x{code:08X}"
