from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCANNER = ROOT / "scripts" / "scan_sensitive_data.py"


class SensitiveDataScanTests(unittest.TestCase):
    def run_scan(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCANNER), "--root", str(root)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_clean_repository_passes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("fictional example\n", encoding="utf-8")
            result = self.run_scan(root)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_sensitive_value_is_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            sensitive = "candidate" + "@" + "private.invalid"
            (root / "notes.md").write_text(sensitive + "\n", encoding="utf-8")
            result = self.run_scan(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("private-email", result.stdout)
            self.assertNotIn(sensitive, result.stdout)

    def test_high_risk_document_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ("candidate" + ".docx")).write_bytes(b"not-a-real-document")
            result = self.run_scan(root)
            self.assertEqual(result.returncode, 1)
            self.assertIn("blocked-document-extension", result.stdout)


if __name__ == "__main__":
    unittest.main()

