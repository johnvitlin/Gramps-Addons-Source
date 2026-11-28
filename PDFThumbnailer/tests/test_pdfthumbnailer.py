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

"""Tests for PDF Thumbnailer thumbnail generation."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import PDFThumbnailer as pdf


class TestPDFThumbnailer(unittest.TestCase):
    """Test thumbnail generation and renderer fallback."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root = Path(self.temp_dir.name)
        self.source = self.root / "example.pdf"

        self.dest_dir = self.root / "thumbnails"
        self.dest_dir.mkdir()

        self.destination = self.dest_dir / "thumbnail.png"

        self.thumbnailer = pdf.PDFThumbnailer()

        self.ghostscript = self.start_patch(
            "find_ghostscript", return_value="/example/bin/gs"
        )

        self.poppler = self.start_patch(
            "find_pdftoppm", return_value="/example/bin/pdftoppm"
        )

        self.render_gs = self.start_patch(
            "render_ghostscript", side_effect=self.fake_render
        )

        self.render_poppler = self.start_patch(
            "render_poppler", side_effect=self.fake_render
        )

    def start_patch(self, name, **kwargs):
        """Start a patch and register its cleanup."""
        patcher = patch.object(pdf, name, **kwargs)
        mocked = patcher.start()
        self.addCleanup(patcher.stop)
        return mocked

    @staticmethod
    def fake_render(executable, src_file, output_prefix, thumbscale):
        """Simulate a renderer creating an output file."""
        Path(output_prefix + ".png").write_bytes(
            b"simulated thumbnail"
        )

    def generate(self, size=None, mime_type="application/pdf"):
        """Run the thumbnailer with temporary file paths."""
        return self.thumbnailer.run(
            mime_type,
            str(self.source),
            str(self.destination),
            size,
            None,
        )

    def assert_no_temporary_files(self):
        """Verify that temporary output directories were removed."""
        directories = [
            path for path in self.dest_dir.iterdir()
            if path.is_dir()
        ]
        self.assertEqual(directories, [])

    def test_pdf_mime_supported(self):
        self.assertTrue(
            self.thumbnailer.is_supported("application/pdf")
        )

    def test_other_mime_not_supported(self):
        for mime_type in (
            "image/png",
            "image/jpeg",
            "image/webp",
            "text/plain",
            "unknown",
        ):
            with self.subTest(mime_type=mime_type):
                self.assertFalse(
                    self.thumbnailer.is_supported(mime_type)
                )

    def test_unsupported_mime_skips_renderers(self):
        self.assertFalse(
            self.generate(mime_type="image/png")
        )

        self.ghostscript.assert_not_called()
        self.poppler.assert_not_called()
        self.render_gs.assert_not_called()
        self.render_poppler.assert_not_called()

    def test_ghostscript_success(self):
        self.assertTrue(self.generate())

        self.assertTrue(self.destination.is_file())
        self.assertEqual(
            self.destination.read_bytes(),
            b"simulated thumbnail",
        )

        self.render_gs.assert_called_once()
        self.render_poppler.assert_not_called()

    def test_poppler_when_ghostscript_missing(self):
        self.ghostscript.return_value = None

        self.assertTrue(self.generate())

        self.render_gs.assert_not_called()
        self.render_poppler.assert_called_once()
        self.assertTrue(self.destination.is_file())

    def test_poppler_when_ghostscript_fails(self):
        self.render_gs.side_effect = OSError(
            "Simulated Ghostscript failure"
        )

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertTrue(result)
        self.render_gs.assert_called_once()
        self.render_poppler.assert_called_once()
        self.assertTrue(self.destination.is_file())

    def test_poppler_when_ghostscript_times_out(self):
        self.render_gs.side_effect = subprocess.TimeoutExpired(
            cmd="gs", timeout=30
        )

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertTrue(result)
        self.render_poppler.assert_called_once()

    def test_poppler_when_pillow_missing(self):
        self.render_gs.side_effect = ImportError(
            "Simulated missing Pillow"
        )

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertTrue(result)
        self.render_poppler.assert_called_once()

    def test_no_renderers_available(self):
        self.ghostscript.return_value = None
        self.poppler.return_value = None

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertFalse(result)
        self.assertFalse(self.destination.exists())
        self.render_gs.assert_not_called()
        self.render_poppler.assert_not_called()

    def test_both_renderers_fail(self):
        self.render_gs.side_effect = OSError(
            "Simulated Ghostscript failure"
        )
        self.render_poppler.side_effect = OSError(
            "Simulated Poppler failure"
        )

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertFalse(result)
        self.assertFalse(self.destination.exists())
        self.assert_no_temporary_files()

    def test_renderer_produces_no_output(self):
        self.render_gs.side_effect = None
        self.render_gs.return_value = None

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertTrue(result)
        self.render_poppler.assert_called_once()
        self.assert_no_temporary_files()

    def test_standard_thumbnail_scale(self):
        self.assertTrue(self.generate())

        args = self.render_gs.call_args.args
        self.assertEqual(args[3], pdf.THUMBSCALE)

    def test_large_thumbnail_scale(self):
        self.assertTrue(
            self.generate(size=pdf.SIZE_LARGE)
        )

        args = self.render_gs.call_args.args
        self.assertEqual(args[3], pdf.THUMBSCALE_LARGE)

    def test_temporary_directory_on_destination_filesystem(self):
        self.assertTrue(self.generate())

        args = self.render_gs.call_args.args
        output_prefix = Path(args[2])

        self.assertEqual(
            output_prefix.parent.parent,
            self.dest_dir,
        )

    def test_temporary_directory_removed_after_success(self):
        self.assertTrue(self.generate())

        args = self.render_gs.call_args.args
        temporary_directory = Path(args[2]).parent

        self.assertFalse(temporary_directory.exists())
        self.assert_no_temporary_files()

    def test_partial_output_removed_after_failure(self):
        def failing_renderer(
            executable, src_file, output_prefix, thumbscale
        ):
            Path(output_prefix + ".png").write_bytes(
                b"partial output"
            )
            raise OSError("Simulated rendering failure")

        self.render_gs.side_effect = failing_renderer
        self.poppler.return_value = None

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertFalse(result)
        self.assertFalse(self.destination.exists())
        self.assert_no_temporary_files()

    def test_existing_thumbnail_replaced(self):
        self.destination.write_bytes(b"old thumbnail")

        self.assertTrue(self.generate())

        self.assertEqual(
            self.destination.read_bytes(),
            b"simulated thumbnail",
        )

    def test_existing_thumbnail_preserved_on_failure(self):
        self.destination.write_bytes(b"old thumbnail")

        self.render_gs.side_effect = OSError(
            "Simulated rendering failure"
        )
        self.poppler.return_value = None

        with self.assertLogs(pdf.LOG, level="WARNING"):
            result = self.generate()

        self.assertFalse(result)

        self.assertEqual(
            self.destination.read_bytes(),
            b"old thumbnail",
        )

        self.assert_no_temporary_files()


if __name__ == "__main__":
    unittest.main()
