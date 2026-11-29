"""Test opt-in Hermes persona installer using disposable profile directories."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PS = shutil.which("pwsh") or shutil.which("powershell")
TEMPLATES = Path(__file__).resolve().parents[1] / "profiles" / "hermes"


@unittest.skipUnless(PS, "PowerShell not installed")
class HermesSoulTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.profile = self.root / "mom-developer"
        self.profile.mkdir()
        (self.profile / "config.yaml").write_bytes(b"model: test\n")
        (self.profile / ".env").write_bytes(b"FAKE_TEST_KEY=not-a-secret\n")
        self.soul = self.profile / "SOUL.md"
        self.soul.write_bytes(b"original\r\n")
        self.default = self.root / "default"
        self.default.mkdir()
        (self.default / "SOUL.md").write_bytes(b"default untouched\n")

    def run_installer(self, *args, role="developer", success=True):
        result = subprocess.run(
            [PS, "-NoProfile", "-NonInteractive", "-File",
             str(TEMPLATES / "Install-Soul.ps1"), "-Role", role,
             "-ProfilesRoot", str(self.root), *args],
            capture_output=True, text=True, timeout=30,
        )
        if success:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def test_preview_apply_backup_and_idempotence(self):
        self.run_installer()
        self.assertEqual(self.soul.read_bytes(), b"original\r\n")
        self.assertEqual(list(self.profile.glob("SOUL.md.backup-*")), [])
        self.run_installer("-Apply")
        self.assertEqual(self.soul.read_bytes(), (TEMPLATES / "developer" / "SOUL.md").read_bytes())
        backups = list(self.profile.glob("SOUL.md.backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b"original\r\n")
        self.run_installer("-Apply")
        self.assertEqual(list(self.profile.glob("SOUL.md.backup-*")), backups)
        self.assertEqual((self.profile / ".env").read_bytes(), b"FAKE_TEST_KEY=not-a-secret\n")
        self.assertEqual((self.profile / "config.yaml").read_bytes(), b"model: test\n")
        self.assertEqual((self.default / "SOUL.md").read_bytes(), b"default untouched\n")
        self.assertEqual(list(self.profile.glob(".mom-soul-*.tmp")), [])

    def test_missing_soul_and_custom_benchmark_name(self):
        profile = self.root / "mom-benchmark-case1"
        profile.mkdir()
        (profile / "config.yaml").write_bytes(b"model: test\n")
        self.run_installer("-ProfileName", profile.name, "-Apply", role="benchmark")
        self.assertEqual((profile / "SOUL.md").read_bytes(), (TEMPLATES / "benchmark" / "SOUL.md").read_bytes())
        self.assertEqual(list(profile.glob("SOUL.md.backup-*")), [])

    def test_reject_missing_or_wrong_role_profile(self):
        self.run_installer("-Apply", role="production", success=False)
        self.run_installer("-ProfileName", "default", "-Apply", success=False)
        self.run_installer("-ProfileName", "../default", "-Apply", success=False)
        self.assertEqual(self.soul.read_bytes(), b"original\r\n")
        self.assertEqual((self.default / "SOUL.md").read_bytes(), b"default untouched\n")


if __name__ == "__main__":
    unittest.main()
