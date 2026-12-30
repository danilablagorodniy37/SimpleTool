"""What takes the space on a drive: a made-up drive in a temporary folder, and the texts of every known place."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

import i18n
import space
import space_page

MB, GB = 2 ** 20, 2 ** 30


class Scan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="simpletool-space-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def put(self, path, size):
        path = os.path.join(self.tmp, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(bytes(size))
        return path

    def scan(self, **kw):
        """Scans the temporary folder as if it were the root of a drive."""
        real = os.scandir
        with mock.patch.object(space, "drive_space", lambda drive: (100 * GB, 40 * GB)), \
                mock.patch.object(space.os, "scandir", lambda path: real(path if path != "T:\\" else self.tmp)):
            return space.scan("T:", **kw)

    def test_sizes_add_up(self):
        self.put("a/one.bin", 1000)
        self.put("a/b/two.bin", 500)
        self.put("project/node_modules/x/node_modules/y/index.js", 300)
        self.put("project/env/pyvenv.cfg", 20)
        self.put("project/env/Lib/big.py", 80)
        calls = []
        with mock.patch.object(space, "largest_folders", lambda root, sizes, parents, places: dict(sizes)), \
                mock.patch.object(space, "LARGE_FILE", 400):
            report = self.scan(report=lambda files, taken: calls.append((files, taken)))
        sizes = report.folders
        self.assertEqual(sizes["T:\\"], 1900)
        self.assertEqual(sizes[os.path.join(self.tmp, "a")], 1500)
        self.assertEqual((report.files, report.total, report.free, report.unread), (5, 100 * GB, 40 * GB, 0))
        # A node_modules inside another one is counted once
        self.assertEqual(report.projects, {"node_modules": (300, 1), "venv": (100, 1)})
        self.assertEqual([os.path.basename(path) for path, size in report.large], ["one.bin", "two.bin"])

    def test_links_are_not_followed(self):
        self.put("real/file.bin", 700)
        link = os.path.join(self.tmp, "link")
        try:
            import _winapi
            _winapi.CreateJunction(os.path.join(self.tmp, "real"), link)
        except (ImportError, OSError) as exc:
            self.skipTest(str(exc))
        with mock.patch.object(space, "largest_folders", lambda root, sizes, parents, places: dict(sizes)):
            report = self.scan()
        self.assertEqual((report.files, report.folders["T:\\"]), (1, 700))

    def test_stopping(self):
        for i in range(5):
            self.put(f"f{i}/x.bin", 10)
        with mock.patch.object(space.time, "monotonic", mock.Mock(side_effect=range(100))):
            report = self.scan(stop=lambda: True)
        self.assertTrue(report.stopped)
        self.assertLess(report.files, 5)

    def test_drives_and_file_sizes(self):
        found = {drive: (total, free) for drive, total, free in space.drives()}
        total, free = found[os.environ["SystemDrive"].upper()]
        self.assertGreater(total, free)
        path = self.put("x.bin", 5000)
        self.assertEqual(space.size_on_drive(path, 5000), 5000)
        self.assertEqual(space.size_on_drive(path + "-gone", 77), 77, "a file that cannot be asked keeps its size")


class Folders(unittest.TestCase):
    def largest(self, sizes, places=()):
        """[(path without the drive, size)]. sizes: {path without the drive: own size of its files}; the folders
        above are filled in."""
        root = "T:\\"
        sizes = {root + path: size for path, size in sizes.items()}
        full, parents = {root: 0}, {root: None}
        for path in sizes:
            while path not in parents:
                parents[path], full[path] = os.path.dirname(path), 0
                path = parents[path]
        for path, size in sizes.items():
            while path is not None:
                full[path] += size
                path = parents[path]
        return [(path[len(root):], size) for path, size in space.largest_folders(root, full, parents, list(places))]

    def test_shelves_are_opened_and_programs_are_not(self):
        found = self.largest({r"Users\A\AppData\Local\Big\cache\deep": 9 * GB, r"Users\A\Documents\Film": 4 * GB,
                              r"Program Files\Tool\bin": 3 * GB, r"Program Files\Tiny": 5 * MB,
                              r"Games\One": 6 * GB, r"Games\Two": 5 * GB})
        self.assertEqual(found, [(r"Users\A\AppData\Local\Big", 9 * GB), (r"Games\One", 6 * GB),
                                 (r"Games\Two", 5 * GB), (r"Users\A\Documents\Film", 4 * GB),
                                 (r"Program Files\Tool", 3 * GB)])

    def test_known_places_are_taken_off(self):
        place = space.Place("docker", "yours", 20 * GB, ["T:\\" + r"Data\Docker"], None)
        found = self.largest({r"Data\Docker": 20 * GB, r"Data\Else": 2 * GB}, [place])
        self.assertEqual(sum(size for path, size in found), 2 * GB)
        self.assertNotIn(r"Data\Docker", [path for path, size in found])

    def test_known_places(self):
        with tempfile.TemporaryDirectory(prefix="simpletool-space-test-") as tmp:
            drive = os.path.splitdrive(tmp)[0]
            inner = os.path.join(tmp, "npm-cache")
            os.makedirs(inner)
            with mock.patch.dict(os.environ, LOCALAPPDATA=tmp), \
                    mock.patch.object(space, "PLACES", [p for p in space.PLACES if p[0] in ("npm", "pip")]):
                self.assertEqual(space.known_places(drive, {inner: 10 * MB}), [], "too small to name")
                place, = space.known_places(drive, {inner: 3 * GB})
                self.assertEqual((place.key, place.size, place.paths), ("npm", 3 * GB, [inner]))
                self.assertEqual(space.known_places("Q:", {inner: 3 * GB}), [])

    def test_windows_is_counted_without_its_hard_links(self):
        windows = os.environ["SystemRoot"]
        sizes = {windows: 30 * GB, windows + r"\WinSxS": 12 * GB, windows + r"\Installer": 3 * GB}
        installer = space.Place("installer", "windows", 3 * GB, [windows + r"\Installer"], None)
        self.assertEqual(space.windows_place(sizes, {}, [installer]).size, 15 * GB)
        self.assertIsNone(space.windows_place({"T:\\": 5}, {}, []))


class Texts(unittest.TestCase):
    def test_every_place_is_explained(self):
        keys = {place[0] for place in space.PLACES} | {"windows", "node_modules", "venv"}
        self.assertEqual(len(space.PLACES), len({place[0] for place in space.PLACES}))
        for lang, texts in i18n.TEXTS.items():
            self.assertEqual(set(texts["space"]), keys, lang)
            for key in keys:
                name, about = texts["space"][key]
                self.assertTrue(name and len(about) > 40, (lang, key))
            for key in ("node_modules", "venv"):
                self.assertIn("{n}", texts["space"][key][1])
            for kind in space.KINDS + ("folders", "files"):
                self.assertIn("space_sec_" + kind, texts["ui"])
            for tool in space_page.TOOLS.values():
                self.assertIn("space_tool_" + tool, texts["ui"])

    def test_ways_to_free_a_place(self):
        for key, kind, paths, how in space.PLACES:
            self.assertIn(kind, space.KINDS, key)
            self.assertTrue(paths, key)
            if how:
                self.assertIn(how[0], ("open", "command"), key)
                if how[0] == "open":
                    self.assertIn(how[1], space_page.TOOLS, key)

    def test_the_module_cannot_delete(self):
        for module in (space, space_page):
            with open(module.__file__, encoding="utf-8") as f:
                self.assertNotRegex(f.read(), r"os\.(remove|unlink|rmdir|rename|replace)|rmtree|DeleteFile|subprocess")


if __name__ == "__main__":
    unittest.main()
