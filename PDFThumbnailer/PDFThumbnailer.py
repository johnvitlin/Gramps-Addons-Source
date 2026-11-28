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

"""
PDF thumbnail generation using Ghostscript or Poppler.
"""

import configparser
import logging
import os
import shutil
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from gramps.gen.const import (
    THUMBSCALE,
    THUMBSCALE_LARGE,
    SIZE_LARGE,
    VERSION_DIR,
)
from gramps.gen.plug import Thumbnailer

LOG = logging.getLogger(".thumbnail")


@lru_cache(maxsize=1)
def load_renderer_config():
    """Read optional version-specific renderer configuration."""

    config_file = Path(VERSION_DIR) / "pdfthumbnailer.ini"
    config = configparser.ConfigParser(interpolation=None)

    try:
        with config_file.open("r", encoding="utf-8-sig") as stream:
            config.read_file(stream)

    except FileNotFoundError:
        # Configuration is optional.
        return configparser.ConfigParser(interpolation=None)

    except (OSError, configparser.Error, UnicodeError) as err:
        LOG.warning(
            "Cannot read PDF Thumbnailer configuration %s: %s",
            config_file, err,
        )
        return configparser.ConfigParser(interpolation=None)

    LOG.debug(
        "PDF Thumbnailer configuration loaded: %s",
        config_file,
    )

    return config


def find_configured_executable(variable, key):
    """Locate an executable specified by environment or configuration."""

    # Environment-variable override takes precedence.
    configured = os.environ.get(variable)

    if configured:
        path = os.path.expanduser(configured)

        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path

        LOG.warning(
            "Configured executable in %s not found or not executable: %s",
            variable, configured,
        )

    # Try the optional version-specific INI configuration.
    config = load_renderer_config()
    configured = config.get("paths", key, fallback="").strip()

    if configured:
        path = os.path.expanduser(configured)

        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path

        LOG.warning(
            "Configured executable in pdfthumbnailer.ini "
            "(paths.%s) not found or not executable: %s",
            key, configured,
        )

    return None


def find_macos_executable(name):
    """Search common macOS executable installation directories."""

    if sys.platform != "darwin":
        return None

    directories = (
        "/opt/homebrew/bin",
        "/usr/local/bin",
        "/opt/local/bin",
    )

    for directory in directories:
        candidate = Path(directory) / name

        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)

    return None


def ghostscript_version_key(directory):
    """Return a numerical sorting key for a Ghostscript directory."""
    name = directory.name.lower()

    if name.startswith("gs"):
        parts = name[2:].split(".")

        if all(part.isascii() and part.isdecimal() for part in parts):
            return (1, tuple(int(part) for part in parts), name)

    # Non-standard directory names are searched last.
    return (0, (), name)


def find_windows_ghostscript():
    """Find Ghostscript in standard Windows installation directories."""
    if os.name != "nt":
        return None

    roots = (
        Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "gs",
        Path(os.environ.get(
            "ProgramFiles(x86)", "C:/Program Files (x86)"
        )) / "gs",
    )

    for root in roots:
        if not root.is_dir():
            continue

        try:
            version_dirs = [
                directory
                for directory in root.iterdir()
                if directory.is_dir()
            ]
        except OSError as err:
            LOG.debug(
                "Cannot search Ghostscript directory %s: %s",
                root, err,
            )
            continue

        for version_dir in sorted(
            version_dirs,
            key=ghostscript_version_key,
            reverse=True,
        ):
            for name in ("gswin64c.exe", "gswin32c.exe"):
                candidate = version_dir / "bin" / name
                if candidate.is_file() and os.access(candidate, os.X_OK):
                    return str(candidate)

    return None


# Cache the Ghostscript executable path to avoid repeated searches.
@lru_cache(maxsize=1)
def find_ghostscript():
    """Locate the Ghostscript executable."""

    executable = find_configured_executable(
        "PDFTHUMBNAILER_GS", "gs"
    )

    if not executable:
        if os.name == "nt":
            executable = (
                shutil.which("gswin64c")
                or shutil.which("gswin32c")
                or shutil.which("gs")
                or find_windows_ghostscript()
            )
        else:
            executable = (
                shutil.which("gs")
                or find_macos_executable("gs")
            )

    if executable:
        LOG.debug("Ghostscript executable found: %s", executable)
    else:
        LOG.debug(
            "Ghostscript executable not found (PATH=%s)",
            os.environ.get("PATH"),
        )

    return executable


# Cache the Poppler executable path to avoid repeated searches.
@lru_cache(maxsize=1)
def find_pdftoppm():
    """Locate Poppler's pdftoppm executable."""

    configured = find_configured_executable(
        "PDFTHUMBNAILER_PDFTOPPM", "pdftoppm"
    )
    if configured:
        LOG.debug("Poppler executable found: %s", configured)
        return configured

    executable = (
        shutil.which("pdftoppm")
        or find_macos_executable("pdftoppm")
    )
    if executable:
        LOG.debug("Poppler executable found: %s", executable)
        return executable

    # Search common Windows Poppler installation directories.
    if os.name == "nt":
        roots = [
            Path("C:/Poppler"),
            Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Poppler",
            Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Poppler",
            Path("C:/Tools/Poppler"),
        ]

        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            roots.append(Path(local_app_data) / "Poppler")

        for root in roots:
            candidates = [
                root / "Library/bin/pdftoppm.exe",
                root / "bin/pdftoppm.exe",
            ]

            if root.is_dir():
                try:
                    for version_dir in root.iterdir():
                        if version_dir.is_dir():
                            candidates.extend([
                                version_dir / "Library/bin/pdftoppm.exe",
                                version_dir / "bin/pdftoppm.exe",
                            ])
                except OSError as err:
                    LOG.debug(
                        "Cannot search Poppler directory %s: %s",
                        root, err,
                    )

            for candidate in candidates:
                if candidate.is_file():
                    LOG.debug("Poppler executable found: %s", candidate)
                    return str(candidate)

    LOG.debug(
        "Poppler executable not found (PATH=%s)",
        os.environ.get("PATH"),
    )

    return None


def render_poppler(pdftoppm, src_file, output_prefix, thumbscale):
    """Render the first page of a PDF using Poppler."""

    command = [
        pdftoppm,
        "-f", "1",
        "-l", "1",
        "-singlefile",
        "-scale-to", str(int(thumbscale)),
        "-png",
        src_file,
        output_prefix,
    ]

    subprocess.run(
        command,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        timeout=30,
    )


def render_ghostscript(gs, src_file, output_prefix, thumbscale):
    """Render the first page of a PDF using Ghostscript and Pillow."""

    # Import Pillow locally so Poppler can operate without it.
    from PIL import Image

    output_png = output_prefix + ".png"

    command = [
        gs,
        "-dSAFER",
        "-dBATCH",
        "-dNOPAUSE",
        "-dFirstPage=1",
        "-dLastPage=1",
        "-sDEVICE=png16m",
        "-r72",
        f"-sOutputFile={output_png}",
        src_file,
    ]

    subprocess.run(
        command,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        timeout=30,
    )

    # Support both newer and older Pillow versions.
    resampling = getattr(Image, "Resampling", Image)

    # Resize while preserving the original page aspect ratio.
    try:
        with Image.open(output_png) as img:
            img.thumbnail(
                (int(thumbscale), int(thumbscale)),
                resampling.LANCZOS,
            )
            img.save(output_png, "PNG")

    except Image.DecompressionBombError as err:
        raise OSError(
            "Rendered PDF page exceeds Pillow's image size limit"
        ) from err


class PDFThumbnailer(Thumbnailer):
    """Generate a PNG thumbnail from the first page of a PDF."""

    def is_supported(self, mime_type):
        return mime_type == "application/pdf"

    def run(self, mime_type, src_file, dest_file, size, rectangle):
        if not self.is_supported(mime_type):
            return False

        thumbscale = (
            THUMBSCALE_LARGE if size == SIZE_LARGE else THUMBSCALE
        )

        # Try Ghostscript first, then Poppler.
        renderers = (
            ("Ghostscript", find_ghostscript, render_ghostscript),
            ("Poppler", find_pdftoppm, render_poppler),
        )

        for name, find_executable, render in renderers:
            executable = find_executable()

            if not executable:
                continue

            try:
                # Create temporary output on the destination filesystem
                # so os.replace() can perform an atomic replacement.
                dest_dir = os.path.dirname(os.path.abspath(dest_file))

                with tempfile.TemporaryDirectory(dir=dest_dir) as temp_dir:
                    output_prefix = os.path.join(temp_dir, "pdf-thumb")
                    output_png = output_prefix + ".png"

                    render(
                        executable,
                        src_file,
                        output_prefix,
                        thumbscale,
                    )

                    os.replace(output_png, dest_file)

                LOG.debug("PDF thumbnail generated using %s", name)
                return True

            except (OSError, subprocess.SubprocessError, ImportError) as err:
                LOG.warning(
                    "PDF thumbnail generation using %s failed: %s",
                    name, err,
                )

        LOG.warning(
            "PDF thumbnail could not be generated using "
            "Ghostscript or Poppler. Check that at least one "
            "renderer is installed and working correctly."
        )
        return False
