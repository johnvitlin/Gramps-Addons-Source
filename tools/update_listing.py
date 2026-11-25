#
# Gramps Addons - Distribution listing update utility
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

"""Update an individual addon entry in a distribution listing."""

import argparse
import json
from pathlib import Path

# How the utility works
# The utility is deliberately generic, with no references to PDF Thumbnailer or DWE hard-coded into it.
# Argument	Purpose
# source	Existing or generated JSON listing
# destination	Distribution JSON listing
# addon_id	Unique addon identifier
# --help-url	Optional replacement documentation URL

# It also includes several safeguards:
# - Rejects invalid JSON listing structures.
# - Rejects missing or duplicate entries for the specified addon.
# - Preserves other addon entries and their order.
# - Writes to a temporary file before replacing the destination listing.

def read_listing(path):
    """Read and validate an addon listing."""
    with path.open(encoding="utf-8") as file:
        entries = json.load(file)

    if not isinstance(entries, list):
        raise ValueError(f"Invalid listing format: {path}")

    if any(
        not isinstance(entry, dict) or "i" not in entry
        for entry in entries
    ):
        raise ValueError(f"Invalid addon entry: {path}")

    return entries


def update_listing(source, destination, addon_id, help_url=None):
    """Copy or update one addon entry, preserving other entries."""
    source_entries = read_listing(source)

    matches = [
        entry for entry in source_entries
        if entry["i"] == addon_id
    ]

    if len(matches) != 1:
        raise ValueError(
            f"Expected one entry for {addon_id}, "
            f"found {len(matches)} in {source}"
        )

    new_entry = matches[0].copy()

    if help_url:
        new_entry["h"] = help_url

    if destination.exists():
        entries = read_listing(destination)
    else:
        entries = []

    matching_indexes = [
        index for index, entry in enumerate(entries)
        if entry["i"] == addon_id
    ]

    if len(matching_indexes) > 1:
        raise ValueError(
            f"Duplicate entries for {addon_id} in {destination}"
        )

    if matching_indexes:
        entries[matching_indexes[0]] = new_entry
        action = "Updated"
    else:
        entries.append(new_entry)
        action = "Added"

    destination.parent.mkdir(parents=True, exist_ok=True)

    temporary = destination.with_suffix(".json.tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(entries, file, indent=2, ensure_ascii=False)
        file.write("\n")

    temporary.replace(destination)

    print(f"{action}: {new_entry['n']}")
    print(f"Version: {new_entry['v']}")
    print(f"Gramps target: {new_entry['g']}")
    print(f"Listing: {destination}")
    print(f"Total addon entries: {len(entries)}")


def main():
    """Process command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("addon_id")
    parser.add_argument("--help-url")

    args = parser.parse_args()

    try:
        update_listing(
            args.source,
            args.destination,
            args.addon_id,
            args.help_url,
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()