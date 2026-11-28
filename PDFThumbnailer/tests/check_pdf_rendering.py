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

"""Standalone integration tests using actual PDF renderers."""

import argparse
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image

# Make the addon module available when running from tests/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import PDFThumbnailer as pdf


def check_rendering(source, output_dir):
    """Test both renderers at standard and large thumbnail sizes."""

    gs = pdf.find_ghostscript()
    poppler = pdf.find_pdftoppm()

    print("Source:", source)
    print("Ghostscript:", gs)
    print("Poppler:", poppler)
    print("Output directory:", output_dir)

    if not gs or not poppler:
        raise RuntimeError("Both renderers must be available")

    thumbnailer = pdf.PDFThumbnailer()

    renderers = (
        ("ghostscript", gs, None),
        ("poppler", None, poppler),
    )

    sizes = (
        ("standard", None, int(pdf.THUMBSCALE)),
        ("large", pdf.SIZE_LARGE, int(pdf.THUMBSCALE_LARGE)),
    )

    passed = 0
    failed = 0

    for name, gs_path, poppler_path in renderers:
        for size_name, size, scale in sizes:
            destination = output_dir / f"{name}-{size_name}.png"

            print(f"\nTesting {name}, {size_name} ({scale}px)")

            try:
                # Select one actual renderer at a time.
                with patch.object(
                    pdf, "find_ghostscript", return_value=gs_path
                ):
                    with patch.object(
                        pdf, "find_pdftoppm", return_value=poppler_path
                    ):
                        result = thumbnailer.run(
                            "application/pdf",
                            str(source),
                            str(destination),
                            size,
                            None,
                        )

                assert result, "Thumbnail generation failed"
                assert destination.is_file(), "Output file missing"

                with Image.open(destination) as image:
                    image.load()

                    width, height = image.size
                    image_format = image.format

                    print("  Format:", image_format)
                    print(f"  Dimensions: {width} x {height}")
                    print(f"  Aspect ratio: {width / height:.4f}")
                    print("  File size:", destination.stat().st_size)

                    assert image_format == "PNG", "Not a PNG image"

                    assert max(width, height) == scale, (
                        "Incorrect thumbnail scale"
                    )

                    expected_width = height * 210 / 297

                    assert abs(width - expected_width) <= 2, (
                        "A4 aspect ratio not preserved"
                    )

                remaining_dirs = [
                    path for path in output_dir.iterdir()
                    if path.is_dir()
                ]

                assert not remaining_dirs, (
                    "Temporary directories remain"
                )

                print("  PASS")
                passed += 1

            except Exception as err:
                print("  FAIL:", err)
                failed += 1

    print("\n" + "-" * 50)
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("Thumbnails retained in:", output_dir)

    return failed == 0


def main():
    parser = argparse.ArgumentParser(
        description="Test actual PDF thumbnail rendering"
    )
    parser.add_argument("source", type=Path)
    args = parser.parse_args()

    source = args.source.resolve()

    if not source.is_file():
        parser.error(f"PDF file not found: {source}")

    output_dir = Path(
        tempfile.mkdtemp(prefix="pdfthumbnailer-render-test-")
    )

    return 0 if check_rendering(source, output_dir) else 1


if __name__ == "__main__":
    sys.exit(main())
