#
# PDF Thumbnailer - A PDF thumbnail generator for Gramps
#
# Copyright (C) 2026 John Vitlin
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#

"""Tests for PDF Thumbnailer renderer configuration."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import PDFThumbnailer as pdf


class TestRendererConfig(unittest.TestCase):
    """Test optional renderer configuration and precedence."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.config_dir = Path(self.temp_dir.name)
        self.config_file = self.config_dir / "pdfthumbnailer.ini"

        # Isolate tests from the real Gramps configuration.
        patcher = patch.object(
            pdf, "VERSION_DIR", str(self.config_dir)
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        # Isolate tests from the user's environment variables.
        patcher = patch.dict(os.environ, {}, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

        self.clear_caches()
        self.addCleanup(self.clear_caches)

    @staticmethod
    def clear_caches():
        """Prevent cached results from affecting other tests."""
        pdf.load_renderer_config.cache_clear()
        pdf.find_ghostscript.cache_clear()
        pdf.find_pdftoppm.cache_clear()

    def write_config(self, content):
        """Write a temporary INI configuration file."""
        self.config_file.write_text(content, encoding="utf-8")

    def test_missing_config(self):
        config = pdf.load_renderer_config()
        self.assertEqual(config.sections(), [])
        self.assertFalse(self.config_file.exists())

    def test_valid_config(self):
        self.write_config(
            "[paths]\n"
            "gs = /example/bin/gs\n"
            "pdftoppm = /example/bin/pdftoppm\n"
        )

        config = pdf.load_renderer_config()

        self.assertEqual(
            config.get("paths", "gs"),
            "/example/bin/gs",
        )
        self.assertEqual(
            config.get("paths", "pdftoppm"),
            "/example/bin/pdftoppm",
        )

    def test_malformed_config(self):
        self.write_config("invalid configuration")

        with self.assertLogs(pdf.LOG, level="WARNING"):
            config = pdf.load_renderer_config()

        self.assertEqual(config.sections(), [])

    def test_empty_config(self):
        self.write_config("[paths]\ngs =\npdftoppm =\n")

        result = pdf.find_configured_executable(
            "PDFTHUMBNAILER_GS", "gs"
        )

        self.assertIsNone(result)

    def test_path_with_spaces_and_percent(self):
        self.write_config(
            "[paths]\n"
            "gs = /example/100% test/bin/gs\n"
        )

        config = pdf.load_renderer_config()

        self.assertEqual(
            config.get("paths", "gs"),
            "/example/100% test/bin/gs",
        )

    def test_configured_executable(self):
        self.write_config("[paths]\ngs = /example/bin/gs\n")

        with patch.object(pdf.os.path, "isfile", return_value=True):
            with patch.object(pdf.os, "access", return_value=True):
                result = pdf.find_configured_executable(
                    "PDFTHUMBNAILER_GS", "gs"
                )

        self.assertEqual(result, "/example/bin/gs")

    def test_environment_takes_precedence(self):
        self.write_config("[paths]\ngs = /config/bin/gs\n")
        os.environ["PDFTHUMBNAILER_GS"] = "/env/bin/gs"

        with patch.object(pdf.os.path, "isfile", return_value=True):
            with patch.object(pdf.os, "access", return_value=True):
                result = pdf.find_configured_executable(
                    "PDFTHUMBNAILER_GS", "gs"
                )

        self.assertEqual(result, "/env/bin/gs")

    def test_invalid_environment_falls_back_to_config(self):
        self.write_config("[paths]\ngs = /config/bin/gs\n")
        os.environ["PDFTHUMBNAILER_GS"] = "/invalid/bin/gs"

        with patch.object(
            pdf.os.path,
            "isfile",
            side_effect=lambda path: path == "/config/bin/gs",
        ):
            with patch.object(pdf.os, "access", return_value=True):
                with self.assertLogs(pdf.LOG, level="WARNING"):
                    result = pdf.find_configured_executable(
                        "PDFTHUMBNAILER_GS", "gs"
                    )

        self.assertEqual(result, "/config/bin/gs")

    def test_invalid_configured_executable(self):
        self.write_config("[paths]\ngs = /invalid/bin/gs\n")

        with patch.object(pdf.os.path, "isfile", return_value=False):
            with self.assertLogs(pdf.LOG, level="WARNING"):
                result = pdf.find_configured_executable(
                    "PDFTHUMBNAILER_GS", "gs"
                )

        self.assertIsNone(result)

    def test_non_executable_configured_path(self):
        self.write_config("[paths]\ngs = /example/bin/gs\n")

        with patch.object(pdf.os.path, "isfile", return_value=True):
            with patch.object(pdf.os, "access", return_value=False):
                with self.assertLogs(pdf.LOG, level="WARNING"):
                    result = pdf.find_configured_executable(
                        "PDFTHUMBNAILER_GS", "gs"
                    )

        self.assertIsNone(result)

    def test_config_is_cached(self):
        self.write_config("[paths]\ngs = /first/bin/gs\n")
        first = pdf.load_renderer_config()

        self.write_config("[paths]\ngs = /second/bin/gs\n")
        second = pdf.load_renderer_config()

        self.assertIs(first, second)
        self.assertEqual(
            second.get("paths", "gs"),
            "/first/bin/gs",
        )

        pdf.load_renderer_config.cache_clear()

        third = pdf.load_renderer_config()

        self.assertEqual(
            third.get("paths", "gs"),
            "/second/bin/gs",
        )

    def test_version_specific_configuration(self):
        gramps52 = self.config_dir / "gramps52"
        gramps60 = self.config_dir / "gramps60"

        gramps52.mkdir()
        gramps60.mkdir()

        (gramps52 / "pdfthumbnailer.ini").write_text(
            "[paths]\ngs = /version52/bin/gs\n",
            encoding="utf-8",
        )

        (gramps60 / "pdfthumbnailer.ini").write_text(
            "[paths]\ngs = /version60/bin/gs\n",
            encoding="utf-8",
        )

        with patch.object(pdf, "VERSION_DIR", str(gramps52)):
            self.clear_caches()
            config52 = pdf.load_renderer_config()

        with patch.object(pdf, "VERSION_DIR", str(gramps60)):
            self.clear_caches()
            config60 = pdf.load_renderer_config()

        self.assertEqual(
            config52.get("paths", "gs"),
            "/version52/bin/gs",
        )

        self.assertEqual(
            config60.get("paths", "gs"),
            "/version60/bin/gs",
        )

    def test_version_specific_configuration(self):
        gramps52 = self.config_dir / "gramps52"
        gramps60 = self.config_dir / "gramps60"

        gramps52.mkdir()
        gramps60.mkdir()

        (gramps52 / "pdfthumbnailer.ini").write_text(
            "[paths]\ngs = /version52/bin/gs\n",
            encoding="utf-8",
        )

        (gramps60 / "pdfthumbnailer.ini").write_text(
            "[paths]\ngs = /version60/bin/gs\n",
            encoding="utf-8",
        )

        with patch.object(pdf, "VERSION_DIR", str(gramps52)):
            self.clear_caches()
            config52 = pdf.load_renderer_config()

        with patch.object(pdf, "VERSION_DIR", str(gramps60)):
            self.clear_caches()
            config60 = pdf.load_renderer_config()

        self.assertEqual(
            config52.get("paths", "gs"),
            "/version52/bin/gs",
        )

        self.assertEqual(
            config60.get("paths", "gs"),
            "/version60/bin/gs",
        )

    def test_invalid_config_falls_back_to_path(self):
        self.write_config("[paths]\ngs = /invalid/bin/gs\n")

        with patch.object(
            pdf.os.path, "isfile", return_value=False
        ):
            with patch.object(
                pdf.shutil, "which",
                return_value="/system/bin/gs",
            ):
                with self.assertLogs(pdf.LOG, level="WARNING"):
                    result = pdf.find_ghostscript()

        self.assertEqual(result, "/system/bin/gs")

    def test_poppler_only_configuration(self):
        self.write_config(
            "[paths]\npdftoppm = /example/bin/pdftoppm\n"
        )

        with patch.object(
            pdf.os.path, "isfile", return_value=True
        ):
            with patch.object(
                pdf.os, "access", return_value=True
            ):
                ghostscript = pdf.find_configured_executable(
                    "PDFTHUMBNAILER_GS", "gs"
                )

                poppler = pdf.find_configured_executable(
                    "PDFTHUMBNAILER_PDFTOPPM", "pdftoppm"
                )

        self.assertIsNone(ghostscript)
        self.assertEqual(poppler, "/example/bin/pdftoppm")


if __name__ == "__main__":
    unittest.main()
