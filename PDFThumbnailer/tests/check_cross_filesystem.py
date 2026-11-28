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

"""Integration test for PDF thumbnail generation across filesystems."""

import argparse
import errno
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import PDFThumbnailer as pdf


def check_original_failure(temp_dir, destination):
    """Reproduce the original cross-device replacement error."""
    source = temp_dir / "test.txt"
    target = destination / "test.txt"

    source.write_text("Cross-filesystem test", encoding="utf-8")

    try:
        os.replace(source, target)
    except OSError as err:
        if err.errno == errno.EXDEV:
            print("PASS: Original cross-filesystem error reproduced")
            return True

        print(f"FAIL: Unexpected error: {err}")
        return False

    print("FAIL: Cross-filesystem replacement unexpectedly succeeded")
    return False


def check_renderer(source, destination, name, executable):
    """Generate and validate a thumbnail using one renderer."""
    print(f"\nTesting {name}")

    if not executable:
        print("FAIL: Renderer not available")
        return False

    target = destination / f"{name}-cross-filesystem.png"

    ghostscript = executable if name == "ghostscript" else None
    pdftoppm = executable if name == "poppler" else None

    thumbnailer = pdf.PDFThumbnailer()

    with patch.object(
        pdf, "find_ghostscript", return_value=ghostscript
    ), patch.object(
        pdf, "find_pdftoppm", return_value=pdftoppm
    ):
        result = thumbnailer.run(
            "application/pdf",
            str(source),
            str(target),
            pdf.SIZE_LARGE,
            None,
        )

    print("Return value:", result)

    if not result or not target.is_file():
        print("FAIL: Thumbnail not generated")
        return False

    try:
        with Image.open(target) as img:
            print("Format:", img.format)
            print("Dimensions:", img.size)

            valid = (
                img.format == "PNG"
                and max(img.size) == pdf.THUMBSCALE_LARGE
            )

            img.verify()

    except (OSError, ValueError) as err:
        print(f"FAIL: Invalid image: {err}")
        return False

    if not valid:
        print("FAIL: Incorrect image format or dimensions")
        return False

    print("PASS")
    return True


def main():
    """Run the cross-filesystem integration tests."""
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "source",
        type=Path,
        help="Source PDF file",
    )

    parser.add_argument(
        "destination",
        type=Path,
        help="Existing directory on a different filesystem",
    )

    args = parser.parse_args()

    source = args.source.resolve()
    destination = args.destination.resolve()
    system_temp = Path(tempfile.gettempdir())

    if not source.is_file():
        parser.error(f"Source file not found: {source}")

    if not destination.is_dir():
        parser.error(f"Destination directory not found: {destination}")

    temp_device = system_temp.stat().st_dev
    destination_device = destination.stat().st_dev

    print("Source:", source)
    print("Source device:", source.stat().st_dev)
    print("System temp directory:", system_temp)
    print("System temp device:", temp_device)
    print("Destination device:", destination_device)

    if temp_device == destination_device:
        print("ERROR: Temporary and destination directories")
        print("must be on different filesystems.")
        return 1

    gs = pdf.find_ghostscript()
    poppler = pdf.find_pdftoppm()

    print("Ghostscript:", gs)
    print("Poppler:", poppler)

    output_dir = Path(
        tempfile.mkdtemp(
            prefix="pdfthumbnailer-cross-test-",
            dir=destination,
        )
    )

    print("Output directory:", output_dir)

    results = []

    with tempfile.TemporaryDirectory() as temp_dir:
        results.append(
            check_original_failure(Path(temp_dir), output_dir)
        )

    results.append(
        check_renderer(source, output_dir, "ghostscript", gs)
    )

    results.append(
        check_renderer(source, output_dir, "poppler", poppler)
    )

    leftovers = [
        path for path in output_dir.iterdir()
        if path.is_dir()
    ]

    print("\nTemporary directories remaining:", leftovers)

    results.append(not leftovers)

    passed = sum(results)
    failed = len(results) - passed

    print("-" * 50)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Thumbnails retained in:", output_dir)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
