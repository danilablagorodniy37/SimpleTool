"""What takes the space on a drive: the places known to grow, the largest folders and the largest files.

The scan only reads the names and sizes of files, and nothing is deleted here: every place comes with what it is and
how to free it with Windows' or the program's own tools. Sizes are what the files take on the drive: a file that is
only in the cloud counts as nothing, a sparse disk image as what it really holds.
"""
import ctypes
import glob
import heapq
import os
import re
import time
import winreg
from ctypes import wintypes

LARGE_FILE = 512 * 1024 ** 2  # files from this size are asked for their real size on the drive and can be listed
TOP_FILES = 25
TOP_FOLDERS = 15
PLACE_MIN = 100 * 1024 ** 2   # a known place smaller than this is not worth a line
REPARSE, OFFLINE, RECALL_OPEN, RECALL_DATA = 0x400, 0x1000, 0x40000, 0x400000

# How a place is freed. "cache": it comes back by itself when needed. "yours": the user's own things, their decision.
# "windows": Windows looks after it, never to be deleted by hand
KINDS = ("cache", "yours", "windows")

# (key, kind, paths, how to free it). The paths may have variables and wildcards; {drive} is the drive looked at.
# How: ("open", target[, arguments]) for a Windows page or tool, ("command", text) for a command to copy, None
PLACES = [
    ("recycle_bin", "yours", [r"{drive}\$Recycle.Bin"], ("open", "shell:RecycleBinFolder")),
    ("windows_old", "cache", [r"{drive}\Windows.old", r"{drive}\$WINDOWS.~BT", r"{drive}\$Windows.~WS"],
     ("open", "cleanmgr.exe", "/d {drive}")),
    ("update_files", "cache", [r"%SystemRoot%\SoftwareDistribution\Download"], ("open", "cleanmgr.exe", "/d {drive}")),
    ("delivery", "cache", [r"%SystemRoot%\ServiceProfiles\NetworkService\AppData\Local\Microsoft\Windows"
                           r"\DeliveryOptimization\Cache", r"%SystemRoot%\SoftwareDistribution\DeliveryOptimization"],
     ("open", "cleanmgr.exe", "/d {drive}")),
    ("temp", "cache", ["%TEMP%", r"%SystemRoot%\Temp"], ("open", "ms-settings:storagesense")),
    ("dumps", "cache", [r"%SystemRoot%\LiveKernelReports", r"%SystemRoot%\MEMORY.DMP", r"%SystemRoot%\Minidump",
                        r"%LOCALAPPDATA%\CrashDumps", r"%ProgramData%\Microsoft\Windows\WER"], None),
    ("hibernation", "windows", [r"{drive}\hiberfil.sys"], ("command", "powercfg /hibernate off")),
    ("page_file", "windows", [r"{drive}\pagefile.sys", r"{drive}\swapfile.sys"],
     ("open", "SystemPropertiesPerformance.exe")),
    ("restore_points", "windows", [r"{drive}\System Volume Information"], ("open", "SystemPropertiesProtection.exe")),
    ("installer", "windows", [r"%SystemRoot%\Installer", r"%ProgramData%\Package Cache"], None),
    ("drivers", "windows", [r"%SystemRoot%\System32\DriverStore\FileRepository"],
     ("open", "cleanmgr.exe", "/d {drive}")),
    ("shaders", "cache", [r"%LOCALAPPDATA%\NVIDIA\DXCache", r"%LOCALAPPDATA%\NVIDIA\GLCache",
                          r"%USERPROFILE%\AppData\LocalLow\NVIDIA\PerDriverVersion", r"%LOCALAPPDATA%\D3DSCache",
                          r"%LOCALAPPDATA%\AMD\DxCache", r"%LOCALAPPDATA%\AMD\DxcCache", r"%LOCALAPPDATA%\AMD\VkCache",
                          r"%USERPROFILE%\AppData\LocalLow\Intel\ShaderCache", r"{steam}\shadercache"],
     ("open", "cleanmgr.exe", "/d {drive}")),
    ("graphics_installers", "cache", [r"{drive}\NVIDIA", r"{drive}\AMD",
                                      r"%ProgramData%\NVIDIA Corporation\Downloader"], None),
    ("browsers", "cache", [rf"%LOCALAPPDATA%\{browser}\User Data\*\{part}"
                           for browser in (r"Google\Chrome", r"Microsoft\Edge", r"BraveSoftware\Brave-Browser",
                                           "Vivaldi", r"Yandex\YandexBrowser", "CentBrowser", "Chromium")
                           for part in ("Cache", "Code Cache", "GPUCache", r"Service Worker\CacheStorage")] +
     [r"%LOCALAPPDATA%\Mozilla\Firefox\Profiles\*\cache2", r"%LOCALAPPDATA%\Opera Software\*\Cache",
      r"%APPDATA%\Opera Software\*\Cache"], None),
    ("messengers", "cache", [rf"%APPDATA%\{name}\{part}" for name in ("discord", "Slack", "Microsoft\\Teams")
                             for part in ("Cache", "Code Cache", "GPUCache")] +
     [r"%APPDATA%\Telegram Desktop\tdata\user_data*", r"%LOCALAPPDATA%\Spotify\Storage", r"%LOCALAPPDATA%\Spotify\Data"],
     None),
    ("phone_backups", "yours", [r"%USERPROFILE%\Apple\MobileSync\Backup",
                                r"%APPDATA%\Apple Computer\MobileSync\Backup"], None),
    ("recordings", "yours", [r"%USERPROFILE%\Videos\NVIDIA", r"%USERPROFILE%\Videos\Captures",
                             r"%USERPROFILE%\Videos\Radeon ReLive"], None),
    ("downloads", "yours", [r"{downloads}"], None),
    ("docker", "yours", [r"%LOCALAPPDATA%\Docker\wsl"], ("command", "docker system prune")),
    ("wsl", "yours", [r"%LOCALAPPDATA%\Packages\*\LocalState\ext4.vhdx", r"%LOCALAPPDATA%\wsl"], None),
    ("ai_models", "yours", [r"%USERPROFILE%\.ollama\models", r"%OLLAMA_MODELS%", r"%USERPROFILE%\.cache\huggingface",
                            "%HF_HOME%", r"%USERPROFILE%\.cache\torch", r"%USERPROFILE%\.lmstudio\models",
                            r"%USERPROFILE%\.cache\lm-studio\models"], None),
    ("android", "yours", [r"%USERPROFILE%\.android\avd", r"%LOCALAPPDATA%\Android\Sdk", "%ANDROID_HOME%",
                          "%ANDROID_SDK_ROOT%", "%ANDROID_AVD_HOME%"], None),
    ("npm", "cache", [r"%LOCALAPPDATA%\npm-cache"], ("command", "npm cache clean --force")),
    ("yarn", "cache", [r"%LOCALAPPDATA%\Yarn\Cache"], ("command", "yarn cache clean")),
    ("pnpm", "cache", [r"%LOCALAPPDATA%\pnpm\store", r"%LOCALAPPDATA%\pnpm-cache"], ("command", "pnpm store prune")),
    ("pip", "cache", [r"%LOCALAPPDATA%\pip\cache"], ("command", "pip cache purge")),
    ("uv", "cache", [r"%LOCALAPPDATA%\uv\cache"], ("command", "uv cache prune")),
    ("conda", "cache", [r"%USERPROFILE%\anaconda3\pkgs", r"%USERPROFILE%\miniconda3\pkgs", r"%USERPROFILE%\.conda\pkgs"],
     ("command", "conda clean --all")),
    ("nuget", "cache", [r"%USERPROFILE%\.nuget\packages", r"%LOCALAPPDATA%\NuGet"],
     ("command", "dotnet nuget locals all --clear")),
    ("gradle", "cache", [r"%USERPROFILE%\.gradle\caches", r"%USERPROFILE%\.gradle\wrapper"], None),
    ("maven", "yours", [r"%USERPROFILE%\.m2\repository"], None),
    ("cargo", "cache", [r"%USERPROFILE%\.cargo\registry", r"%USERPROFILE%\.cargo\git"], None),
    ("go", "cache", [r"%USERPROFILE%\go\pkg\mod", r"%LOCALAPPDATA%\go-build"], ("command", "go clean -cache -modcache")),
    ("test_browsers", "cache", [r"%LOCALAPPDATA%\ms-playwright", r"%USERPROFILE%\.cache\puppeteer"], None),
    # Not Toolbox, which keeps the programs themselves there
    ("jetbrains", "yours", [r"%LOCALAPPDATA%\JetBrains\*20*"], None),
]


class Place:
    """A known place on the drive with its size."""

    def __init__(self, key, kind, size, paths, how):
        self.key = key
        self.kind = kind
        self.size = size
        self.paths = paths  # the ones that are there, the largest first
        self.how = how

    def __repr__(self):
        return f"Place({self.key!r}, {self.size})"


class Report:
    def __init__(self, drive):
        self.drive = drive          # "C:"
        self.total = self.free = 0  # of the drive, as Windows tells them
        self.files = 0
        self.unread = 0             # folders this account may not look into
        self.places = []            # [Place], the largest first
        self.folders = []           # [(path, size)]: where the rest is
        self.large = []             # [(path, size)] of the largest files
        self.projects = {}          # {"node_modules": (size, how many), "venv": ...}: spread over many folders
        self.stopped = False


def drives():
    """[(drive, total, free)] of the fixed and removable drives with a file system."""
    kernel32 = ctypes.windll.kernel32
    found = []
    mask = kernel32.GetLogicalDrives()
    for i in range(26):
        drive = f"{chr(65 + i)}:"
        if mask >> i & 1 and kernel32.GetDriveTypeW(drive + "\\") in (2, 3):  # DRIVE_REMOVABLE, DRIVE_FIXED
            sizes = drive_space(drive)
            if sizes:
                found.append((drive, *sizes))
    return found


def drive_space(drive):
    free, total = ctypes.c_ulonglong(), ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.GetDiskFreeSpaceExW(drive + "\\", None, ctypes.byref(total), ctypes.byref(free)) \
            or not total.value:
        return None
    return total.value, free.value


def size_on_drive(path, size):
    """What a large file takes on the drive: a sparse or compressed one takes less than its size."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCompressedFileSizeW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(wintypes.DWORD)]
    kernel32.GetCompressedFileSizeW.restype = wintypes.DWORD
    high = wintypes.DWORD()
    ctypes.set_last_error(0)
    low = kernel32.GetCompressedFileSizeW(path, ctypes.byref(high))
    if low == 0xFFFFFFFF and ctypes.get_last_error():
        return size
    return min(size, (high.value << 32) + low)


def scan(drive, report=lambda files, taken: None, stop=lambda: False):
    """Walks the whole drive ("C:") and returns a Report. report is called about ten times a second with the files
    and bytes counted so far; stop() is asked as often, and a scan stopped halfway returns what it counted."""
    result = Report(drive)
    result.total, result.free = drive_space(drive) or (0, 0)
    root = drive + "\\"
    sizes, parents, order = {root: 0}, {root: None}, []
    pending, large, taken = [root], [], 0
    projects = {"node_modules": [], "venv": []}
    said = time.monotonic()
    while pending:
        folder = pending.pop()
        order.append(folder)
        own = 0
        try:
            entries = os.scandir(folder)
        except OSError:
            result.unread += 1
            continue
        with entries:
            while True:
                try:
                    entry = next(entries)
                except StopIteration:
                    break
                except OSError:
                    result.unread += 1
                    break
                try:
                    info = entry.stat(follow_symlinks=False)  # from the folder listing: the file itself is not opened
                except OSError:
                    continue
                attributes = info.st_file_attributes
                if entry.is_dir(follow_symlinks=False):
                    if attributes & REPARSE and not attributes & (RECALL_OPEN | RECALL_DATA):
                        continue  # a link to another folder, which is counted where it really is
                    path = entry.path
                    sizes[path], parents[path] = 0, folder
                    pending.append(path)
                    if entry.name == "node_modules" and "\\node_modules\\" not in folder + "\\":
                        projects["node_modules"].append(path)
                    continue
                result.files += 1
                if attributes & (OFFLINE | RECALL_DATA):
                    continue  # only in the cloud
                size = info.st_size
                if size >= LARGE_FILE:
                    size = size_on_drive(entry.path, size)
                    heapq.heappush(large, (size, entry.path))
                    if len(large) > TOP_FILES:
                        heapq.heappop(large)
                elif entry.name == "pyvenv.cfg":
                    projects["venv"].append(folder)
                own += size
        sizes[folder] = own
        taken += own
        now = time.monotonic()
        if now - said > 0.1:
            said = now
            report(result.files, taken)
            if stop():
                result.stopped = True
                break
    for folder in reversed(order):  # children are always after their parents
        parent = parents[folder]
        if parent is not None:
            sizes[parent] += sizes[folder]
    result.large = [(path, size) for size, path in sorted(large, reverse=True)]
    result.projects = {name: (sum(sizes.get(path, 0) for path in paths), len(paths))
                       for name, paths in projects.items() if paths}
    result.places = known_places(drive, sizes)
    windows = windows_place(sizes, parents, result.places)
    if windows:
        result.places = sorted(result.places + [windows], key=lambda place: -place.size)
    result.folders = largest_folders(root, sizes, parents, result.places)
    return result


# --- Known places ---

def _folder_of(name, fallback):
    """A folder of the user that can be moved in its properties, such as Downloads."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
            return os.path.expandvars(winreg.QueryValueEx(key, name)[0])
    except OSError:
        return os.path.expandvars(fallback)


def _steam():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            return os.path.join(os.path.normpath(winreg.QueryValueEx(key, "SteamPath")[0]), "steamapps")
    except OSError:
        return ""


def expand(pattern, drive):
    """The existing paths of a pattern of PLACES on this drive."""
    if "{steam}" in pattern:
        steam = _steam()
        if not steam:
            return []
        pattern = pattern.replace("{steam}", steam)
    if "{downloads}" in pattern:
        pattern = _folder_of("{374DE290-123F-4565-9164-39C4925E467B}", r"%USERPROFILE%\Downloads")
    path = os.path.expandvars(pattern.replace("{drive}", drive))
    if not path or "%" in path or os.path.splitdrive(path)[0].upper() != drive.upper():
        return []
    if "*" in path:
        return glob.glob(path)
    return [path] if os.path.lexists(path) else []


def known_places(drive, sizes):
    """[Place] of PLACES on the drive, the largest first."""
    lookup = {os.path.normcase(path): size for path, size in sizes.items()}
    found = []
    for key, kind, patterns, how in PLACES:
        paths = {}
        for pattern in patterns:
            for path in expand(pattern, drive):
                norm = os.path.normcase(os.path.normpath(path))
                size = lookup.get(norm)
                if size is None:
                    try:
                        size = size_on_drive(path, os.lstat(path).st_size)
                    except OSError:
                        continue
                paths[norm] = (path, size)
        # A place inside another one of the same kind is counted once
        paths = {norm: item for norm, item in paths.items()
                 if not any(norm.startswith(other + "\\") for other in paths if other != norm)}
        total = sum(size for path, size in paths.values())
        if total >= PLACE_MIN:
            how = tuple(part.replace("{drive}", drive) for part in how) if how else None
            found.append(Place(key, kind, total, [path for path, size in sorted(paths.values(), key=lambda i: -i[1])], how))
    return sorted(found, key=lambda place: -place.size)


def windows_place(sizes, parents, places):
    """Windows itself, without the places named separately and without WinSxS: nearly all of its files are the same
    ones as in the other folders of Windows (hard links), and counting both would double them."""
    windows = os.path.normcase(os.environ.get("SystemRoot", r"C:\Windows"))
    lookup = {os.path.normcase(path): size for path, size in sizes.items()}
    if windows not in lookup:
        return None
    inside = {os.path.normcase(os.path.normpath(path)) for place in places for path in place.paths}
    inside = {path for path in inside if path.startswith(windows + "\\")} | {windows + "\\winsxs"}
    size = lookup[windows] - sum(lookup.get(path, 0) for path in inside)
    return Place("windows", "windows", size, [windows], None) if size >= PLACE_MIN else None


# Folders that only hold the folders of many programs or of a user: their own size says nothing
SHELF = re.compile(r"\\(appdata(\\(local|locallow|roaming))?|users(\\[^\\]+)?|program files( \(x86\))?|programdata|programs|"
                   r"steamapps(\\common)?|games|documents|desktop|packages)$")
# The ones whose subfolders are a program each: its line is its own folder, however deep its files are
PROGRAM_SHELF = re.compile(r"\\(appdata\\(local|locallow|roaming)|program files( \(x86\))?|programdata|programs|"
                           r"common|packages)$")


def largest_folders(root, sizes, parents, places):
    """[(path, size)] of the folders that say most about where the space went, without the known places: the folders
    that only hold others, and chains with nearly all of their content in one subfolder, are opened."""
    names, children = {os.path.normcase(path): path for path in sizes}, {}
    for path, parent in parents.items():
        if parent is not None:
            children.setdefault(parent, []).append(path)
    known = {os.path.normcase(os.path.normpath(path)) for place in places for path in place.paths}
    rest = dict(sizes)
    for norm in known:  # taken off every folder above it
        path = names.get(norm)
        folder = parents.get(path) if path else None
        while folder is not None:
            rest[folder] -= sizes[path]
            folder = parents[folder]
    minimum = max(1024 ** 3, rest[root] // 200)
    result, heap = [], [(-rest[child], child) for child in children.get(root, [])]
    heapq.heapify(heap)
    while heap and len(result) < TOP_FOLDERS:
        size, folder = heapq.heappop(heap)
        size, norm = -size, os.path.normcase(folder)
        if size < minimum:
            break
        if norm in known:
            continue
        inside = [(rest[child], child) for child in children.get(folder, []) if os.path.normcase(child) not in known]
        most, depth = max(inside, default=(0, ""))[0], norm.count("\\")
        own = PROGRAM_SHELF.search(os.path.dirname(norm)) and not SHELF.search(norm)
        if not own and inside and (SHELF.search(norm) or depth == 1 and most >= minimum or depth < 4 and most >= 0.7 * size):
            for child_size, child in inside:
                heapq.heappush(heap, (-child_size, child))
        else:
            result.append((folder, size))
    return result
