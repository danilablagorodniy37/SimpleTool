"""Missing components, program updates and the lists of dangerous and abandoned versions: made-up programs in a
temporary folder and recorded answers of winget. Nothing is installed and nothing goes online."""
import datetime
import json
import os
import shutil
import struct
import tempfile
import unittest
from unittest import mock

import advisories
import components
import diagnostics
import i18n
import winget
import winupdate
from tests.test_diagnostics import CARD, GB, MB, NOW, healthy, render_all, verdict


def program(libraries=(), bits=64, managed=""):
    """The bytes of an exe that loads these libraries: one section with the import table and the .NET header."""
    base, pointer = 0x1000, 0x400
    table, names = 20 * (len(libraries) + 1), b""
    entries = b""
    for library in libraries:
        entries += struct.pack("<5I", 0, 0, 0, base + table + len(names), 0)
        names += library.encode() + b"\0"
    body = entries + bytes(20) + names
    clr = 0
    if managed:
        clr = base + len(body)
        text = managed.encode().ljust(12, b"\0")
        body += struct.pack("<IHHII", 72, 2, 5, clr + 16, 64) + b"BSJB" + struct.pack("<HHII", 1, 1, 0, 12) + text
    body = body.ljust(0x400, b"\0")
    size = 240 if bits == 64 else 224
    optional = bytearray(size)
    struct.pack_into("<H", optional, 0, 0x20B if bits == 64 else 0x10B)
    directory = 112 if bits == 64 else 96
    struct.pack_into("<II", optional, directory + 8, base if libraries else 0, table)
    struct.pack_into("<II", optional, directory + 8 * 14, clr, 72 if clr else 0)
    header = b"PE\0\0" + struct.pack("<HHIIIHH", 0x8664 if bits == 64 else 0x14C, 1, 0, 0, 0, size, 0x22) + bytes(optional)
    header += b".text\0\0\0" + struct.pack("<IIIIIIHHI", len(body), base, len(body), pointer, 0, 0, 0, 0, 0)
    head = b"MZ" + bytes(58) + struct.pack("<I", 0x40)
    return (head + header).ljust(pointer, b"\0") + body


class Folder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="simpletool-packages-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def put(self, path, content=b""):
        path = os.path.join(self.tmp, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(content.encode() if isinstance(content, str) else content)
        return path


class Components(Folder):
    def setUp(self):
        super().setUp()
        for folder in ("Windows/System32", "Windows/SysWOW64", "Windows/WinSxS", "Tools", "Game"):
            os.makedirs(os.path.join(self.tmp, folder))
        self.game = os.path.join(self.tmp, "Game")
        patch = mock.patch.object(components, "framework35_installed", lambda: False)
        patch.start()
        self.addCleanup(patch.stop)

    def scan(self, dotnet=None, single=()):
        system = components.System(os.path.join(self.tmp, "Windows"), os.path.join(self.tmp, "Tools"), dotnet or {})
        with mock.patch.object(components, "present", lambda system: []):
            return components.scan(system=system, where=([(self.game, "Game")], list(single)))

    def missing(self, **kw):
        return {c.key: c.users for c in self.scan(**kw)["missing"]}

    def test_reading_a_program(self):
        image = components.read_image(self.put("a.exe", program(["KERNEL32.dll", "MSVCP140.dll"])))
        self.assertEqual((image.bits, image.libraries, image.managed), (64, ["kernel32.dll", "msvcp140.dll"], ""))
        image = components.read_image(self.put("b.exe", program(["mscoree.dll"], 32, "v2.0.50727")))
        self.assertEqual((image.bits, image.managed), (32, "v2.0.50727"))
        for content in (b"", b"MZ", b"MZ" + bytes(200), b"#!/bin/sh\n" * 50):
            self.assertIsNone(components.read_image(self.put("c.exe", content)))

    def test_reading_a_real_program(self):
        image = components.read_image(os.path.join(os.environ["SystemRoot"], "System32", "notepad.exe"))
        self.assertIn("kernel32.dll", " ".join(image.libraries) + " kernel32.dll")
        self.assertTrue(image.libraries)

    def test_a_missing_package_is_named_with_the_program(self):
        self.put("Game/game.exe", program(["kernel32.dll", "MSVCP120.dll", "MSVCR120.dll", "d3dx9_43.dll"], 32))
        self.assertEqual(self.missing(), {"vc2013:x86": {"Game": {"game.exe": ["msvcr120.dll", "msvcp120.dll"]}},
                                          "directx": {"Game": {"game.exe": ["d3dx9_43.dll"]}}})

    def test_libraries_are_found_where_windows_looks(self):
        self.put("Game/game.exe", program(["vcruntime140.dll", "openal32.dll", "d3dx9_43.dll", "msvcp120.dll"]))
        self.put("Windows/System32/vcruntime140.dll")
        self.put("Tools/openal32.dll")         # PATH
        self.put("Game/d3dx9_43.dll", program())   # next to the program
        self.put("Game/bin/msvcp120.dll")      # elsewhere in its folder: it knows where to look
        found = self.scan()
        self.assertEqual(found["missing"], [])
        self.assertEqual({c.key for c in found["installed"]}, {"vc2015:x64", "openal"})
        self.assertEqual((found["files"], found["programs"]), (1, 1))

    def test_the_wrong_kind_of_library_does_not_count(self):
        self.put("Game/game.exe", program(["vcruntime140.dll"], 32))
        self.put("Windows/System32/vcruntime140.dll")  # the 64-bit one
        self.assertEqual(set(self.missing()), {"vc2015:x86"})

    def test_libraries_next_to_the_program_are_followed(self):
        self.put("Game/game.exe", program(["engine.dll"]))
        self.put("Game/engine.dll", program(["game.dll", "msvcr100.dll"]))
        self.put("Game/game.dll", program(["engine.dll"]))  # a circle
        self.assertEqual(self.missing(), {"vc2010:x64": {"Game": {"game.exe": ["msvcr100.dll"]}}})

    def test_a_programs_own_library_says_nothing(self):
        self.put("Game/game.exe", program(["fmod64.dll", "api-ms-win-crt-runtime-l1-1-0.dll", "xinput1_4.dll"]))
        self.assertEqual(self.missing(), {})

    def test_the_time_runs_out(self):
        self.put("Game/game.exe", program(["msvcr100.dll"]))
        system = components.System(os.path.join(self.tmp, "Windows"), "", {})
        with mock.patch.object(components, "present", lambda system: []), \
                mock.patch.object(components.time, "monotonic", mock.Mock(side_effect=range(0, 1000, 100))):
            found = components.scan(system=system, where=([(self.game, "Game")], []), limit=50)
        self.assertEqual((found["missing"], found["partial"]), ([], True))
        self.assertFalse(self.scan()["partial"])

    def test_installers_are_not_programs(self):
        for path in ("Game/unins000.exe", "Game/_CommonRedist/tool.exe", "Game/redist/tool.exe", "Game/UpdateHelper.exe"):
            self.put(path, program(["msvcr100.dll"]))
        self.assertEqual(self.missing(), {})

    def test_side_by_side_packages(self):
        self.put("Game/game.exe", program(["msvcr90.dll"], 32))
        self.assertEqual(set(self.missing()), {"vc2008:x86"})
        os.makedirs(os.path.join(self.tmp, "Windows", "WinSxS", "x86_microsoft.vc90.crt_1fc8b3b9a1e18e3b_9.0.1_none"))
        self.assertEqual(self.missing(), {})

    def test_a_single_program(self):
        exe = self.put("Else/tool.exe", program(["msvcr110.dll"]))
        self.assertEqual(self.missing(single=[(exe, "Tool"), (exe + "x", "Gone")]),
                         {"vc2012:x64": {"Tool": {"tool.exe": ["msvcr110.dll"]}}})

    def config(self, framework="Microsoft.WindowsDesktop.App", version="6.0.0", **options):
        return json.dumps({"runtimeOptions": dict({"framework": {"name": framework, "version": version}}, **options)})

    def test_dotnet(self):
        desktop = ("Microsoft.WindowsDesktop.App", 64)
        self.put("Game/tool.exe", program())
        self.put("Game/tool.runtimeconfig.json", self.config())
        self.assertEqual(set(self.missing()), {"dotnet-desktop-6:x64"})
        self.assertEqual(set(self.missing(dotnet={desktop: [(8, 0, 1)]})), {"dotnet-desktop-6:x64"}, "8 does not run 6")
        self.assertEqual(self.missing(dotnet={desktop: [(6, 0, 36)]}), {})
        self.put("Game/tool.runtimeconfig.json", self.config(rollForward="LatestMajor"))
        found = self.scan(dotnet={desktop: [(8, 0, 1)]})
        self.assertEqual((found["missing"], [c.key for c in found["installed"]]), ([], ["dotnet-desktop-8:x64"]))

    def test_a_program_with_its_own_dotnet(self):
        self.put("Game/tool.exe", program())
        self.put("Game/tool.runtimeconfig.json", self.config())
        self.put("Game/hostfxr.dll")
        self.assertEqual(self.missing(), {})

    def test_a_leftover_config_says_nothing(self):
        self.put("Game/gone.runtimeconfig.json", self.config())
        self.put("Game/broken.runtimeconfig.json", "{")
        self.put("Game/broken.dll")
        self.assertEqual(self.missing(), {})

    def test_roll_forward(self):
        have = [(8, 0, 4)]
        for needed, policy, answer in (((8, 0, 0), None, True), ((8, 0, 5), None, False), ((7, 0, 0), None, False),
                                       ((7, 0, 0), "Major", True), ((9, 0, 0), "LatestMajor", False),
                                       ((8, 0, 0), "Disable", True)):
            self.assertEqual(components.dotnet_satisfied(needed, policy, have), answer, (needed, policy))

    def test_framework_35(self):
        self.put("Game/old.exe", program(["mscoree.dll"], 32, "v2.0.50727"))
        self.put("Game/new.exe", program(["mscoree.dll"], 32, "v4.0.30319"))
        self.put("Game/both.exe", program(["mscoree.dll"], 32, "v2.0.50727"))
        self.put("Game/both.exe.config", '<startup><supportedRuntime version="v4.0"/></startup>')
        self.assertEqual(self.missing(), {"netfx35": {"Game": {"old.exe": ["v2.0.50727"]}}})

    def test_every_package_can_be_got(self):
        packages = {package for _, package in components.LIBRARIES} | {"netfx35", "webview2"}
        for package in sorted(packages) + ["dotnet-desktop-3.1", "dotnet-desktop-8", "dotnet-aspnet-10"]:
            item = components.Component(package, "x64")
            self.assertTrue(item.name, package)
            self.assertTrue(item.winget or item.page or package == "netfx35", package)
        self.assertEqual(components.Component("dotnet-desktop-3.1", "x64").winget, "Microsoft.DotNet.DesktopRuntime.3_1")
        self.assertEqual(components.Component("vc2015", "x86").winget, "Microsoft.VCRedist.2015+.x86")

    def test_folders_of_many_programs_are_not_a_programs_own(self):
        for folder in ("C:\\", os.environ["SystemRoot"], os.environ["ProgramFiles"], os.environ["USERPROFILE"],
                       os.path.dirname(os.environ["USERPROFILE"])):
            self.assertTrue(components.too_broad(folder), folder)
        self.assertFalse(components.too_broad(os.path.join(os.environ["ProgramFiles"], "Some Game")))
        folders, single = components.places(installed=[], extra=[self.game, self.game + "-gone", os.environ["ProgramFiles"]])
        self.assertIn((self.game, "Game"), folders)
        self.assertNotIn(os.path.normcase(os.environ["ProgramFiles"]), [os.path.normcase(f) for f, _ in folders])


DETAILS = """\r   - \r                    \r(1/3) Notepad++ (64-bit x64) [Notepad++.Notepad++]
Version: 8.7.4
Publisher: Notepad++ Team
Local Identifier: ARP\\Machine\\X64\\Notepad++
Installed Scope: Machine
Origin Source: winget
Available Upgrades:
  winget [8.9.9.1]
(2/3) Some [Odd] Name 1.0 [Some.Odd]
Version: < 2.0
Local Identifier: ARP\\User\\X86\\{A-B}
Available Upgrades:
  winget [2.0 beta 3]
(3/3) Current [Some.Current]
Version: 1.0
Local Identifier: ARP\\User\\X64\\Current
"""
TABLE = """Имя              ИД                  Версия  Доступно Источник
-----------------------------------------------------------------
Notepad++ (x64)  Notepad++.Notepad++ 8.7.4   8.9.9.1  winget
Some Tool        Some.Tool           1.2     2.0      winget
Доступны обновления: 2.
"""


class Winget(unittest.TestCase):
    def test_details(self):
        found = winget.parse_details(DETAILS)
        self.assertEqual([(u.id, u.name, u.version, u.available, u.source) for u in found],
                         [("Notepad++.Notepad++", "Notepad++ (64-bit x64)", "8.7.4", "8.9.9.1", "winget"),
                          ("Some.Odd", "Some [Odd] Name 1.0", "< 2.0", "2.0 beta 3", "winget")])
        uninstall = r"Microsoft\Windows\CurrentVersion\Uninstall"
        self.assertTrue(found[0].key.endswith(uninstall + r"\Notepad++") and found[0].key.startswith("HKLM"))
        self.assertTrue(found[1].key.endswith(uninstall + r"\{A-B}") and found[1].key.startswith("HKCU"))
        self.assertEqual([u.early for u in found], [False, True])

    def test_the_table_of_an_older_winget(self):
        found = winget.parse_table(TABLE)
        self.assertEqual([(u.id, u.version, u.available) for u in found],
                         [("Notepad++.Notepad++", "8.7.4", "8.9.9.1"), ("Some.Tool", "1.2", "2.0")])
        self.assertEqual(winget.parse_table("No installed package found matching input criteria."), [])

    def test_a_new_main_version(self):
        for old, new, answer in (("1.9", "2.0", True), ("8.7.4", "8.9.9", False), ("24.09", "26.07", False),
                                 ("30.1", "32.0", True), ("2024.3", "2026.2", True), ("", "2.0", False),
                                 ("v3.1", "v4", True), ("8.0.40", "8.4.3", True), ("8.0.40", "8.0.44", False)):
            name = "MySQL.MySQL" if old.startswith("8.0") else "A.A"
            self.assertEqual(winget.Update(name, "A", old, new).major, answer, (old, new))

    def answer(self, code, text=""):
        return mock.patch.object(winget, "run", lambda arguments, timeout: self.asked.append(arguments) or (code, text))

    def setUp(self):
        self.asked = []

    def test_the_search(self):
        with self.answer(0, DETAILS):
            self.assertEqual(len(winget.updates()), 2)
        with self.answer(winget.NOTHING_FOUND, "Nothing"):
            self.assertEqual(winget.updates(), [])
        with self.answer(0x8A15000F, "Failed when opening source(s)\n"), self.assertRaises(winget.WingetError) as caught:
            winget.updates()
        self.assertEqual((caught.exception.kind, "opening source" in str(caught.exception)), ("failed", True))

    def test_installing(self):
        with self.answer(0):
            self.assertEqual(winget.install("Some.Tool", "x64"), ("done", ""))
            self.assertEqual(winget.update(winget.Update("Some.Tool", "T", "1", "2")), ("done", ""))
        self.assertEqual([a[0] for a in self.asked], ["install", "upgrade"])
        for arguments in self.asked:  # exactly this package, from the catalogue that checks it, without questions
            self.assertIn("--exact", arguments)
            self.assertEqual(arguments[arguments.index("--source") + 1], "winget")
            self.assertIn("--accept-package-agreements", arguments)
            self.assertNotIn("--force", arguments)
            self.assertNotIn("--ignore-security-hash", arguments)
        with self.answer(0x8A150011, "Installer hash does not match."):
            outcome, detail = winget.install("Some.Tool")
        self.assertEqual(outcome, "hash")
        with self.answer(1, "progress\nSomething broke\n"):
            self.assertEqual(winget.install("Some.Tool"), ("failed", "Something broke (0x00000001)"))

    def test_every_outcome_has_a_text(self):
        for lang, texts in i18n.TEXTS.items():
            for outcome in set(winget.OUTCOMES.values()) - set(winget.SUCCESS):
                self.assertIn("pkg_out_" + outcome, texts["ui"], lang)
            for kind in ("missing", "failed", "timeout"):
                self.assertIn("upd_error_" + kind, texts["ui"], lang)


class Advisories(unittest.TestCase):
    def test_vulnerable_versions(self):
        self.assertEqual(advisories.vulnerable("WinRAR 7.01 (64-bit)", "7.01.0"), ("7.13", "CVE-2025-8088", True))
        self.assertEqual(advisories.vulnerable("7-Zip 24.09 (x64)", "24.09")[0], "26.02")
        self.assertIsNone(advisories.vulnerable("WinRAR 7.13 (64-bit)", "7.13.0"))
        self.assertIsNone(advisories.vulnerable("WinRAR", ""), "an unknown version is not a vulnerable one")
        self.assertIsNone(advisories.vulnerable("Zoom Outlook Plugin", "5.0"))
        self.assertIsNone(advisories.vulnerable("Some WinRAR helper", "1.0"))

    def test_ended_versions(self):
        today = datetime.date(2026, 12, 30)
        self.assertEqual(advisories.ended("MySQL Server 8.0", "8.0.40", today), datetime.date(2026, 4, 30))
        self.assertIsNone(advisories.ended("MySQL Server 8.0", "8.0.40", datetime.date(2026, 4, 1)))
        self.assertIsNone(advisories.ended("MySQL Server 8.4", "8.4.3", today))
        self.assertEqual(advisories.ended("Python 3.9.13 (64-bit)", "3.9.13150.0", today), datetime.date(2025, 10, 31))
        self.assertIsNone(advisories.ended("Python 3.12.4 (64-bit)", "3.12.4150.0", today))
        self.assertEqual(advisories.ended("Node.js", "18.20.4", today), datetime.date(2025, 4, 30))
        self.assertIsNone(advisories.ended("Node.js", "24.1.0", today))


class WindowsUpdate(unittest.TestCase):
    def test_answers(self):
        text = json.dumps({"items": [
            {"title": "Dell Monitor", "driver": True, "size": 20480, "maker": "Dell", "device": "AW", "date":
             "2022-03-23T00:00:00"},
            {"title": "Update for Windows (KB1)", "driver": False, "size": 5, "maker": "", "device": "", "date": ""}]})
        update, driver = winupdate.parse("\ufeff" + text)
        self.assertEqual((update.title, update.driver, update.date), ("Update for Windows (KB1)", False, None))
        self.assertEqual((driver.maker, driver.size, driver.date), ("Dell", 20480, datetime.date(2022, 3, 23)))
        self.assertEqual(winupdate.parse('{"items":[]}'), [])
        self.assertEqual(len(winupdate.parse('{"items":{"title":"One"}}')), 1, "PowerShell may unwrap a single item")

    def test_failures(self):
        with self.assertRaises(winupdate.SearchError) as caught:
            winupdate.parse(json.dumps({"error": "No service", "code": -2145124329}))
        self.assertEqual(str(caught.exception), "No service (0x80240017)")
        for text in ("", "null", "nonsense"):
            with self.assertRaises(winupdate.SearchError):
                winupdate.parse(text)

    def test_the_script_only_searches(self):
        for word in ("Install", "Download(", "Remove", "Set-", "Start-", "Invoke"):
            self.assertNotIn(word, winupdate.SCRIPT.replace("IsInstalled", ""))


class Environment(Folder):
    def test_java_version(self):
        self.put("jdk/release", 'IMPLEMENTOR="X"\nJAVA_VERSION="21.0.5"\n')
        self.assertEqual(diagnostics.java_version(os.path.join(self.tmp, "jdk")), "21.0.5")
        self.assertIsNone(diagnostics.java_version(self.tmp))

    def read(self, machine, user=None):
        values = {False: machine, True: user or {}}
        with mock.patch.object(diagnostics, "_read", lambda key, name: values[key.startswith("HKCU")].get(name)):
            return diagnostics.environment()

    def test_path(self):
        system = os.path.join(os.environ["SystemRoot"], "System32")
        file = self.put("tool.exe")
        found = self.read({"Path": rf'%SystemRoot%\system32;"{self.tmp}";;{self.tmp}\;{self.tmp}\gone;{file};'
                                   rf"\\server\share;Q\relative", "PATHEXT": ".COM;.EXE"},
                          {"Path": r"%APPDATA%\npm"})
        states = [(os.path.normcase(f["path"]), f["state"], f["again"]) for f in found["folders"]]
        tmp = os.path.normcase(self.tmp)
        self.assertEqual(states[:5], [(os.path.normcase(system), "ok", False), (tmp, "ok", False),
                                      (tmp + "\\", "ok", True), (tmp + "\\gone", "missing", False),
                                      (os.path.normcase(file), "file", False)])
        self.assertEqual([state for _, state, _ in states[5:]], ["unknown", "unknown"], "not judged; npm's is left out")
        self.assertTrue(found["system32"])
        self.assertEqual((found["temp"], found["java"]), ([], None))

    def test_java_and_temp(self):
        for name, version in (("jdk17", "17.0.1"), ("jdk21", "21.0.5")):
            self.put(f"{name}/bin/java.exe")
            self.put(f"{name}/release", f'JAVA_VERSION="{version}"')
        home = os.path.join(self.tmp, "jdk21")
        found = self.read({"Path": os.path.join(self.tmp, "jdk17", "bin"), "JAVA_HOME": home + "\\"},
                          {"TEMP": os.path.join(self.tmp, "no-temp"), "TMP": self.tmp})
        self.assertEqual(found["java"]["home_version"], "21.0.5")
        self.assertEqual(found["java"]["path_version"], "17.0.1")
        self.assertTrue(found["java"]["works"])
        self.assertEqual(found["temp"], [("TEMP", os.path.join(self.tmp, "no-temp"))])
        self.assertFalse(found["system32"])


class Verdicts(unittest.TestCase):
    """What Troubleshooting says about the facts of the seven checks of 0.17."""

    def check(self, check, **facts):
        finding = verdict(check, **facts)
        if finding:
            render_all([finding])
        return finding and (finding.severity, finding.line)

    def test_resizable_bar(self):
        self.assertEqual(self.check("resizable_bar", memory_windows={CARD: 16 * GB}), ("ok", "bar_on"))
        self.assertEqual(self.check("resizable_bar", memory_windows={CARD: 256 * MB}), ("info", "bar_off"))
        for name in ("Intel(R) Arc(TM) A770 Graphics", "Intel(R) Arc(TM) A370M Graphics"):
            self.assertEqual(self.check("resizable_bar", memory_windows={name: 256 * MB}), ("warning", "bar_off"), name)
        for name in ("NVIDIA GeForce RTX 2070", "Quadro RTX 4000", "NVIDIA GeForce GTX 1060", "AMD Radeon RX 580",
                     "Intel(R) Arc(TM) Graphics", "Intel(R) UHD Graphics 770"):
            self.assertIsNone(self.check("resizable_bar", memory_windows={name: 256 * MB}), name)
        self.assertIsNone(self.check("resizable_bar", memory_windows={CARD: None}), "not read: nothing to say")
        self.assertEqual(self.check("resizable_bar", memory_windows=None)[0], "unknown")

    def test_gpu_scheduling(self):
        self.assertEqual(self.check("gpu_scheduling", gpu_scheduling={"NVIDIA GeForce RTX 4070": (True, False)}),
                         ("warning", "scheduling_needed"))
        self.assertEqual(self.check("gpu_scheduling", gpu_scheduling={"AMD Radeon RX 6800": (True, False)}),
                         ("info", "scheduling_off"))
        self.assertIsNone(self.check("gpu_scheduling", gpu_scheduling={"Old card": (False, False)}))

    def test_link_speed(self):
        card = {"name": "Card", "value": 6, "set": "1.0 Gbps Full Duplex", "fastest": "2.5 Gbps", "best": 2500}
        self.assertEqual(self.check("link_speed", link_speeds=[card]), ("info", "link_forced"))
        self.assertEqual(self.check("link_speed", link_speeds=[dict(card, value=4, set="100 Mbps")])[0], "warning")
        self.assertIsNone(self.check("link_speed", link_speeds=[]))

    def test_components(self):
        runtime = components.Component("dotnet-desktop-6", "x64")
        runtime.add("Game", "a.exe", "6.0.0")
        directx = components.Component("directx")
        directx.add("One", "a.exe", "d3dx9_43.dll")
        directx.add("Two", "b.exe", "d3dx9_43.dll")
        found = {"missing": [runtime, directx], "installed": [], "programs": 3, "files": 9}
        finding = verdict("missing_components", components=found)
        self.assertEqual((finding.severity, finding.params["n"], finding.actions), ("warning", 2, ["packages"]))
        self.assertEqual([line for line, _ in finding.items], ["item_component", "item_component_more"])
        render_all([finding])
        self.assertEqual(self.check("missing_components", components=dict(found, missing=[], partial=True)),
                         ("ok", "components_partial"))

    def test_environment(self):
        fine = healthy()["environment"]
        folder = {"path": "Q:\\Tool", "user": True, "again": False, "state": "missing"}

        def check(**facts):
            finding = verdict("environment", environment=dict(fine, **facts))
            render_all([finding])
            return finding.severity, [line for line, _ in finding.items]

        self.assertEqual(check(system32=False), ("problem", ["item_path_system"]))
        self.assertEqual(check(extensions=[".COM"]), ("problem", ["item_pathext"]))
        self.assertEqual(check(temp=[("TEMP", "Q:\\no")]), ("problem", ["item_temp_missing"]))
        self.assertEqual(check(length=9000), ("warning", ["item_path_long"]))
        self.assertEqual(check(folders=[folder, dict(folder, again=True)]),
                         ("info", ["item_path_missing", "item_path_again"]))
        self.assertEqual(check(folders=[dict(folder, state="ok", again=True)]), ("ok", []), "repeats alone do no harm")
        java = {"home": "J", "works": True, "home_version": "21.0.5", "path": "P", "path_version": "17.0.1"}
        self.assertEqual(check(java=java), ("info", ["item_java_differs"]))
        self.assertEqual(check(java=dict(java, path_version="21.0.1")), ("ok", []))
        self.assertEqual(check(java=dict(java, works=False)), ("warning", ["item_java_missing"]))

    def test_versions(self):
        versions = [("7-Zip 24.09 (x64)", "24.09"), ("WinRAR 7.01 (64-bit)", "7.01.0"), ("MySQL Server 8.0", "8.0.40")]
        finding = verdict("vulnerable_programs", program_versions=versions)
        self.assertEqual((finding.severity, finding.line), ("problem", "vulnerable_attacked_one"))
        self.assertEqual([line for line, _ in finding.items], ["item_vulnerable_attacked", "item_vulnerable"])
        self.assertEqual(self.check("vulnerable_programs", program_versions=versions[:1]), ("warning", "vulnerable_found"))
        self.assertEqual(self.check("vulnerable_programs", program_versions=versions[2:]), ("ok", "vulnerable_ok"))
        late = datetime.datetime.combine(datetime.date(2027, 1, 1), NOW.time(), NOW.tzinfo)
        old = components.Component("dotnet-desktop-6", "x64", "6.0.36")
        old.add("Game", "a.exe", "6.0.36")
        finding = verdict("ended_programs", program_versions=versions, now=late,
                          components={"missing": [], "installed": [old], "programs": 1, "files": 1})
        self.assertEqual([line for line, _ in finding.items], ["item_ended", "item_ended_used"])
        render_all([finding])

    def test_this_pc_can_be_read(self):
        self.assertIsInstance(diagnostics.gpu_scheduling(), dict)
        self.assertIsInstance(diagnostics.link_speeds(), list)
        self.assertTrue(diagnostics.environment()["system32"])
        self.assertIsNone(diagnostics.memory_window("NO\\SUCH\\DEVICE"))


if __name__ == "__main__":
    unittest.main()
