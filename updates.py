"""Checking for a newer SimpleTool: when the user presses "Check for updates", and once a day at start unless the
user turned that off in the Help menu.

blagotech.uk/api/simpletool answers with the newest stable release on GitHub (the same one the website's
download button gives). Nothing about the PC is sent: the request carries only what every web request does.
"""
import http.client
import json
import re
import urllib.error
import urllib.request

LATEST_URL = "https://blagotech.uk/api/simpletool"
# The website page for each language: it has the download button and the release notes
PAGES = {"en": "https://blagotech.uk/simpletool/", "ru": "https://blagotech.uk/ru/simpletool/",
         "uk": "https://blagotech.uk/ua/simpletool/"}
# Only these addresses are opened from the answer: a page that went wrong cannot send the user anywhere else
TRUSTED = ("https://github.com/danilablagorodniy37/SimpleTool/", "https://blagotech.uk/")
TIMEOUT = 15
MAX_ANSWER = 64 * 1024
CHECKSUM = ".sha256"  # the release workflow publishes SimpleTool.exe.sha256 next to the exe


class CheckFailed(Exception):
    """The newest version could not be found out: no connection, the website is down, a strange answer."""


def parse_version(text):
    """ "0.6.1" -> (0, 6, 1); None if the text is not a version number."""
    if not isinstance(text, str) or not re.fullmatch(r"\d{1,4}(\.\d{1,4}){0,3}", text):
        return None
    numbers = [int(n) for n in text.split(".")]
    while len(numbers) > 1 and numbers[-1] == 0:  # 0.6 and 0.6.0 are the same version
        numbers.pop()
    return tuple(numbers)


def trusted(url):
    return url if isinstance(url, str) and url.startswith(TRUSTED) else None


def read_latest(current):
    """The website's answer as a dict. Raises CheckFailed."""
    request = urllib.request.Request(LATEST_URL, headers={"User-Agent": f"SimpleTool/{current}",
                                                          "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            body = response.read(MAX_ANSWER + 1)
    except urllib.error.HTTPError as exc:
        raise CheckFailed(f"blagotech.uk answered {exc.code}") from None
    except urllib.error.URLError as exc:
        raise CheckFailed(str(exc.reason)) from None
    except (http.client.HTTPException, OSError, ValueError) as exc:  # timeouts, a connection closed halfway
        raise CheckFailed(str(exc) or type(exc).__name__) from None
    if len(body) > MAX_ANSWER:
        raise CheckFailed("the answer is too long")
    try:
        data = json.loads(body.decode("utf-8"))
    except ValueError:
        raise CheckFailed("the answer is not JSON") from None
    if not isinstance(data, dict) or data.get("ok") is not True:
        raise CheckFailed("the website could not ask GitHub, try again later")
    return data


def published_checksum(url):
    """The SHA-256 published next to the exe at url, or None. The website passes on GitHub's own digest, but when
    GitHub limits the website's requests its answer has only the version, and without a checksum an update cannot
    install itself."""
    request = urllib.request.Request(url + CHECKSUM, headers={"User-Agent": "SimpleTool updater"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            text = response.read(200).decode("ascii", "replace")
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError):
        return None
    match = re.match(r"([0-9a-fA-F]{64})\s", text)
    return match.group(1) if match else None


def check(current):
    """{"version", "newer", "url", "page", "sha256", "size"}: the newest version, whether it is newer than current,
    the exe to download, the release notes, and the exe's checksum and size (each None if unknown).
    Raises CheckFailed."""
    data = read_latest(current)
    latest = parse_version(data.get("version"))
    if latest is None:
        raise CheckFailed("the answer has no version number")
    newer, url = latest > (parse_version(current) or (0,)), trusted(data.get("url"))
    sha256, size = data.get("sha256"), data.get("size")
    if not (isinstance(sha256, str) and re.fullmatch(r"[0-9a-fA-F]{64}", sha256)):
        sha256 = published_checksum(url) if newer and url else None
    if not (isinstance(size, int) and 0 < size < 1 << 31):
        size = None
    return {"version": data["version"], "newer": newer, "url": url,
            "page": trusted(data.get("page")), "sha256": sha256 and sha256.lower(), "size": size}
