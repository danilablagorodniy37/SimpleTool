"""What the programs and games on this PC need and do not find: Visual C++, DirectX, .NET and the like.

The scan only reads. It goes through the folders of the installed programs and games, reads which libraries each
program loads at its start (the import table of its exe, and of the libraries next to it that the exe loads), and
looks for them where Windows would: next to the program, in Windows itself, in the folders of PATH. For .NET it
reads the program's runtimeconfig.json and compares it with the runtimes installed.

Only libraries that come with a known redistributable package are judged. A program's own library that is missing
means a broken or unusual installation, which this scan cannot tell apart, so it says nothing about it.
"""
import collections
import datetime
import glob
import json
import os
import re
import struct
import time
import winreg

import programs
import uninstaller

MAX_DEPTH = 6         # folders below a program's own folder
MAX_PROGRAMS = 400    # exe files looked at in one folder tree: enough for any program, not for a folder of everything
MAX_FOLDERS = 6000
MAX_LIBRARIES = 400   # libraries followed from one exe

# Folders that hold installers of the packages themselves, sources or caches, not programs
SKIP_FOLDERS = re.compile(r"^(_?commonredist|_?redist(ributables?)?|directx|vcredist.*|dotnet.*redist.*|prerequisites|"
                          r"installers?|node_modules|\.git|__pycache__|\$.*)$", re.IGNORECASE)
# Installers and helpers: whether they start does not decide whether the program does
SKIP_PROGRAMS = re.compile(r"unins|setup|install|redist|dxwebsetup|crash|report|updat", re.IGNORECASE)

# Libraries of the redistributable packages: (pattern, package)
LIBRARIES = [(re.compile(pattern, re.IGNORECASE), package) for pattern, package in (
    (r"(msvc[rp]|mfc|atl|vcomp)80u?\.dll", "vc2005"),
    (r"(msvc[rp]|mfc|atl|vcomp)90u?\.dll", "vc2008"),
    (r"(msvc[rp]|mfc|atl|vcomp)100u?\.dll", "vc2010"),
    (r"(msvc[rp]|mfc|atl|vcomp|vccorlib)110u?\.dll", "vc2012"),
    (r"(msvc[rp]|mfc|atl|vcomp|vccorlib)120u?\.dll", "vc2013"),
    (r"(msvcp|vcruntime|mfc|concrt|vcomp|vccorlib|vcamp)140(u|_\w+)?\.dll", "vc2015"),
    # Not XInput 1.4 and 9.1.0 and not d3dcompiler_46 and 47: Windows has them, or the program brings them
    (r"d3dx9_\d+\.dll|d3dx10(_\d+)?\.dll|d3dx11_\d+\.dll|d3dcompiler_(3\d|4[0-3])\.dll|xinput1_[1-3]\.dll|"
     r"x3daudio1_\d\.dll|xapofx1_\d\.dll", "directx"),
    (r"openal32\.dll", "openal"),
    (r"physxloader(64)?\.dll", "physx"),
)]
SIDE_BY_SIDE = {"vc2005": "microsoft.vc80.", "vc2008": "microsoft.vc90."}  # they live in WinSxS, not in System32
# A file that shows the package is installed, for the list of what is there
PROBES = {"vc2010": "msvcr100.dll", "vc2012": "msvcr110.dll", "vc2013": "msvcr120.dll", "vc2015": "vcruntime140.dll",
          "directx": "d3dx9_43.dll", "openal": "openal32.dll"}
VC_YEARS = {"vc2005": "2005", "vc2008": "2008", "vc2010": "2010", "vc2012": "2012", "vc2013": "2013",
            "vc2015": "2015–2026"}
WINGET = {"vc2005": "Microsoft.VCRedist.2005.{arch}", "vc2008": "Microsoft.VCRedist.2008.{arch}",
          "vc2010": "Microsoft.VCRedist.2010.{arch}", "vc2012": "Microsoft.VCRedist.2012.{arch}",
          "vc2013": "Microsoft.VCRedist.2013.{arch}", "vc2015": "Microsoft.VCRedist.2015+.{arch}",
          "openal": "CreativeTechnology.OpenAL", "physx": "Nvidia.PhysX",
          "webview2": "Microsoft.EdgeWebView2Runtime"}
# Not from winget: its DirectX package is for Store apps and does not give desktop games their libraries, and .NET
# Framework 3.5 is a part of Windows
PAGES = {"directx": "https://www.microsoft.com/download/details.aspx?id=35"}
NETFX35 = ("fondue.exe", "/enable-feature:NetFx3")

FRAMEWORKS = {"Microsoft.WindowsDesktop.App": "desktop", "Microsoft.NETCore.App": "desktop",
              "Microsoft.AspNetCore.App": "aspnet"}
# https://dotnet.microsoft.com/platform/support/policy/dotnet-core (checked 30 December 2026)
DOTNET_ENDS = {"2.1": datetime.date(2021, 8, 21), "3.0": datetime.date(2020, 3, 3), "3.1": datetime.date(2022, 12, 13),
               "5": datetime.date(2022, 5, 10), "6": datetime.date(2024, 11, 12), "7": datetime.date(2024, 5, 14),
               "8": datetime.date(2026, 11, 10), "9": datetime.date(2026, 11, 10), "10": datetime.date(2028, 11, 14)}
WEBVIEW2 = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"


class Component:
    """A package programs need: installed or missing, and who needs it."""

    def __init__(self, package, arch="", version=""):
        self.package = package  # "vc2013", "directx", "dotnet-desktop-8"...
        self.arch = arch        # "x64", "x86" or "" when there is only one
        self.version = version  # the version installed, "" when missing or not known
        self.users = {}         # program title -> {exe path below the program's folder: [libraries or versions]}

    def __repr__(self):
        return f"Component({self.key!r}, {sorted(self.users)})"

    @property
    def key(self):
        return f"{self.package}:{self.arch}" if self.arch else self.package

    @property
    def name(self):
        suffix = f" ({self.arch})" if self.arch else ""
        if self.package in VC_YEARS:
            return f"Microsoft Visual C++ {VC_YEARS[self.package]}{suffix}"
        if self.package.startswith("dotnet-"):
            _, kind, major = self.package.split("-")
            return f"{'ASP.NET Core' if kind == 'aspnet' else '.NET Desktop Runtime'} {major}{suffix}"
        return {"directx": "DirectX End-User Runtime (June 2010)", "openal": "OpenAL", "physx": "NVIDIA PhysX",
                "netfx35": ".NET Framework 3.5", "webview2": "Microsoft Edge WebView2"}[self.package]

    @property
    def winget(self):
        """The package's id in winget, or None when it is installed another way."""
        if self.package.startswith("dotnet-"):
            _, kind, major = self.package.split("-")
            return f"Microsoft.DotNet.{'AspNetCore' if kind == 'aspnet' else 'DesktopRuntime'}.{major.replace('.', '_')}"
        pattern = WINGET.get(self.package)
        return pattern.format(arch=self.arch) if pattern else None

    @property
    def page(self):
        return PAGES.get(self.package)

    @property
    def ended(self):
        """When Microsoft stopped fixing it (.NET), or None."""
        return DOTNET_ENDS.get(self.package.split("-")[2]) if self.package.startswith("dotnet-") else None

    def add(self, title, exe, what):
        found = self.users.setdefault(title, {}).setdefault(exe, [])
        if what not in found:
            found.append(what)


# --- Reading programs ---

Image = collections.namedtuple("Image", "bits libraries managed")  # managed: the CLR version text, or ""


def read_image(path):
    """What an exe or DLL loads at its start (Image), or None when it is not a program for this PC's processor kinds.
    Only the headers and the import table are read, never the whole file."""
    with open(path, "rb") as f:
        head = f.read(4096)
        if len(head) < 64 or head[:2] != b"MZ":
            return None
        start = struct.unpack_from("<I", head, 0x3C)[0]
        f.seek(start)
        header = f.read(4096)
        if len(header) < 264 or header[:4] != b"PE\0\0":
            return None
        machine, count, _, _, _, size, _ = struct.unpack_from("<HHIIIHH", header, 4)
        if machine not in (0x14C, 0x8664):  # x86, x64
            return None
        magic = struct.unpack_from("<H", header, 24)[0]
        directory = 24 + (112 if magic == 0x20B else 96)
        sections = []
        for i in range(min(count, 96)):
            offset = 24 + size + 40 * i
            if offset + 24 > len(header):
                break
            virtual, address, raw, pointer = struct.unpack_from("<IIII", header, offset + 8)
            sections.append((address, max(virtual, raw), pointer))

        def place(rva):
            return next((rva - address + pointer for address, length, pointer in sections
                         if address <= rva < address + length), None)

        def read(rva, length):
            offset = place(rva)
            if offset is None:
                return b""
            f.seek(offset)
            return f.read(length)

        libraries = []
        rva = struct.unpack_from("<I", header, directory + 8)[0]
        table = read(rva, 20 * 512) if rva else b""
        for i in range(len(table) // 20):
            name = struct.unpack_from("<5I", table, i * 20)[3]
            if not name:
                break
            text = read(name, 260).split(b"\0")[0].decode("latin-1").lower()
            if text:
                libraries.append(text)
        managed = ""
        rva = struct.unpack_from("<I", header, directory + 8 * 14)[0]
        if rva:
            clr = read(rva, 16)
            if len(clr) == 16:
                metadata = read(struct.unpack_from("<I", clr, 8)[0], 64)
                if metadata[:4] == b"BSJB":
                    managed = metadata[16:48].split(b"\0")[0].decode("latin-1")
        return Image(64 if machine == 0x8664 else 32, libraries, managed)


def package_of(library):
    return next((package for pattern, package in LIBRARIES if pattern.fullmatch(library)), None)


class System:
    """Where Windows finds libraries, and what of the packages is installed. One per scan."""

    def __init__(self, windows=None, path=None, dotnet=None):
        self.windows = windows or os.environ.get("SystemRoot", r"C:\Windows")
        wow = os.path.join(self.windows, "SysWOW64")
        system = os.path.join(self.windows, "System32")
        # A 32-bit Windows has one folder, for its 32-bit programs
        self.folders = {64: system, 32: wow if os.path.isdir(wow) else system}
        path = os.environ.get("PATH", "") if path is None else path
        self.path = [os.path.expandvars(folder.strip().strip('"')) for folder in path.split(os.pathsep) if folder.strip()]
        self.found = {}
        self.dotnet = installed_dotnet() if dotnet is None else dotnet
        try:
            self.assemblies = {name.lower() for name in os.listdir(os.path.join(self.windows, "WinSxS"))
                               if ".vc80." in name.lower() or ".vc90." in name.lower()}
        except OSError:
            self.assemblies = None  # cannot be read: then nothing is said about these two packages

    def has(self, library, bits):
        """Whether Windows finds the library for a program of that kind outside the program's own folder."""
        key = (library, bits)
        if key not in self.found:
            self.found[key] = self._look(library, bits)
        return self.found[key]

    def _look(self, library, bits):
        if library.startswith(("api-ms-", "ext-ms-")):
            return True
        package = package_of(library)
        if package in SIDE_BY_SIDE and self.side_by_side(package, bits):
            return True
        if any(os.path.exists(os.path.join(folder, library)) for folder in (self.folders[bits], self.windows)):
            return True
        return any(os.path.exists(os.path.join(folder, library)) for folder in self.path)

    def side_by_side(self, package, bits):
        if self.assemblies is None:
            return True
        start = ("amd64_" if bits == 64 else "x86_") + SIDE_BY_SIDE[package]
        return any(name.startswith(start) and ".crt" in name for name in self.assemblies)


# --- .NET ---

def _version(text):
    numbers = re.match(r"(\d+)\.(\d+)(?:\.(\d+))?", str(text or ""))
    return tuple(int(n or 0) for n in numbers.groups()) if numbers else None


def _read(hive, path, name):
    try:
        with winreg.OpenKey(hive, path) as key:
            return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def installed_dotnet():
    """{(framework, bits): [versions]} of the .NET runtimes installed for every program."""
    found = {}
    for bits, arch, variable in ((64, "x64", "ProgramW6432"), (32, "x86", "ProgramFiles(x86)")):
        folders = {os.path.join(os.environ.get(variable) or "", "dotnet")}
        # The installer writes both kinds into the 32-bit view of the registry
        place = _read(winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\dotnet\Setup\InstalledVersions\{arch}",
                      "InstallLocation")
        if isinstance(place, str) and place.strip():
            folders.add(place.strip().rstrip("\\"))
        for folder in folders:
            for framework in FRAMEWORKS:
                for entry in glob.glob(os.path.join(glob.escape(folder), "shared", framework, "*")):
                    version = _version(os.path.basename(entry))
                    if version and version not in found.setdefault((framework, bits), []):
                        found[(framework, bits)].append(version)
    return found


def dotnet_satisfied(needed, policy, installed):
    """Whether .NET starts a program that asks for version needed with this roll-forward policy.
    https://learn.microsoft.com/dotnet/core/versions/selection"""
    policy = (policy or "Minor").lower()
    if policy in ("disable", "latestpatch"):
        return any(have[:2] == needed[:2] and have >= needed for have in installed)
    if policy in ("major", "latestmajor"):
        return any(have >= needed for have in installed)
    return any(have[0] == needed[0] and have >= needed for have in installed)


def dotnet_needs(path):
    """[(framework, version, policy)] a runtimeconfig.json asks for; [] for a program that brings its own .NET."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            options = json.load(f).get("runtimeOptions") or {}
    except (OSError, ValueError, AttributeError):
        return []
    if not isinstance(options, dict) or options.get("includedFrameworks"):
        return []
    wanted = options.get("frameworks") or [options.get("framework")]
    needs = []
    for item in wanted if isinstance(wanted, list) else []:
        if isinstance(item, dict) and item.get("name") in FRAMEWORKS and _version(item.get("version")):
            needs.append((item["name"], _version(item["version"]), options.get("rollForward")))
    return needs


def dotnet_package(framework, version):
    major = f"{version[0]}.{version[1]}" if version[0] < 5 else str(version[0])
    return f"dotnet-{FRAMEWORKS[framework]}-{major}"


def framework35_installed():
    return _read(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\NET Framework Setup\NDP\v3.5", "Install") == 1


def needs_framework35(exe, managed):
    """A program built for .NET 2.0–3.5 that does not say it also runs on .NET 4."""
    if not managed.startswith(("v2.", "v1.")):
        return False
    try:
        with open(exe + ".config", encoding="utf-8-sig", errors="replace") as f:
            return not re.search(r"supportedRuntime[^>]*version\s*=\s*[\"']v4", f.read(256 * 1024), re.IGNORECASE)
    except OSError:
        return True


# --- Where the programs are ---

def steam_games():
    """[(folder, name)] of the games in every Steam library of this PC."""
    folder = _read(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath")
    if not isinstance(folder, str):
        return []
    libraries = {os.path.normcase(os.path.normpath(folder)): folder}
    try:
        with open(os.path.join(folder, "steamapps", "libraryfolders.vdf"), encoding="utf-8", errors="replace") as f:
            for path in re.findall(r'"path"\s+"([^"]+)"', f.read()):
                path = path.replace("\\\\", "\\")
                libraries.setdefault(os.path.normcase(os.path.normpath(path)), path)
    except OSError:
        pass
    games = {}
    for library in libraries.values():
        apps = os.path.join(library, "steamapps")
        names = {}
        for manifest in glob.glob(os.path.join(glob.escape(apps), "appmanifest_*.acf")):
            try:
                with open(manifest, encoding="utf-8", errors="replace") as f:
                    text = f.read(64 * 1024)
            except OSError:
                continue
            name, place = (re.search(rf'"{field}"\s+"([^"]+)"', text) for field in ("name", "installdir"))
            if name and place:
                names[place.group(1).lower()] = name.group(1)
        try:  # every folder, also a game copied there by hand, which has no manifest
            entries = [entry.name for entry in os.scandir(os.path.join(apps, "common")) if entry.is_dir()]
        except OSError:
            continue
        for entry in entries:
            path = os.path.normpath(os.path.join(apps, "common", entry))
            games.setdefault(os.path.normcase(path), (path, names.get(entry.lower(), entry)))
    return list(games.values())


def epic_games():
    """[(folder, name)] of the games the Epic Games Launcher installed."""
    games = []
    folder = os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "Epic", "EpicGamesLauncher", "Data", "Manifests")
    for path in glob.glob(os.path.join(glob.escape(folder), "*.item")):
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        place = data.get("InstallLocation") if isinstance(data, dict) else None
        if isinstance(place, str) and os.path.isdir(place):
            games.append((os.path.normpath(place), str(data.get("DisplayName") or os.path.basename(place))))
    return games


def shortcut_programs():
    """[(exe, name)] the Start menu and the desktop point to: programs that are only unpacked are found here."""
    menu = r"Microsoft\Windows\Start Menu\Programs"
    places = [(os.path.join(os.environ.get(root, ""), menu), True) for root in ("ProgramData", "APPDATA")
              if os.environ.get(root)]
    places += [(os.path.join(os.environ.get(root, ""), "Desktop"), False) for root in ("PUBLIC", "USERPROFILE")
               if os.environ.get(root)]
    found = {}
    for folder, deep in places:
        pattern = os.path.join(glob.escape(folder), "**", "*.lnk") if deep else os.path.join(glob.escape(folder), "*.lnk")
        for link in glob.iglob(pattern, recursive=deep):
            try:
                with open(link, "rb") as f:
                    target = programs.shortcut_target(f.read(256 * 1024))
            except (OSError, ValueError, struct.error):
                continue
            target = target[0] if isinstance(target, tuple) else target
            if target and target.lower().endswith(".exe") and uninstaller._local(target):
                found.setdefault(os.path.normcase(target), (target, os.path.splitext(os.path.basename(link))[0]))
    return list(found.values())


def too_broad(folder):
    """Whether a folder holds more than one program: a drive, Windows, Program Files, a user's own folders or a
    folder above one of them."""
    folder = os.path.normcase(os.path.normpath(folder)).rstrip("\\")
    windows = os.path.normcase(os.environ.get("SystemRoot", r"C:\Windows"))
    if len(folder) <= 3 or folder == windows or folder.startswith(windows + "\\"):
        return True
    return any(folder == known or known.startswith(folder + "\\") for known in uninstaller._known_folders())


def places(installed=None, extra=()):
    """([(folder, title)], [(exe, title)]): the folders of installed programs and games to look through, and single
    programs outside of them; extra: folders the user added. A folder that is not one program's own (a drive,
    Program Files, Windows) is left out."""
    folders = {}

    def add(folder, title):
        norm = os.path.normcase(os.path.normpath(folder))
        if not too_broad(norm):
            folders.setdefault(norm, (os.path.normpath(folder), title))

    for folder, title in steam_games() + epic_games():
        add(folder, title)
    for program in uninstaller.installed_programs() if installed is None else installed:
        place = uninstaller.program_location(program)
        if place:
            add(place[0], program.name)
    for folder in extra:
        if os.path.isdir(folder):
            add(folder, os.path.basename(os.path.normpath(folder)))
    windows = os.path.normcase(os.environ.get("SystemRoot", r"C:\Windows")) + "\\"
    single = [(exe, title) for exe, title in shortcut_programs()
              if not os.path.normcase(exe).startswith(windows)
              and not any(os.path.normcase(exe).startswith(folder + "\\") for folder in folders)]
    return list(folders.values()), single


# --- The scan ---

class _Tree:
    """One program's folder: its exe files, its runtimeconfig.json files and the names of every library in it."""

    def __init__(self, folder, stop_at=()):
        self.folder, self.exes, self.configs = folder, [], []
        self.names, self.listing, self.own_dotnet = set(), {}, False
        base, seen = folder.rstrip("\\").count("\\"), 0
        for path, folders, files in os.walk(folder):
            seen += 1
            if seen > MAX_FOLDERS:
                break
            deep = path.rstrip("\\").count("\\") - base >= MAX_DEPTH
            folders[:] = [] if deep else [name for name in folders if not SKIP_FOLDERS.match(name)
                                          and os.path.normcase(os.path.join(path, name)) not in stop_at]
            names = {name.lower() for name in files}
            self.listing[path] = names
            self.names |= {name for name in names if name.endswith(".dll")}
            self.own_dotnet = self.own_dotnet or "hostfxr.dll" in names
            for name in files:
                lower = name.lower()
                if lower.endswith(".exe") and len(self.exes) < MAX_PROGRAMS and not SKIP_PROGRAMS.search(name):
                    self.exes.append(os.path.join(path, name))
                elif lower.endswith(".runtimeconfig.json"):
                    self.configs.append(os.path.join(path, name))

    def names_beside(self, path):
        folder = os.path.dirname(path)
        if folder not in self.listing:
            try:
                self.listing[folder] = {name.lower() for name in os.listdir(folder)}
            except OSError:
                self.listing[folder] = set()
        return self.listing[folder]


def missing_libraries(exe, tree, system, cache):
    """(libraries of known packages the exe cannot find at its start, [(library, bits)] of the ones it does find,
    the exe's Image). Libraries next to the exe are followed: what they load is needed at the start too."""
    def image(path):
        if path not in cache:
            try:
                cache[path] = read_image(path)
            except (OSError, struct.error, ValueError):
                cache[path] = None
        return cache[path]

    first = image(exe)
    if first is None:
        return [], [], None
    folder, beside = os.path.dirname(exe), tree.names_beside(exe)
    queue, seen, missing, found = list(first.libraries), set(), [], []
    while queue and len(seen) < MAX_LIBRARIES:
        library = queue.pop()
        if library in seen:
            continue
        seen.add(library)
        if library in beside:
            loaded = image(os.path.join(folder, library))
            if loaded and loaded.bits == first.bits:
                queue += loaded.libraries
            continue
        if not package_of(library):
            continue
        if system.has(library, first.bits):
            found.append(library)
        elif library not in tree.names:  # elsewhere in the program's folder: it knows where to look
            missing.append(library)
    return missing, found, first


def scan(report=lambda done, total: None, system=None, where=None, limit=None):
    """{"missing": [Component], "installed": [Component], "programs": how many folders and programs were looked at,
    "files": how many exe files, "partial": whether the time ran out}. Reading the folders takes from seconds to a
    few minutes on a hard disk: call it in the background. limit: seconds after which the rest is left out."""
    until = time.monotonic() + limit if limit else float("inf")
    system = system or System()
    folders, single = where or places()
    missing, installed = {}, {}
    cache, files = {}, 0
    roots = {os.path.normcase(folder) for folder, _ in folders}

    def component(table, package, arch=""):
        item = Component(package, arch)
        return table.setdefault(item.key, item)

    def look(exe, title, tree, name):
        lost, found, image = missing_libraries(exe, tree, system, cache)
        if image is None:
            return
        arch = "x64" if image.bits == 64 else "x86"
        for library in lost:
            package = package_of(library)
            component(missing, package, "" if package in ("directx", "openal", "physx") else arch).add(title, name, library)
        for library in found:
            package = package_of(library)
            component(installed, package, "" if package in ("directx", "openal", "physx") else arch).add(title, name, library)
        if image.managed and needs_framework35(exe, image.managed):
            table = installed if framework35 else missing
            component(table, "netfx35").add(title, name, image.managed)

    framework35 = framework35_installed()
    total = len(folders) + len(single)
    for index, (folder, title) in enumerate(folders):
        if time.monotonic() > until:
            break
        report(index, total)
        tree = _Tree(folder, roots - {os.path.normcase(folder)})
        for exe in tree.exes:
            files += 1
            look(exe, title, tree, os.path.relpath(exe, folder))
        for config in tree.configs if not tree.own_dotnet else ():
            stem = config[:-len(".runtimeconfig.json")]
            beside = tree.names_beside(config)
            exe = os.path.basename(stem).lower() + ".exe"
            if exe not in beside and os.path.basename(stem).lower() + ".dll" not in beside:
                continue  # left over from another build: there is nothing it belongs to
            image = None
            if exe in beside:
                try:
                    image = read_image(stem + ".exe")
                except (OSError, struct.error, ValueError):
                    pass
            bits = image.bits if image else 64
            for framework, version, policy in dotnet_needs(config):
                have = system.dotnet.get((framework, bits), [])
                table = installed if dotnet_satisfied(version, policy, have) else missing
                if table is installed:  # the runtime that runs it, which may be newer than the one asked for
                    version = max((v for v in have if v[0] == version[0]), default=max(have))
                component(table, dotnet_package(framework, version), "x64" if bits == 64 else "x86").add(
                    title, os.path.relpath(stem, folder), ".".join(map(str, version)))
    empty = _Tree.__new__(_Tree)
    empty.names, empty.listing = set(), {}
    for index, (exe, title) in enumerate(single):
        report(len(folders) + index, total)
        if os.path.isfile(exe):
            files += 1
            look(exe, title, empty, os.path.basename(exe))
    for item in present(system):  # with the ones nothing found needs, and the versions
        installed.setdefault(item.key, item).version = item.version
    report(total, total)
    return {"missing": sorted(missing.values(), key=lambda c: (-len(c.users), c.name)),
            "installed": sorted((c for c in installed.values() if c.key not in missing), key=lambda c: c.name),
            "programs": total, "files": files, "partial": time.monotonic() > until}


def present(system):
    """The packages installed on this PC, whether or not a program found here needs them."""
    from diagnostics import file_version  # diagnostics imports this module

    found = []
    for bits, arch in ((64, "x64"), (32, "x86")):
        for package in SIDE_BY_SIDE:
            if system.assemblies is not None and system.side_by_side(package, bits):
                found.append(Component(package, arch))
        for package, library in PROBES.items():
            path = os.path.join(system.folders[bits], library)
            if os.path.exists(path):
                version = file_version(path) if package.startswith("vc") else None
                found.append(Component(package, arch if package.startswith("vc") else "",
                                       ".".join(map(str, version[:3])) if version else ""))
    for (framework, bits), versions in system.dotnet.items():
        for major in {v[0] if v[0] >= 5 else v[:2] for v in versions}:
            newest = max(v for v in versions if (v[0] if v[0] >= 5 else v[:2]) == major)
            item = Component(dotnet_package(framework, newest), "x64" if bits == 64 else "x86",
                             ".".join(map(str, newest)))
            # The desktop runtime includes the plain one: both are one package here
            if item.key not in {c.key for c in found}:
                found.append(item)
    if framework35_installed():
        found.append(Component("netfx35", version="3.5"))
    for hive, path in ((winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\{WEBVIEW2}"),
                       (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\{WEBVIEW2}"), (winreg.HKEY_CURRENT_USER, rf"Software\{WEBVIEW2}")):
        version = _read(hive, path, "pv")
        if isinstance(version, str) and version not in ("", "0.0.0.0"):
            found.append(Component("webview2", version=version))
            break
    return found
