# PDF Thumbnailer for Gramps

PDF Thumbnailer is a Gramps addon that generates thumbnail images for PDF media files.

Instead of displaying a generic document icon, Gramps can display a thumbnail of the first page of a PDF document.

PDF Thumbnailer uses Ghostscript as its preferred PDF renderer, with Poppler available as an optional alternative and automatic fallback.

![Example of a PDF thumbnail in Gramps](images/pdf-thumbnail-example.png)

*Example of a PDF thumbnail generated in Gramps.*

## Features

- Generates a PNG thumbnail from the first page of a PDF.
- Supports normal and large thumbnail sizes used by Gramps.
- Preserves the aspect ratio of the original PDF page.
- Uses Ghostscript as the preferred PDF renderer.
- Automatically falls back to Poppler if Ghostscript is unavailable or fails.
- Automatically searches for rendering executables on Windows, Linux and macOS.
- Supports optional configuration of renderer executable paths.
- Caches discovered executable paths to avoid repeated searches.
- Generates temporary rendering files on the same filesystem as the destination thumbnail.
- Supports Gramps 5.2 and 6.0.

## What's new in version 0.1.2

This release focuses on cross-platform compatibility,
following feedback from Linux and macOS users.

- Fixed thumbnail generation when the temporary directory
  and destination thumbnail are on different filesystems.
- Improved automatic discovery of Ghostscript and Poppler
  on macOS, including Homebrew and MacPorts installations.
- Added automatic discovery of Ghostscript in standard
  Windows installation directories.
- Added numerical version ordering when searching multiple
  Windows Ghostscript installations.
- Added an optional, version-specific configuration file
  (`pdfthumbnailer.ini`) for specifying renderer executable
  paths.
- Improved support for renderer environment variables
  and diagnostic logging.
- Improved compatibility with Gramps addon registration
  and translation handling.

This release also introduces automated unit tests,
standalone rendering integration tests and a
cross-filesystem regression test in the source repository.

## Requirements

- Gramps 5.2 or 6.0.
- Ghostscript and the Pillow Python imaging library (recommended), or Poppler as an alternative.

Ghostscript is a widely used, open-source interpreter and renderer for PostScript and PDF documents. It is available for Windows, Linux and macOS.

**Ghostscript and Pillow are already included in the tested Windows Gramps AIO64 installations (5.2.3 and 6.0.8). Users of these installations do not need to install any additional software.**

Neither Ghostscript nor Poppler is included with this addon.

Only one working rendering method is required. There is no need to install Poppler if Ghostscript and Pillow are available and working correctly.

## Installing PDF Thumbnailer

PDF Thumbnailer is available for Gramps 5.2 and Gramps 6.0 and can be installed through the Gramps Addon Manager.

To install:

1. Open Gramps and select **Edit → Addon Manager**.

2. Add a new addon project (you could name it Gramps-Addons) and use the URL appropriate to your Gramps version:

   **Gramps 5.2**

   `https://raw.githubusercontent.com/johnvitlin/Gramps-Addons/main/gramps52`

   **Gramps 6.0**

   `https://raw.githubusercontent.com/johnvitlin/Gramps-Addons/main/gramps60`

   Note: If you have already configured the Gramps-Addons project for another addon, you do not need to add it again.

3. Ensure the addon project is enabled and refresh the available addons.

4. Find **PDF Thumbnailer** in the addon list and install it.

5. Restart Gramps to activate PDF Thumbnailer.

PDF Thumbnailer is an independent addon and does not require Dynamic Web Extended (DWE) or any other third-party Gramps addon to be installed.

## Installing Ghostscript (if required)

Ghostscript may already be available within your Gramps installation or installed on your system.

If PDF Thumbnailer is working correctly, no further installation is required.

### Windows

Ghostscript is included in the tested Windows Gramps AIO64
installations (5.2.3 and 6.0.8). PDF Thumbnailer automatically
locates the bundled Ghostscript executable without requiring
any additional configuration.

If Ghostscript is not available in your Gramps installation,
it can be downloaded from the official Ghostscript website:

**[Ghostscript Downloads](https://ghostscript.com/releases/)**

PDF Thumbnailer searches the PATH accessible to Gramps for
the following Ghostscript executables, in order:

- `gswin64c.exe`
- `gswin32c.exe`
- `gs.exe`

The search order gives precedence to the executable name
rather than its location on the PATH. Consequently, a
separately installed 64-bit Ghostscript may be selected
in preference to a 32-bit Ghostscript bundled with Gramps.
Both installations can be used successfully by PDF Thumbnailer.

If Ghostscript is not found on the PATH, PDF Thumbnailer
also searches the standard Ghostscript installation
directories under:

- `C:\Program Files\gs`
- `C:\Program Files (x86)\gs`

Version-numbered installation subdirectories are supported.

It is therefore normally unnecessary to modify the system PATH
after installing Ghostscript in a standard location.

If Ghostscript is installed elsewhere and cannot be found
automatically, see **Optional renderer configuration** below.

Restart Gramps after installing Ghostscript or changing
its configuration.

### Linux

Ghostscript is available through the package managers of major Linux distributions and may already be installed.

To check whether Ghostscript is available, open a terminal and run:

```bash
gs --version
```

If required, install Ghostscript using your distribution's package manager.

For example:

**Ubuntu, Debian and Linux Mint**

```bash
sudo apt install ghostscript
```

**Fedora**

```bash
sudo dnf install ghostscript
```

**Arch Linux**

```bash
sudo pacman -S ghostscript
```

Ensure that the `gs` executable is available on the `PATH` accessible to Gramps.

### macOS

Ghostscript can be installed using a package manager such as Homebrew or MacPorts.

**Homebrew**

```bash
brew install ghostscript
```

**MacPorts**

```bash
sudo port install ghostscript
```

PDF Thumbnailer first searches the PATH accessible to Gramps.

If Ghostscript is not found on the PATH, PDF Thumbnailer
also searches the following standard installation directories:

- `/opt/homebrew/bin` (Homebrew on Apple Silicon)
- `/usr/local/bin` (Homebrew on Intel Macs)
- `/opt/local/bin` (MacPorts)

Applications launched from the graphical desktop may have a
different PATH from applications launched from a terminal.

Searching these additional directories allows PDF Thumbnailer
to locate Ghostscript even when the graphical application
does not inherit the terminal's PATH.

If Ghostscript is installed elsewhere and cannot be found
automatically, see **Optional renderer configuration** below.

Restart Gramps after installing Ghostscript or changing
its configuration.

### Pillow

PDF Thumbnailer uses the Pillow Python imaging library to resize images generated by Ghostscript to the thumbnail dimensions required by Gramps.

Pillow must be available within the Python environment used by Gramps. It is already included in the tested Windows Gramps AIO64 installations.

If Pillow is not available, PDF Thumbnailer will attempt to use Poppler instead.

## Using PDF Thumbnailer

PDF Thumbnailer is registered as a startup addon and is activated when Gramps starts.

PDF Thumbnailer runs automatically when Gramps requests a thumbnail for a PDF media object. No additional activation is required.

When generating a thumbnail, PDF Thumbnailer:

1. Attempts to locate Ghostscript and render the first page of the PDF.
2. Resizes the rendered image to the thumbnail dimensions required by Gramps, preserving the original page aspect ratio.
3. Attempts to use Poppler (if it is installed) if Ghostscript is unavailable or the Ghostscript rendering process fails.

If neither rendering method is available or successful, Gramps will continue displaying its normal document icon.

Gramps caches generated thumbnails, so PDF Thumbnailer does not need to render the PDF each time its thumbnail is displayed.

## Poppler — optional alternative

Poppler is a free, open-source PDF rendering library and collection of utilities used to read, process and convert PDF documents. PDF Thumbnailer uses its `pdftoppm` utility to generate thumbnail images.

Poppler is an alternative renderer for systems where Ghostscript or Pillow is unavailable, and as an automatic fallback if Ghostscript cannot successfully generate a thumbnail.

Poppler does not require Pillow.

**Installing Poppler is optional if Ghostscript is working correctly.**

### Installing Poppler on Windows

Poppler is available as a prebuilt Windows package from the following GitHub repository:

**[Poppler for Windows — Latest Release](https://github.com/oschwartz10612/poppler-windows/releases/latest)**

To install Poppler:

1. Open the link above and download the ZIP archive from the latest release.
2. Extract the archive to a suitable directory, such as `C:\Poppler`, or one of the locations listed below.
3. Locate `pdftoppm.exe`, normally found in the `Library\bin` subdirectory.
4. Restart Gramps.

PDF Thumbnailer automatically searches several common installation directories, including:

- `C:\Poppler`
- `C:\Program Files\Poppler`
- `C:\Program Files (x86)\Poppler`
- `C:\Tools\Poppler`
- `%LOCALAPPDATA%\Poppler`

Both direct installations and version-numbered subdirectories are supported. The addon also searches the system `PATH`.

If Poppler is installed elsewhere and cannot be found automatically,
see **Optional renderer configuration** below.

### Installing Poppler on Linux

Install Poppler using your distribution's package manager. Ensure that `pdftoppm` is available on the `PATH` accessible to Gramps.

### Installing Poppler on macOS

Poppler can be installed using a package manager such as
Homebrew or MacPorts.

**Homebrew**

    brew install poppler

**MacPorts**

    sudo port install poppler

PDF Thumbnailer first searches the PATH accessible to Gramps
for the `pdftoppm` executable.

If the executable is not found on the PATH, PDF Thumbnailer
also searches the following standard installation directories:

- `/opt/homebrew/bin`
- `/usr/local/bin`
- `/opt/local/bin`

This additional search is particularly useful when Gramps
is launched from the graphical desktop.

If Poppler is installed elsewhere and cannot be found
automatically, see **Optional renderer configuration** below.

## Optional renderer configuration

PDF Thumbnailer automatically searches for Ghostscript and Poppler. In most installations, no additional configuration is required.

However, if a rendering executable is installed in a non-standard location, its full path can be specified using an optional configuration file or an environment variable.

### Configuration file

Create a plain text file named `pdfthumbnailer.ini` in the version-specific Gramps configuration directory.

For example, on Windows, the usual locations are:

- Gramps 5.2: `%APPDATA%\gramps\gramps52\pdfthumbnailer.ini`
- Gramps 6.0: `%APPDATA%\gramps\gramps60\pdfthumbnailer.ini`

On Linux and macOS, use the corresponding version-specific Gramps configuration directory for your installation.

The configuration file is separate for each Gramps version, allowing different renderer configurations to be used with Gramps 5.2 and Gramps 6.0.

The file is not created automatically by PDF Thumbnailer.

An example configuration file for Windows is:

```ini
[paths]
gs = C:/Program Files/gs/gs10.07.0/bin/gswin64c.exe
pdftoppm = C:/Tools/Poppler/poppler-26.09.0/Library/bin/pdftoppm.exe
```

An example configuration file for macOS is:

```ini
[paths]
gs = /opt/homebrew/bin/gs
pdftoppm = /opt/homebrew/bin/pdftoppm
```

An example configuration file for Linux is:

```ini
[paths]
gs = /usr/bin/gs
pdftoppm = /usr/bin/pdftoppm
```

These paths are examples only. Use the actual executable paths appropriate to your installation.

- Either or both executable paths may be specified.
- Use full executable paths, including the executable filename.
- Paths containing spaces do not require quotation marks.
- A leading `~` is supported for paths relative to the user's home directory.
- Omitted or empty settings allow normal automatic discovery.

Restart Gramps after creating or modifying the configuration file.

### Environment variables

Alternatively, advanced users can specify executable paths using the following environment variables:

| Environment variable | Executable |
|---|---|
| `PDFTHUMBNAILER_GS` | Ghostscript |
| `PDFTHUMBNAILER_PDFTOPPM` | Poppler's `pdftoppm` |

These environment variables must be accessible to the Gramps process.

Environment variables take precedence over settings in the configuration file.

Restart Gramps after changing these settings.

### Executable discovery order

For each renderer, PDF Thumbnailer searches for its executable in the following order:

1. The corresponding environment variable, if specified.
2. The corresponding setting in `pdfthumbnailer.ini`, if specified.
3. The PATH accessible to Gramps.
4. Additional platform-specific installation directories, where applicable.

If a configured executable cannot be found or is not executable, PDF Thumbnailer logs a warning and continues searching.

If the configuration file cannot be read or contains invalid syntax, PDF Thumbnailer logs a warning and continues using automatic executable discovery.

The discovered executable paths and configuration are cached during the Gramps session to avoid repeated searches.

### Renderer preference

Specifying an executable path does not change the renderer preference.

Ghostscript remains the preferred renderer. Poppler is used if Ghostscript is unavailable or fails to generate a thumbnail.

Only one working rendering method is required.

## Troubleshooting

If PDF thumbnails are not being generated, check the following:

- PDF Thumbnailer has been installed and Gramps has been restarted.
- The PDF file is accessible and its media type is recognised as `application/pdf`.
- Ghostscript and Pillow are available within the Gramps environment, or Poppler is available as an alternative.
- Any required rendering executable can be located by PDF Thumbnailer.
- Any explicitly configured executable paths are correct.

Remember that the PATH available to Gramps may differ from
the PATH available in a terminal, particularly when Gramps
is launched from the graphical desktop.

If automatic executable discovery is unsuccessful, see
**Optional renderer configuration** above.

### Diagnostic logging

PDF Thumbnailer writes warning messages to the Gramps log
if a rendering attempt fails, a configured executable
cannot be found, or neither rendering method can generate
a thumbnail.

Additional diagnostic information can be obtained by
starting Gramps from a terminal with the following
command-line option:

```bash
gramps --debug=.thumbnail
```

On Windows, it may be necessary to specify the full path
to the Gramps executable.

The debug output includes:

- Successful loading of the optional configuration file, if present.
- The executable paths discovered for Ghostscript and Poppler.
- The PATH accessible to Gramps when an executable cannot be found.
- Which renderer successfully generated a thumbnail.

Gramps caches generated thumbnails. If a thumbnail already
exists in the cache, PDF Thumbnailer may not be called again
when the thumbnail is displayed.

For diagnostic testing, importing a copy of a PDF under
a different filename can help ensure that a new thumbnail
is generated.

## Tested environments

### Windows

PDF Thumbnailer has been successfully tested with:

- Gramps AIO64 5.2.3, including bundled Ghostscript 10.03.1.
- Gramps AIO64 6.0.8, including bundled Ghostscript 10.07.0.
- Separately installed Ghostscript 10.07.0.
- Separately installed Poppler 26.09.0.

Runtime testing within both Gramps versions has confirmed
successful thumbnail generation using both Ghostscript
and Poppler.

### Linux

PDF Thumbnailer version 0.1.1 has been reported to work
successfully on Fedora 45 with Gramps 6.0.8.

Feedback from Linux users identified a problem when temporary
rendering files and the destination thumbnail cache were
located on different filesystems.

The implementation has been revised to generate temporary
rendering files on the same filesystem as the destination
thumbnail.

The revised implementation has been successfully tested
on Ubuntu 22.04 LTS running under Windows Subsystem for
Linux (WSL 2), using:

- Python 3.10.12.
- Ghostscript 9.55.0.
- Poppler 22.02.0.
- Pillow 9.0.1.

The automated unit tests and standalone rendering integration
tests passed successfully.

Both Ghostscript and Poppler were discovered automatically
without additional configuration.

The original cross-filesystem error was intentionally reproduced, and
successful thumbnail generation using both renderers was
verified with the revised implementation.

Native Linux desktop testing of the revised implementation
is pending.

### macOS

Feedback from macOS users confirmed successful thumbnail
generation when Gramps was launched from a terminal, but
identified executable discovery problems when Gramps was
launched from the graphical desktop.

Additional automatic executable discovery locations and
optional renderer configuration have been implemented to
address these problems.

Native macOS testing of the revised implementation is pending.

### Automated testing

Automated unit tests, standalone rendering integration tests
and cross-filesystem integration tests cover:

- Renderer configuration files and environment variables.
- Executable discovery and search priorities.
- Simulated Windows, Linux and macOS executable discovery.
- Automatic fallback to Poppler.
- Handling of unavailable renderers and rendering failures.
- Normal and large thumbnail sizes.
- Preservation of the original page aspect ratio.
- Temporary directory placement and cleanup.
- Preservation of existing thumbnails when rendering fails.
- Thumbnail generation across different filesystems.

All automated unit tests and standalone rendering integration
tests passed on both Windows and Ubuntu Linux (WSL) during
development of the compatibility improvements.

The cross-filesystem integration tests also passed under WSL.

Further details of the development testing procedures are
available in BUILDING.md in the source repository.

Feedback from Linux and macOS users is particularly welcome.

## Licence

PDF Thumbnailer is free software distributed under the GNU General Public License, version 2 or later (GPL-2.0-or-later).

Copyright (C) 2026 John Vitlin.
