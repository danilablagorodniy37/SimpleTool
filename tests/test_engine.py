"""The engine in edge cases: statuses, failures mid-apply, deletion boundaries, snapshots, output parsing."""
import datetime
import hashlib
import os
import subprocess
import tempfile
import unittest
import winreg
from unittest import mock

import engine
from engine import ABSENT, OwnedKey, Service, Task, Tweak, Unknown, Value
from tests.sandbox import Sandbox

ROOT = r"HKCU\Software\Probe"


class BrokenValue(Value):
    """A value whose write fails, as with insufficient rights."""

    def apply(self, lang):
        raise PermissionError(5, "Access is denied")


class UnreadableValue(Value):
    def snapshot(self, ctx):
        raise PermissionError(5, "Access is denied")

    def applied(self, ctx):
        raise PermissionError(5, "Access is denied")


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.sandbox = Sandbox().start()
        self.ctx = self.sandbox.ctx

    def tearDown(self):
        self.sandbox.stop()

    def test_status_matrix(self):
        on, off = Value(ROOT, "On", 1), Value(ROOT, "Off", 1)
        self.sandbox.seed_value(ROOT, "On", 1, winreg.REG_DWORD)
        self.assertEqual(engine.status(Tweak("a", "system", [on]), self.ctx), "applied")
        self.assertEqual(engine.status(Tweak("b", "system", [off]), self.ctx), "not_applied")
        self.assertEqual(engine.status(Tweak("c", "system", [on, off]), self.ctx), "partial")
        self.assertEqual(engine.status(Tweak("d", "system", [Task("Missing\\Task")]), self.ctx), "unavailable")
        self.assertEqual(engine.status(Tweak("e", "system", [on], requires=lambda: False), self.ctx), "unavailable")
        self.assertEqual(engine.status(Tweak("f", "system", [UnreadableValue(ROOT, "X", 1)]), self.ctx), "unknown")
        # An unknown part while another one is definitely not applied gives "not applied", not "unknown"
        self.assertEqual(engine.status(Tweak("g", "system", [off, UnreadableValue(ROOT, "X", 1)]), self.ctx),
                         "not_applied")

    def test_tasks_unknown_when_scheduler_unreadable(self):
        class NoTasks:
            tasks = None
        status, rows = engine.check(Tweak("t", "privacy", [Task("Microsoft\\Windows\\X")]), NoTasks())
        self.assertEqual(status, "unknown")
        self.assertEqual(rows[0][2], "tasks_unavailable")
        with self.assertRaises(Unknown):
            Task("A").applied(NoTasks())

    def test_failed_operation_does_not_stop_others(self):
        tweak = Tweak("x", "system", [Value(ROOT, "First", 1), BrokenValue(ROOT, "Broken", 1), Value(ROOT, "Last", 1)])
        errors = engine.apply(tweak, "en", self.ctx)
        self.assertEqual(len(errors), 1)
        self.assertIn("Access is denied", errors[0])
        self.assertEqual(engine.read_value(ROOT, "First")[0], 1)
        self.assertEqual(engine.read_value(ROOT, "Last")[0], 1)
        self.assertIn("x", engine.load_backup())  # revert works after a partial failure too
        self.assertEqual(engine.revert(tweak, self.ctx), [])
        self.assertIsNone(engine.read_value(ROOT, "First"))

    def test_value_without_snapshot_is_not_applied(self):
        """If the original value cannot be read, it must not be changed: it could not be put back."""
        tweak = Tweak("y", "system", [UnreadableValue(ROOT, "Secret", 1), Value(ROOT, "Other", 1)])
        errors = engine.apply(tweak, "en", self.ctx)
        self.assertEqual(len(errors), 1)
        self.assertIsNone(engine.read_value(ROOT, "Secret"))
        self.assertEqual(engine.read_value(ROOT, "Other")[0], 1)

    def test_revert_keeps_backup_when_it_fails(self):
        tweak = Tweak("z", "system", [Value(ROOT, "A", 1)])
        engine.apply(tweak, "en", self.ctx)
        with mock.patch.object(Value, "restore", side_effect=PermissionError(5, "denied")):
            self.assertTrue(engine.revert(tweak, self.ctx))
        self.assertIn("z", engine.load_backup())

    def test_existing_value_and_type_come_back(self):
        self.sandbox.seed_value(ROOT, "Text", "original", winreg.REG_EXPAND_SZ)
        self.sandbox.seed_value(ROOT, "Blob", b"\x00\x01\xff", winreg.REG_BINARY)
        tweak = Tweak("t", "system", [Value(ROOT, "Text", "new", winreg.REG_SZ), Value(ROOT, "Blob", 5)])
        engine.apply(tweak, "en", self.ctx)
        engine.revert(tweak, self.ctx)
        self.assertEqual(engine.read_value(ROOT, "Text"), ("original", winreg.REG_EXPAND_SZ))
        self.assertEqual(engine.read_value(ROOT, "Blob"), (b"\x00\x01\xff", winreg.REG_BINARY))

    def test_pruning_never_goes_above_classes_or_deletes_filled_keys(self):
        classes = r"HKCU\Software\Classes"
        self.sandbox.seed_value(classes + r"\exefile", "Keep", "user data", winreg.REG_SZ)
        key = OwnedKey(classes + r"\exefile\shell\SimpleTool.Test")
        key.apply("en")
        key.reset()
        self.assertTrue(engine.key_exists(classes + r"\exefile"), "a key with user data must stay")
        self.assertFalse(engine.key_exists(classes + r"\exefile\shell"), "the empty key SimpleTool created goes")
        lonely = OwnedKey(classes + r"\Nothing\shell\SimpleTool.Test")
        lonely.apply("en")
        lonely.reset()
        self.assertTrue(engine.key_exists(classes), "pruning stops at ...\\Classes")

    def test_pruning_ignores_keys_outside_classes(self):
        self.sandbox.seed_key(r"HKCU\Software\Empty\Parent")
        engine.prune_empty_parents(r"HKCU\Software\Empty\Parent\Child")
        self.assertTrue(engine.key_exists(r"HKCU\Software\Empty\Parent"))

    def test_snapshot_retention(self):
        tweak = Tweak("r", "system", [Value(ROOT, "A", 1)])
        engine.take_snapshot([tweak], self.ctx, "initial", {}, "test")
        engine.take_snapshot([tweak], self.ctx, "manual", {}, "test")
        for _ in range(engine.AUTO_SNAPSHOTS_KEPT + 5):
            engine.take_snapshot([tweak], self.ctx, "before_apply", {}, "test")
        kinds = [data["kind"] for _, data in engine.list_snapshots()]
        self.assertEqual(kinds.count("initial"), 1)
        self.assertEqual(kinds.count("manual"), 1)
        self.assertEqual(kinds.count("before_apply"), engine.AUTO_SNAPSHOTS_KEPT)

    def test_corrupt_files_do_not_break_loading(self):
        with open(os.path.join(engine.snapshots_dir(), "broken.json"), "w") as f:
            f.write("{not json")
        with open(engine.backup_path(), "w") as f:
            f.write("garbage")
        self.assertEqual(engine.list_snapshots(), [])
        self.assertEqual(engine.load_backup(), {})

    def test_a_backup_another_program_holds_is_not_taken_for_an_empty_one(self):
        """An antivirus reads backup.json for a moment: it is tried again, and never overwritten with an empty one."""
        engine.apply(Tweak("held", "system", [Value(ROOT, "Held", 1)]), "en", self.ctx)
        real, held = open, [2]

        def busy(path, *args, **kwargs):
            if path == engine.backup_path() and held[0]:
                held[0] -= 1
                raise PermissionError(13, "The process cannot access the file")
            return real(path, *args, **kwargs)

        with mock.patch.object(engine, "open", busy, create=True), mock.patch.object(engine, "FILE_WAIT", 0):
            self.assertIn("held", engine.load_backup())
            held[0] = 1000
            other = Tweak("other", "system", [Value(ROOT, "Other", 1)])
            with self.assertRaises(PermissionError):
                engine.apply(other, "en", self.ctx)
        self.assertIsNone(engine.read_value(ROOT, "Other"), "nothing is changed that could not be reverted")
        self.assertIn("held", engine.load_backup())

    def test_writing_waits_for_a_file_another_program_holds(self):
        path = os.path.join(self.sandbox.tmp, "x.json")
        engine.write_json(path, {"a": 1})
        real, held = os.replace, [2]

        def replace(source, target):
            if held[0]:
                held[0] -= 1
                raise PermissionError(5, "Access is denied")
            real(source, target)

        with mock.patch.object(engine.os, "replace", replace), mock.patch.object(engine, "FILE_WAIT", 0):
            engine.write_json(path, {"a": 2})
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read().split(), ["{", '"a":', "2", "}"])

    def test_task_restore_is_symmetric(self):
        self.sandbox.tasks["a\\b"] = True
        Task("A\\B").restore(True)
        self.assertFalse(self.sandbox.tasks["a\\b"])
        Task("A\\B").restore(False)
        self.assertTrue(self.sandbox.tasks["a\\b"])

    def test_cyrillic_shortcut_names(self):
        names = {"en": "Restart", "ru": "Перезагрузка", "uk": "Перезавантаження"}
        shortcut = engine.Shortcut(names, r"%SystemRoot%\System32\shutdown.exe", "/r /t 0", "")
        tweak = Tweak("s", "system", [shortcut])
        engine.apply(tweak, "uk", self.ctx)
        self.assertTrue(os.path.exists(os.path.join(self.sandbox.tmp, "Перезавантаження.lnk")))
        engine.revert(tweak, self.ctx)
        self.assertEqual(self.sandbox.state()["shortcuts"], [])

    def test_service_start_type_goes_through_the_service_manager(self):
        """The service manager applies a startup type at once; a registry value alone waits for a restart."""
        service = Service("dmwappushservice", 3)
        self.sandbox.seed_value(service.path, "Start", 3, winreg.REG_DWORD)
        tweak = Tweak("svc", "privacy", [service])
        self.assertEqual(engine.apply(tweak, "en", self.ctx), [])
        self.assertEqual(self.sandbox.start_types, [("dmwappushservice", 4)])
        self.assertEqual(engine.status(tweak, self.ctx), "applied")
        self.assertEqual(engine.revert(tweak, self.ctx), [])
        self.assertEqual(self.sandbox.start_types[-1], ("dmwappushservice", 3))
        self.assertEqual(engine.read_value(service.path, "Start")[0], 3)

    def test_service_registry_when_the_service_manager_refuses(self):
        self.sandbox.scm_refuses = True  # as for services Windows protects from configuration changes
        service = Service("WaaSMedicSvc", 3)
        self.sandbox.seed_value(service.path, "Start", 3, winreg.REG_DWORD)
        tweak = Tweak("svc", "privacy", [service])
        self.assertEqual(engine.apply(tweak, "en", self.ctx), [])
        self.assertEqual(self.sandbox.start_types, [])
        self.assertEqual(engine.read_value(service.path, "Start")[0], 4)
        engine.revert(tweak, self.ctx)
        self.assertEqual(engine.read_value(service.path, "Start")[0], 3)

    def test_absent_default_deletes_value(self):
        value = Value(ROOT, "Policy", 1)
        self.assertIs(value.default, ABSENT)
        value.apply("en")
        value.reset()
        self.assertIsNone(engine.read_value(ROOT, "Policy"))


PS7_MODULES = os.path.expandvars(r"%ProgramFiles%\PowerShell\7\Modules")


class PowerShellEnvironment(unittest.TestCase):
    @unittest.skipUnless(os.path.isdir(PS7_MODULES), "PowerShell 7 is not installed")
    def test_builtin_cmdlets_work_when_started_from_powershell_7(self):
        """Starting SimpleTool from PowerShell 7 leaves its PSModulePath: Windows PowerShell must not break."""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(b"simpletool")
        poisoned = PS7_MODULES + os.pathsep + os.environ.get("PSModulePath", "")
        try:
            with mock.patch.dict(os.environ, {"PSModulePath": poisoned}):
                out = engine.powershell(f"(Get-FileHash -Algorithm SHA256 -LiteralPath '{f.name}').Hash")
        finally:
            os.remove(f.name)
        self.assertEqual(out.strip().lower(), hashlib.sha256(b"simpletool").hexdigest())


class ParsingTests(unittest.TestCase):
    """Parsing PowerShell output without running PowerShell."""

    def run_tasks(self, stdout, code=0):
        result = subprocess.CompletedProcess([], code, stdout=stdout, stderr="")
        with mock.patch.object(engine.subprocess, "run", return_value=result):
            return engine.load_tasks()

    def test_load_tasks(self):
        out = "﻿\\Microsoft\\Windows\\Autochk\\Proxy|3\n\\NvTmRep_{X}|1\n\\Задача с именем|1\n"
        tasks = self.run_tasks(out)
        self.assertEqual(tasks, {"microsoft\\windows\\autochk\\proxy": False, "nvtmrep_{x}": True,
                                 "задача с именем": True})

    def test_load_tasks_failure(self):
        self.assertIsNone(self.run_tasks("", code=1))
        with mock.patch.object(engine.subprocess, "run", side_effect=OSError("powershell missing")):
            self.assertIsNone(engine.load_tasks())

    def test_restore_point_results(self):
        scripts = []

        def powershell(output):
            def run(script, timeout=None):
                scripts.append(script)
                if isinstance(output, Exception):
                    raise output
                return output
            return run

        with mock.patch.object(engine, "system_protection_on", return_value=True):
            with mock.patch.object(engine, "powershell", powershell("CREATED\r\n")):
                self.assertEqual(engine.create_restore_point(), (True, "", False))
            self.assertNotIn("Enable-ComputerRestore", scripts[-1])
            with mock.patch.object(engine, "powershell",
                                   powershell("NOT CREATED: A new restore point cannot be created")):
                self.assertEqual(engine.create_restore_point(), (False, "A new restore point cannot be created", False))
            with mock.patch.object(engine, "powershell", powershell(RuntimeError("System Restore is disabled"))):
                self.assertEqual(engine.create_restore_point(), (False, "System Restore is disabled", False))
        # System Protection is off: it is turned on in the same script, before the restore point
        with mock.patch.object(engine, "system_protection_on", return_value=False), \
                mock.patch.object(engine, "powershell", powershell("CREATED")):
            self.assertEqual(engine.create_restore_point(), (True, "", True))
        self.assertTrue(scripts[-1].startswith("Enable-ComputerRestore -Drive ($env:SystemDrive + '\\')"))
        # Unknown state: nothing is turned on that may already be on
        with mock.patch.object(engine, "system_protection_on", return_value=None), \
                mock.patch.object(engine, "powershell", powershell("CREATED")):
            self.assertEqual(engine.create_restore_point(), (True, "", False))
        self.assertNotIn("Enable-ComputerRestore", scripts[-1])

    def test_a_restore_point_that_took_the_place_of_the_oldest_one_counts(self):
        """The real script with made-up cmdlets. When the space for restore points is full, Windows deletes the oldest
        one for the new one: there are as many as before, but the newest number has grown."""
        fakes = ("$global:points = @({before}); "
                 "function Get-ComputerRestorePoint {{ $global:points | ForEach-Object {{ [pscustomobject]@{{ SequenceNumber = $_ }} }} }}; "
                 "function Checkpoint-Computer {{ [CmdletBinding()] param($Description, $RestorePointType) {body} }}; ")
        for before, body, created in (("4, 5", "$global:points = @(5, 6)", True), ("", "$global:points = @(1)", True),
                                      ("4, 5", "Write-Warning 'one a day'", False), ("", "", False)):
            out = engine.powershell(fakes.format(before=before, body=body) + engine.RESTORE_POINT_SCRIPT).strip()
            self.assertEqual(out == "CREATED", created, (before, body, out))
            if "Warning" in body:
                self.assertEqual(out, "NOT CREATED: one a day")

    def test_system_protection_state(self):
        volumes = ["\\\\?\\Volume{66f98281-2248-488e-ad69-405b08ad2867}\\:(C%3A)"]
        with mock.patch.dict(os.environ, {"SystemDrive": "C:"}):
            with mock.patch.object(engine, "read_value", return_value=(volumes, winreg.REG_MULTI_SZ)):
                self.assertTrue(engine.system_protection_on())
            with mock.patch.object(engine, "read_value", return_value=None):
                self.assertFalse(engine.system_protection_on())
            with mock.patch.object(engine, "read_value", side_effect=PermissionError(5, "Access is denied")):
                self.assertIsNone(engine.system_protection_on())
        with mock.patch.dict(os.environ, {"SystemDrive": "D:"}), \
                mock.patch.object(engine, "read_value", return_value=(volumes, winreg.REG_MULTI_SZ)):
            self.assertFalse(engine.system_protection_on(), "only the Windows drive counts")

    def test_last_restore_point(self):
        utc = datetime.timezone.utc
        with mock.patch.object(engine, "powershell", return_value="2026-10-19T21:31:09\r\n"):
            created = engine.last_restore_point()
            self.assertEqual(created, datetime.datetime(2026, 10, 19, 21, 31, 9, tzinfo=utc))
            self.assertEqual(engine.recent_restore_point(now=created + datetime.timedelta(hours=23)), created)
            self.assertIsNone(engine.recent_restore_point(now=created + datetime.timedelta(hours=25)))
        with mock.patch.object(engine, "powershell", return_value="NONE\r\n"):
            self.assertIsNone(engine.last_restore_point())
            self.assertIsNone(engine.recent_restore_point())
        with mock.patch.object(engine, "powershell", return_value="Get-ComputerRestorePoint : Access denied"), \
                self.assertRaises(RuntimeError):
            engine.last_restore_point()

if __name__ == "__main__":
    unittest.main()
