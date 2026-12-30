"""Updates and drivers Windows Update has for this PC and has not installed, through its own search.

Only a search, started by the user: installing stays with Windows Update, which knows the order, the restarts and
how to undo them. The drivers it lists are the ones Settings shows under Optional updates.
"""
import datetime
import json
import subprocess

import engine

TIMEOUT = 300  # the first search after a long time compares the whole catalogue

SCRIPT = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object Text.UTF8Encoding $false
try {
  $search = (New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher()
  $found = $search.Search('IsInstalled=0 and IsHidden=0').Updates
  $items = @($found | ForEach-Object { @{ title = [string]$_.Title; driver = [int]$_.Type -eq 2;
    size = [long]$_.MaxDownloadSize; maker = [string]$_.DriverManufacturer; device = [string]$_.DriverModel;
    date = $(if ([int]$_.Type -eq 2 -and $_.DriverVerDate) { $_.DriverVerDate.ToString('s') } else { '' }) } })
  @{ items = $items } | ConvertTo-Json -Depth 4 -Compress
} catch {
  @{ error = [string]$_.Exception.Message; code = [int64]$_.Exception.HResult } | ConvertTo-Json -Compress
}
"""


class Offer:
    def __init__(self, title, driver=False, size=0, maker="", device="", date=None):
        self.title = title
        self.driver = driver
        self.size = size      # bytes to download at most, 0 when not told
        self.maker = maker
        self.device = device
        self.date = date      # a driver's own date

    def __repr__(self):
        return f"Offer({self.title!r}, driver={self.driver})"


class SearchError(Exception):
    """The search failed; the text is what Windows Update said, "" when it said nothing useful."""


def search():
    """[Offer], the drivers after the updates."""
    try:
        done = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", SCRIPT],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              timeout=TIMEOUT, creationflags=engine.CREATE_NO_WINDOW, env=engine.clean_env())
    except subprocess.TimeoutExpired:
        raise SearchError("") from None  # its text is the whole script
    except OSError as exc:
        raise SearchError(str(exc)) from None
    return parse(done.stdout.decode("utf-8", errors="replace"))


def parse(text):
    try:
        answer = json.loads(text.strip().lstrip("\ufeff"))
    except ValueError:
        raise SearchError("") from None
    if not isinstance(answer, dict):
        raise SearchError("")
    if "error" in answer:
        code = answer.get("code")
        said = str(answer["error"] or "").strip()
        raise SearchError(f"{said} (0x{code & 0xFFFFFFFF:08X})".strip() if isinstance(code, int) else said)
    items = answer.get("items") or []
    offers = []
    for item in items if isinstance(items, list) else [items]:
        if not isinstance(item, dict) or not item.get("title"):
            continue
        try:
            date = datetime.datetime.fromisoformat(item.get("date") or "").date()
        except ValueError:
            date = None
        offers.append(Offer(item["title"], bool(item.get("driver")), int(item.get("size") or 0),
                            item.get("maker") or "", item.get("device") or "", date))
    return sorted(offers, key=lambda offer: (offer.driver, offer.title.lower()))
