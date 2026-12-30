"""Programs that are known to be dangerous or abandoned in the version installed, told without going online.

VULNERABLE is short on purpose: programs without an automatic update that many PCs have, with a hole that a file,
a page or an update can use. Each entry was checked in the US National Vulnerability Database (nvd.nist.gov) and,
for the ones used in attacks, in CISA's list of known exploited vulnerabilities, on 30 December 2026.
ENDED lists versions whose makers no longer fix them (endoflife.date and the makers' own pages, same day).
"""
import datetime
import re

# (program's name in the list of installed programs, first version without the hole, CVE, used in attacks)
VULNERABLE = [
    (re.compile(r"^WinRAR\b", re.IGNORECASE), (7, 13), "CVE-2025-8088", True),
    (re.compile(r"^Notepad\+\+", re.IGNORECASE), (8, 8, 9), "CVE-2025-15556", True),
    (re.compile(r"^7-Zip\b", re.IGNORECASE), (26, 2), "CVE-2026-14266", False),
    (re.compile(r"^Zoom( Workplace)?\b(?!.*(outlook|plugin|rooms))", re.IGNORECASE), (6, 3, 10), "CVE-2025-49457", False),
    (re.compile(r"^Docker Desktop$", re.IGNORECASE), (4, 44, 3), "CVE-2025-9074", False),
    (re.compile(r"^qBittorrent\b", re.IGNORECASE), (5, 0, 1), "CVE-2024-51774", False),
]

D = datetime.date
# (program's name; its group is the version line, last day of fixes by version line)
ENDED = [
    (re.compile(r"^Python (\d+\.\d+)\.\d+(?:\w+\d+)? \(\d+-bit\)$"),
     {"2.7": D(2020, 1, 1), "3.6": D(2021, 12, 23), "3.7": D(2023, 6, 27), "3.8": D(2024, 10, 7),
      "3.9": D(2025, 10, 31), "3.10": D(2026, 10, 1)}),
    (re.compile(r"^MySQL Server (\d+\.\d+)$"),
     {"5.6": D(2021, 2, 5), "5.7": D(2023, 10, 31), "8.0": D(2026, 4, 30)}),
    (re.compile(r"^PostgreSQL (\d+)\b"),
     {"11": D(2023, 11, 9), "12": D(2024, 11, 21), "13": D(2025, 11, 13), "14": D(2026, 11, 12)}),
    (re.compile(r"^Microsoft (?:Office|Visio|Project)\b.*\b(2010|2013|2016|2019|2021)\b"),
     {"2010": D(2020, 10, 13), "2013": D(2023, 4, 11), "2016": D(2025, 10, 14), "2019": D(2025, 10, 14),
      "2021": D(2026, 10, 13)}),
    (re.compile(r"^(Adobe Flash Player)\b"), {"Adobe Flash Player": D(2020, 12, 31)}),
    (re.compile(r"^(Microsoft Silverlight)$"), {"Microsoft Silverlight": D(2021, 10, 12)}),
    (re.compile(r"^(QuickTime) 7$"), {"QuickTime": D(2016, 1, 7)}),
]
# Node.js has the same name in every version: its version line is the first number of its version
NODE_ENDED = {14: D(2023, 4, 30), 16: D(2023, 9, 11), 17: D(2022, 6, 1), 18: D(2025, 4, 30), 19: D(2023, 6, 1),
              20: D(2026, 4, 30), 21: D(2024, 6, 1), 23: D(2025, 6, 1), 25: D(2026, 6, 1)}


def numbers(version):
    """(7, 1, 0) of "7.01.0 beta 2", () when there are none."""
    match = re.match(r"\s*v?\.?(\d+(?:\.\d+)*)", version or "", re.IGNORECASE)
    return tuple(int(part) for part in match.group(1).split(".")) if match else ()


def vulnerable(name, version):
    """(fixed version, CVE, used in attacks) when the installed version has a known hole, else None."""
    have = numbers(version)
    for pattern, fixed, cve, attacked in VULNERABLE:
        if have and pattern.search(name) and have < fixed:
            return ".".join(map(str, fixed)) if fixed != (26, 2) else "26.02", cve, attacked
    return None


def ended(name, version, today):
    """The last day of fixes of a version its maker has given up, or None while it is supported or not known."""
    if name == "Node.js" and numbers(version):
        day = NODE_ENDED.get(numbers(version)[0])
        return day if day and day < today else None
    for pattern, lines in ENDED:
        match = pattern.search(name)
        if match:
            day = lines.get(match.group(1))
            return day if day and day < today else None
    return None
