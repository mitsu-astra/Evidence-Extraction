"""Offline smoke tests for the web and forensic demo paths.

These checks deliberately avoid Supabase, Groq, SMTP, Hugging Face, and any
disk-image or model download.  They exercise the local Flask application and
the deterministic demo analyzer so ``make test`` works without network access.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.core.forensic_pipeline_advanced import AdvancedForensicAnalyzer  # noqa: E402
from backend.web import forensic_web_app  # noqa: E402


app = forensic_web_app.app


class LocalBackendSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        app.config.update(TESTING=True)
        # Keep this suite independent of any developer .env setting. The
        # built-in account short-circuits before any Supabase or SMTP call.
        forensic_web_app.forensic_auth.TEST_MODE_ENABLED = True
        cls.client = app.test_client()

    def test_health_endpoint_is_local_and_json(self) -> None:
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(), {"ok": True, "service": "forensic-api"}
        )

    def test_root_template_is_available(self) -> None:
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Forensic Analysis Platform", response.data)

    def test_builtin_login_does_not_need_external_services(self) -> None:
        response = self.client.post(
            "/api/auth/login", json={"uid": "FORN000001"}
        )

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload["success"])
        self.assertEqual(payload["uid"], "FORN000001")

        session_response = self.client.get("/api/auth/me")
        self.assertEqual(session_response.status_code, 200)
        self.assertTrue(session_response.get_json()["logged_in"])

    def test_upload_requires_a_file(self) -> None:
        response = self.client.post("/api/upload")

        self.assertEqual(response.status_code, 400)
        self.assertIn("No file provided", response.get_json()["error"])

    def test_demo_analyzer_generates_deterministic_local_data(self) -> None:
        analyzer = AdvancedForensicAnalyzer("offline-demo", use_demo=True)

        self.assertGreater(len(analyzer.files_metadata), 0)
        self.assertGreater(analyzer.deleted_files_count, 0)
        self.assertEqual(
            len(analyzer.files_metadata), len(analyzer.file_hashes)
        )
        self.assertIn(".exe", analyzer.file_extension_stats)


if __name__ == "__main__":
    unittest.main()
