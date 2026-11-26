# Gramps Addons — Source

This repository contains the development source code and documentation for a collection of independently developed addons for Gramps.

Each addon is maintained in its own subdirectory, containing its source code, user documentation, licence and build instructions.

## Available addons

| Addon | Description | Supported Gramps versions |
|---|---|---|
| [PDF Thumbnailer](PDFThumbnailer/README.md) | Generates thumbnails of PDF media objects using Ghostscript or Poppler. | 5.2 and 6.0 |

## Installation

The installable addon packages and published user documentation are maintained in a separate distribution repository:

[Gramps-Addons](https://github.com/johnvitlin/Gramps-Addons)

Addons can be installed through the Gramps Addon Manager. Refer to the individual addon documentation for installation instructions and any additional software requirements.

## Development and packaging

Each addon directory contains its own `BUILDING.md` file describing the development, testing, packaging and release procedures.

### Shared development tools

The `tools/` directory contains utilities used to support addon development and distribution.

- `update_listing.py` — Adds or updates individual addon entries in distribution listings while preserving other addon entries.

## Related project

[Dynamic Web Extended (DWE)](https://github.com/johnvitlin/DWE-Addons) is maintained and distributed separately.

## Licensing

The shared development tools are licensed under the GNU General Public License, version 2 or later. See [GNU General Public License](license-gpl-2.0.txt).

Each addon includes its own licence information.