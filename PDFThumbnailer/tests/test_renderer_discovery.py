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

"""Tests for PDF Thumbnailer executable discovery."""

import os
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import PDFThumbnailer as pdf


class TestRendererDiscovery(unittest.TestCase):
    """Test platform-specific renderer discovery."""

    def setUp(self):
        self.clear_caches()
        self.addCleanup(self.clear_caches)

        # Isolate platform simulation from Python's shared modules.
        # Changing os.name must not affect pathlib's native path handling.
        for module_name in ("os", "sys"):
            module = getattr(pdf, module_name)
            isolated = SimpleNamespace(**vars(module))

            patcher = patch.object(pdf, module_name, isolated)
            patcher.start()
            self.addCleanup(patcher.stop)

        # Prevent real configuration from affecting discovery.
        patcher = patch.object(
            pdf, "find_configured_executable", return_value=None
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    @staticmethod
    def clear_caches():
        """Prevent cached results from affecting other tests."""
        pdf.load_renderer_config.cache_clear()
        pdf.find_ghostscript.cache_clear()
        pdf.find_pdftoppm.cache_clear()

    def test_ghostscript_configured_path(self):
        with patch.object(
            pdf, "find_configured_executable",
            return_value="/custom/bin/gs",
        ):
            with patch.object(pdf.shutil, "which") as which:
                result = pdf.find_ghostscript()

        self.assertEqual(result, "/custom/bin/gs")
        which.assert_not_called()

    def test_poppler_configured_path(self):
        with patch.object(
            pdf, "find_configured_executable",
            return_value="/custom/bin/pdftoppm",
        ):
            with patch.object(pdf.shutil, "which") as which:
                result = pdf.find_pdftoppm()

        self.assertEqual(result, "/custom/bin/pdftoppm")
        which.assert_not_called()

    def test_windows_ghostscript_64bit(self):
        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                pdf.shutil, "which",
                return_value="C:/gs/bin/gswin64c.exe",
            ) as which:
                result = pdf.find_ghostscript()

        self.assertEqual(result, "C:/gs/bin/gswin64c.exe")
        which.assert_called_once_with("gswin64c")

    def test_windows_ghostscript_32bit(self):
        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                pdf.shutil, "which",
                side_effect=[None, "C:/gs/bin/gswin32c.exe"],
            ):
                result = pdf.find_ghostscript()

        self.assertEqual(result, "C:/gs/bin/gswin32c.exe")

    def test_windows_ghostscript_standard_directory(self):
        root = Path("C:/Program Files/gs")
        version_dir = root / "gs10.07.0"
        expected = version_dir / "bin/gswin64c.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.dict(
                os.environ,
                {"ProgramFiles": "C:/Program Files"},
                clear=True,
            ):
                with patch.object(
                    Path, "is_dir",
                    lambda path: path in (root, version_dir),
                ):
                    with patch.object(
                        Path, "iterdir",
                        return_value=iter([version_dir]),
                    ):
                        with patch.object(
                            Path, "is_file",
                            lambda path: path == expected,
                        ):
                            with patch.object(
                                pdf.os, "access", return_value=True
                            ):
                                result = pdf.find_windows_ghostscript()

        self.assertEqual(result, str(expected))

    def test_windows_ghostscript_numerical_version_order(self):
        root = Path("C:/Program Files/gs")
        version_dirs = [
            root / "gs9.56.1",
            root / "gs10.03.1",
            root / "gs10.07.0",
        ]
        expected = version_dirs[2] / "bin/gswin64c.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.dict(
                os.environ,
                {"ProgramFiles": "C:/Program Files"},
                clear=True,
            ):
                with patch.object(
                    Path, "is_dir",
                    lambda path: path == root or path in version_dirs,
                ):
                    with patch.object(
                        Path, "iterdir",
                        return_value=iter(version_dirs),
                    ):
                        with patch.object(
                            Path, "is_file",
                            lambda path: path.name == "gswin64c.exe",
                        ):
                            with patch.object(
                                pdf.os, "access", return_value=True
                            ):
                                result = pdf.find_windows_ghostscript()

        self.assertEqual(result, str(expected))

    def test_windows_ghostscript_older_version_fallback(self):
        root = Path("C:/Program Files/gs")
        version_dirs = [
            root / "gs9.56.1",
            root / "gs10.03.1",
            root / "gs10.07.0",
        ]
        expected = version_dirs[1] / "bin/gswin64c.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.dict(
                os.environ,
                {"ProgramFiles": "C:/Program Files"},
                clear=True,
            ):
                with patch.object(
                    Path, "is_dir",
                    lambda path: path == root or path in version_dirs,
                ):
                    with patch.object(
                        Path, "iterdir",
                        return_value=iter(version_dirs),
                    ):
                        with patch.object(
                            Path, "is_file",
                            lambda path: path in (
                                expected,
                                version_dirs[0] / "bin/gswin64c.exe",
                            ),
                        ):
                            with patch.object(
                                pdf.os, "access", return_value=True
                            ):
                                result = pdf.find_windows_ghostscript()

        self.assertEqual(result, str(expected))

    def test_ghostscript_version_key_nonstandard_names(self):
        directories = [
            Path("z-custom"),
            Path("gs9.56.1"),
            Path("gs10.07.0"),
            Path("gs10.03.1"),
            Path("gs-custom"),
        ]

        result = sorted(
            directories,
            key=pdf.ghostscript_version_key,
            reverse=True,
        )

        self.assertEqual(
            [directory.name for directory in result],
            [
                "gs10.07.0",
                "gs10.03.1",
                "gs9.56.1",
                "z-custom",
                "gs-custom",
            ],
        )

    def test_windows_ghostscript_x86_directory(self):
        root = Path("C:/Program Files (x86)/gs")
        version_dir = root / "gs10.07.0"
        expected = version_dir / "bin/gswin32c.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.dict(
                os.environ,
                {
                    "ProgramFiles": "C:/Program Files",
                    "ProgramFiles(x86)": "C:/Program Files (x86)",
                },
                clear=True,
            ):
                with patch.object(
                    Path, "is_dir",
                    lambda path: path in (root, version_dir),
                ):
                    with patch.object(
                        Path, "iterdir",
                        return_value=iter([version_dir]),
                    ):
                        with patch.object(
                            Path, "is_file",
                            lambda path: path == expected,
                        ):
                            with patch.object(
                                pdf.os, "access", return_value=True
                            ):
                                result = pdf.find_windows_ghostscript()

        self.assertEqual(result, str(expected))

    def test_windows_ghostscript_missing(self):
        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                Path, "is_dir", return_value=False
            ):
                result = pdf.find_windows_ghostscript()

        self.assertIsNone(result)

    def test_windows_ghostscript_non_executable(self):
        root = Path("C:/Program Files/gs")
        version_dir = root / "gs10.07.0"

        with patch.object(pdf.os, "name", "nt"):
            with patch.dict(
                os.environ,
                {"ProgramFiles": "C:/Program Files"},
                clear=True,
            ):
                with patch.object(
                    Path, "is_dir",
                    lambda path: path in (root, version_dir),
                ):
                    with patch.object(
                        Path, "iterdir",
                        return_value=iter([version_dir]),
                    ):
                        with patch.object(
                            Path, "is_file", return_value=True
                        ):
                            with patch.object(
                                pdf.os, "access", return_value=False
                            ):
                                result = pdf.find_windows_ghostscript()

        self.assertIsNone(result)

    def test_windows_ghostscript_search_disabled_on_linux(self):
        with patch.object(pdf.os, "name", "posix"):
            with patch.object(Path, "is_dir") as is_dir:
                result = pdf.find_windows_ghostscript()

        self.assertIsNone(result)
        is_dir.assert_not_called()

    def test_windows_ghostscript_directory_fallback(self):
        expected = "C:/Program Files/gs/gs10.07.0/bin/gswin64c.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                pdf.shutil, "which", return_value=None
            ):
                with patch.object(
                    pdf, "find_windows_ghostscript",
                    return_value=expected,
                ) as find_windows:
                    result = pdf.find_ghostscript()

        self.assertEqual(result, expected)
        find_windows.assert_called_once_with()

    def test_windows_ghostscript_path_precedence(self):
        expected = "C:/custom/bin/gswin64c.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                pdf.shutil, "which", return_value=expected
            ):
                with patch.object(
                    pdf, "find_windows_ghostscript"
                ) as find_windows:
                    result = pdf.find_ghostscript()

        self.assertEqual(result, expected)
        find_windows.assert_not_called()

    def test_linux_ghostscript_on_path(self):
        with patch.object(pdf.os, "name", "posix"):
            with patch.object(pdf.sys, "platform", "linux"):
                with patch.object(
                    pdf.shutil, "which",
                    return_value="/usr/bin/gs",
                ):
                    result = pdf.find_ghostscript()

        self.assertEqual(result, "/usr/bin/gs")

    def test_linux_ghostscript_missing(self):
        with patch.object(pdf.os, "name", "posix"):
            with patch.object(pdf.sys, "platform", "linux"):
                with patch.object(
                    pdf.shutil, "which", return_value=None
                ):
                    result = pdf.find_ghostscript()

        self.assertIsNone(result)

    def test_linux_poppler_on_path(self):
        with patch.object(pdf.os, "name", "posix"):
            with patch.object(pdf.sys, "platform", "linux"):
                with patch.object(
                    pdf.shutil, "which",
                    return_value="/usr/bin/pdftoppm",
                ):
                    result = pdf.find_pdftoppm()

        self.assertEqual(result, "/usr/bin/pdftoppm")

    def test_linux_poppler_missing(self):
        with patch.object(pdf.os, "name", "posix"):
            with patch.object(pdf.sys, "platform", "linux"):
                with patch.object(
                    pdf.shutil, "which", return_value=None
                ):
                    result = pdf.find_pdftoppm()

        self.assertIsNone(result)

    def test_macos_ghostscript_fallback(self):
        with patch.object(pdf.os, "name", "posix"):
            with patch.object(pdf.sys, "platform", "darwin"):
                with patch.object(
                    pdf.shutil, "which", return_value=None
                ):
                    with patch.object(
                        pdf, "find_macos_executable",
                        return_value="/opt/homebrew/bin/gs",
                    ) as find_macos:
                        result = pdf.find_ghostscript()

        self.assertEqual(result, "/opt/homebrew/bin/gs")
        find_macos.assert_called_once_with("gs")

    def test_macos_poppler_fallback(self):
        with patch.object(pdf.sys, "platform", "darwin"):
            with patch.object(
                pdf.shutil, "which", return_value=None
            ):
                with patch.object(
                    pdf, "find_macos_executable",
                    return_value="/opt/homebrew/bin/pdftoppm",
                ) as find_macos:
                    result = pdf.find_pdftoppm()

        self.assertEqual(result, "/opt/homebrew/bin/pdftoppm")
        find_macos.assert_called_once_with("pdftoppm")

    def test_macos_directory_discovery(self):
        for directory in (
            "/opt/homebrew/bin",
            "/usr/local/bin",
            "/opt/local/bin",
        ):
            with self.subTest(directory=directory):
                expected = Path(directory) / "gs"

                with patch.object(pdf.sys, "platform", "darwin"):
                    with patch.object(
                        Path, "is_file",
                        lambda path: path == expected,
                    ):
                        with patch.object(
                            pdf.os, "access", return_value=True
                        ):
                            result = pdf.find_macos_executable("gs")

                self.assertEqual(result, str(expected))

    def test_macos_non_executable_file(self):
        with patch.object(pdf.sys, "platform", "darwin"):
            with patch.object(Path, "is_file", return_value=True):
                with patch.object(
                    pdf.os, "access", return_value=False
                ):
                    result = pdf.find_macos_executable("gs")

        self.assertIsNone(result)

    def test_macos_search_disabled_on_linux(self):
        with patch.object(pdf.sys, "platform", "linux"):
            with patch.object(Path, "is_file") as is_file:
                result = pdf.find_macos_executable("gs")

        self.assertIsNone(result)
        is_file.assert_not_called()

    def test_ghostscript_discovery_is_cached(self):
        with patch.object(
            pdf.shutil, "which", return_value="/example/bin/gs"
        ) as which:
            first = pdf.find_ghostscript()
            second = pdf.find_ghostscript()

        self.assertEqual(first, second)
        self.assertEqual(which.call_count, 1)

    def test_poppler_discovery_is_cached(self):
        with patch.object(
            pdf.shutil, "which",
            return_value="/example/bin/pdftoppm",
        ) as which:
            first = pdf.find_pdftoppm()
            second = pdf.find_pdftoppm()

        self.assertEqual(first, second)
        self.assertEqual(which.call_count, 1)

    def test_windows_poppler_standard_directory(self):
        expected = Path("C:/Poppler/Library/bin/pdftoppm.exe")

        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                pdf.shutil, "which", return_value=None
            ):
                with patch.object(
                    pdf, "find_macos_executable",
                    return_value=None,
                ):
                    with patch.object(
                        Path, "is_dir", return_value=False
                    ):
                        with patch.object(
                            Path, "is_file",
                            lambda path: path == expected,
                        ):
                            result = pdf.find_pdftoppm()

        self.assertEqual(result, str(expected))

    def test_windows_poppler_version_directory(self):
        root = Path("C:/Poppler")
        version_dir = root / "poppler-26.01.0"
        expected = version_dir / "Library/bin/pdftoppm.exe"

        with patch.object(pdf.os, "name", "nt"):
            with patch.object(
                pdf.shutil, "which", return_value=None
            ):
                with patch.object(
                    pdf, "find_macos_executable",
                    return_value=None,
                ):
                    with patch.object(
                        Path, "is_dir",
                        lambda path: path in (root, version_dir),
                    ):
                        with patch.object(
                            Path, "iterdir",
                            return_value=iter([version_dir]),
                        ):
                            with patch.object(
                                Path, "is_file",
                                lambda path: path == expected,
                            ):
                                result = pdf.find_pdftoppm()

        self.assertEqual(result, str(expected))

    def test_macos_directory_precedence(self):
        expected = Path("/opt/homebrew/bin") / "gs"

        with patch.object(pdf.sys, "platform", "darwin"):
            with patch.object(
                Path, "is_file", return_value=True
            ):
                with patch.object(
                    pdf.os, "access", return_value=True
                ):
                    result = pdf.find_macos_executable("gs")

        self.assertEqual(result, str(expected))


if __name__ == "__main__":
    unittest.main()
