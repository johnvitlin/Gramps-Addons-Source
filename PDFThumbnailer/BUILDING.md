# PDF Thumbnailer — Development and Build Instructions

## 1. Repository and directory structure

PDF Thumbnailer is developed and distributed independently of Dynamic Web Extended (DWE).

The Gramps-Addons-Source and Gramps-Addons repositories provide a shared development and distribution arrangement for PDF Thumbnailer and any future smaller Gramps addons. Dynamic Web Extended retains its own development and distribution repositories.

### 1.1 Master development repository

The shared master development repository is located at:

`~/Gramps-Addons-Source/`

The GitHub repository is:

https://github.com/johnvitlin/Gramps-Addons-Source

Each addon has its own subdirectory within the repository.

The PDF Thumbnailer master files are located at:

`~/Gramps-Addons-Source/PDFThumbnailer/`

This directory contains:

| File | Purpose |
|---|---|
| `PDFThumbnailer.py` | Master Python source |
| `PDFThumbnailer.gpr.py` | Master addon registration |
| `README.md` | Master user documentation |
| `license-gpl-2.0.txt` | Software licence |
| `BUILDING.md` | Development and build instructions |
| `MANIFEST` | Master packaging manifest |

The repository-level `README.md` describes the available addons. The repository-level `.gitignore` contains Git exclusion rules applicable to all addons.

All PDF Thumbnailer source code and documentation changes should originate in its master development directory.

The development repository is deliberately located outside the Gramps plugins directories to prevent it from being overwritten when installing or updating an addon through the Gramps Addon Manager.

### 1.2 Packaging repository

The Gramps addon packaging repository is located at:

`~/GrampsAddonBuild/addons-source/`

The relevant branches are:

- `maintenance/gramps52`
- `maintenance/gramps60`

On each branch, the PDF Thumbnailer packaging files are located in:

`PDFThumbnailer/`

These are packaging copies, not master files.

The packaging repository is a local clone of the official Gramps addons-source repository. Local PDF Thumbnailer packaging commits are not pushed to the official repository.

### 1.3 Distribution repository

The distribution repository is located at:

`~/GrampsAddonBuild/Gramps-Addons/`

The GitHub repository is:

https://github.com/johnvitlin/Gramps-Addons

The relevant files are:

- `PDFThumbnailer/README.md`
- `gramps52/download/PDFThumbnailer.addon.tgz`
- `gramps52/listings/addons-en.json`
- `gramps60/download/PDFThumbnailer.addon.tgz`
- `gramps60/listings/addons-en.json`

The README in this repository is a published copy of the master README.

The addon listings also contain entries for Dynamic Web Extended. These entries must be preserved when updating PDF Thumbnailer.

### 1.4 Installed addon directories

The installed addon directories are:

**Gramps 5.2**

`~/AppData/Roaming/gramps/gramps52/plugins/PDFThumbnailer/`

**Gramps 6.0**

`~/AppData/Roaming/gramps/gramps60/plugins/PDFThumbnailer/`

These directories are used for running and testing the addon.

They are not development repositories and may be overwritten by the Gramps Addon Manager.

## 2. Development and testing

Make all source code changes in the master development repository:

```bash
cd ~/Gramps-Addons-Source/PDFThumbnailer
```

To test changes, close the relevant version of Gramps and copy the updated source files into its PDFThumbnailer plugins directory.

When testing with Gramps 6.0, ensure that the copied registration file specifies:

```python
gramps_target_version="6.0",
```

The master registration file should retain the Gramps 5.2 target.

Restart Gramps after copying the files.

PDF Thumbnailer is registered as a startup addon and is activated when Gramps starts.

Test using a PDF media object for which Gramps has not previously generated a thumbnail. An existing cached thumbnail may prevent the modified addon from being exercised.

Test both Gramps versions before preparing a release.

## 3. Version management

A single master version of `PDFThumbnailer.py` is maintained for both supported Gramps versions.

A single master registration file is also maintained.

The master registration file specifies:

```python
gramps_target_version="5.2",
```

When preparing the Gramps 6.0 package, change the target version in the packaging copy only.

Both packages should have the same addon version number.

Update the version number in the master registration file when preparing a new release.

Commit the completed source and documentation changes in the development repository before preparing the release packages.

## 4. Preparing the packaging files

### 4.1 Gramps 5.2

Select the Gramps 5.2 packaging branch:

```bash
cd ~/GrampsAddonBuild/addons-source

git switch maintenance/gramps52
git status --short --branch
```

Check for unexpected changes before proceeding.

Copy the master files:

```bash
cp ~/Gramps-Addons-Source/PDFThumbnailer/PDFThumbnailer.py PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/PDFThumbnailer.gpr.py PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/README.md PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/license-gpl-2.0.txt PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/MANIFEST PDFThumbnailer/
```

Confirm that the registration file specifies the intended addon version and Gramps target version.

The master `MANIFEST` file identifies the README for inclusion when using the standard Gramps build mechanism. It is copied unchanged into both packaging branches. The `MANIFEST` itself is not included in the distributed addon archives.

### 4.2 Gramps 6.0

After completing and committing the Gramps 5.2 packaging changes, select the Gramps 6.0 packaging branch:

```bash
git switch maintenance/gramps60
git status --short --branch
```

Copy the same master files:

```bash
cp ~/Gramps-Addons-Source/PDFThumbnailer/PDFThumbnailer.py PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/PDFThumbnailer.gpr.py PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/README.md PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/license-gpl-2.0.txt PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/MANIFEST PDFThumbnailer/
```

Edit the packaging copy of `PDFThumbnailer.gpr.py` to specify:

```python
gramps_target_version="6.0",
```

Do not change the master registration file.

Confirm that the addon version is identical to that used for the Gramps 5.2 package.

## 5. Building the addon archives

The standard Gramps `make.py build` command can increment the addon version number.

To retain explicit control of the version number, the initial PDF Thumbnailer release used Python's `tarfile` module to create the addon archives.

### 5.1 Gramps 5.2 archive

With the Gramps 5.2 packaging branch selected, run the following from the addons-source repository:

```bash
python - <<'PY'
import tarfile

archive = "../addons/gramps52/download/PDFThumbnailer.addon.tgz"

files = [
    "PDFThumbnailer/PDFThumbnailer.gpr.py",
    "PDFThumbnailer/PDFThumbnailer.py",
    "PDFThumbnailer/license-gpl-2.0.txt",
    "PDFThumbnailer/README.md",
]

with tarfile.open(archive, "w:gz") as tar:
    for filename in files:
        tar.add(filename)

print("Created:", archive)
PY
```

Verify the archive contents:

```bash
tar -tzf ../addons/gramps52/download/PDFThumbnailer.addon.tgz
```

### 5.2 Gramps 6.0 archive

With the Gramps 6.0 packaging branch selected, use the same procedure, replacing `gramps52` in the archive path with `gramps60`.

Verify the contents:

```bash
tar -tzf ../addons/gramps60/download/PDFThumbnailer.addon.tgz
```

Each archive should contain the four required files.

Verify the version and Gramps target in the registration file inside each archive.

## 6. Generating addon listings

Generate the listing for each Gramps version while its corresponding packaging branch is selected.

Run the following commands from the packaging repository:

```bash
cd ~/GrampsAddonBuild/addons-source
```

### Gramps 5.2

```bash
git switch maintenance/gramps52

GRAMPSPATH=../gramps /c/msys64/mingw64/bin/python.exe \
    make.py gramps52 listing PDFThumbnailer
```

### Gramps 6.0

```bash
git switch maintenance/gramps60

GRAMPSPATH=../gramps /c/msys64/mingw64/bin/python.exe \
    make.py gramps60 listing PDFThumbnailer
```

The generated English listings are located at:

- `../addons/gramps52/listings/addons-en.json`
- `../addons/gramps60/listings/addons-en.json`

Check the PDF Thumbnailer entries for:

- Correct addon name and identifier.
- Correct addon version.
- Correct Gramps target version.
- Correct archive filename.

The unique addon identifier is `pdfthumbnailer`.

The generated listings may contain entries for other addons, including Dynamic Web Extended. These listings must not be copied directly into the distribution repository.

The documentation URL is set when preparing the distribution listing, as described in Section 7.

Commit the packaging changes locally on each packaging branch before switching to the other branch. Do not push these commits to the official Gramps addons-source repository.

## 7. Preparing the distribution repository

The distribution repository contains the downloadable addon archives, addon listings and published user documentation.

It may contain multiple independently maintained addons. When releasing PDF Thumbnailer, only its own listing entries, archives and documentation should be updated.

### 7.1 Copy the addon archives and README

From Git Bash, run:

```bash
cd ~/GrampsAddonBuild

mkdir -p Gramps-Addons/gramps52/download
mkdir -p Gramps-Addons/gramps60/download
mkdir -p Gramps-Addons/PDFThumbnailer

cp addons/gramps52/download/PDFThumbnailer.addon.tgz \
   Gramps-Addons/gramps52/download/

cp addons/gramps60/download/PDFThumbnailer.addon.tgz \
   Gramps-Addons/gramps60/download/

cp ~/Gramps-Addons-Source/PDFThumbnailer/README.md \
   Gramps-Addons/PDFThumbnailer/
```

### 7.2 Update the distribution listings

The shared development repository contains a Python utility:

`~/Gramps-Addons-Source/tools/update_listing.py`

This utility extracts an individual addon entry from a generated listing and adds or updates that entry in the distribution listing.

It:

- Creates the destination listing if it does not already exist.
- Identifies the addon using its unique identifier.
- Adds a new entry or replaces an existing entry.
- Preserves all other addon entries and their order.
- Sets the documentation URL when supplied.
- Rejects missing or duplicate matching addon entries.
- Writes the updated listing to a temporary file before replacing the destination file.

Run the following commands from the shared development repository:

```bash
cd ~/Gramps-Addons-Source
```

**Gramps 5.2**

```bash
python tools/update_listing.py \
  ~/GrampsAddonBuild/addons/gramps52/listings/addons-en.json \
  ~/GrampsAddonBuild/Gramps-Addons/gramps52/listings/addons-en.json \
  pdfthumbnailer \
  --help-url "https://github.com/johnvitlin/Gramps-Addons/blob/main/PDFThumbnailer/README.md"
```

**Gramps 6.0**

```bash
python tools/update_listing.py \
  ~/GrampsAddonBuild/addons/gramps60/listings/addons-en.json \
  ~/GrampsAddonBuild/Gramps-Addons/gramps60/listings/addons-en.json \
  pdfthumbnailer \
  --help-url "https://github.com/johnvitlin/Gramps-Addons/blob/main/PDFThumbnailer/README.md"
```

The documentation URL is stored in the listing's `"h"` field and provides the documentation link in the Gramps Addon Manager.

The utility creates the destination listings directories if necessary.

It is safe to repeat these commands. An existing entry for PDF Thumbnailer is updated rather than duplicated.

### 7.3 Verify the distribution files

Review the changes:

```bash
cd ~/GrampsAddonBuild/Gramps-Addons

git status --short
git diff --check
git diff --stat

git diff -- gramps52/listings/addons-en.json
git diff -- gramps60/listings/addons-en.json
```

Inspect the complete listings:

```bash
cat gramps52/listings/addons-en.json
cat gramps60/listings/addons-en.json
```

Confirm that:

- Both listings contain the correct PDF Thumbnailer version.
- Each listing specifies the correct Gramps target version.
- The archive filenames are correct.
- Both documentation URLs are correct.
- Other addon entries remain unchanged.
- Dynamic Web Extended has not been inadvertently included.
- Both addon archives and the published README are present.

Do not publish the distribution files until installation testing has been completed.

## 8. Testing installation through Gramps Addon Manager

Use the local distribution repository to test installation before publishing the release.

Configure the Addon Manager with the appropriate local addon project URL.

**Gramps 5.2**

`file:///C:/Users/john2/GrampsAddonBuild/Gramps-Addons/gramps52`

**Gramps 6.0**

`file:///C:/Users/john2/GrampsAddonBuild/Gramps-Addons/gramps60`

For each Gramps version:

1. Open Gramps and the Addon Manager.
2. Enable the appropriate local addon project.
3. Refresh the available addons.
4. Confirm that PDF Thumbnailer appears with the intended version.
5. Install or update PDF Thumbnailer.
6. Close and restart Gramps.
7. Add a new PDF media object.
8. Confirm that a thumbnail of the first page is generated.
9. Confirm that the addon documentation link is correct.

If necessary, test a clean installation by removing the installed PDF Thumbnailer addon before reinstalling it.

The master development repository is outside the Gramps plugins directories and is unaffected by this procedure.

**Rendering**

- Ghostscript and Pillow are the recommended dependencies for thumbnail
generation. Both are included in the tested Windows Gramps AIO64
installations (5.2.3 and 6.0.8).

- Poppler is an **optional** alternative and automatic fallback if Ghostscript
is unavailable or fails.

Only one working rendering method is required. See the addon README
for installation and configuration instructions.

## 9. Publishing a release

After successful testing of both packages, commit the distribution files:

```bash
cd ~/GrampsAddonBuild/Gramps-Addons

git add gramps52/download/PDFThumbnailer.addon.tgz
git add gramps52/listings/addons-en.json
git add gramps60/download/PDFThumbnailer.addon.tgz
git add gramps60/listings/addons-en.json
git add PDFThumbnailer/README.md
git add README.md

git diff --cached --check
git diff --cached --stat
```

Note that the distribution repository contains two README files:

- `PDFThumbnailer/README.md` — the addon-specific README, which
  contains installation, configuration and usage instructions for
  PDF Thumbnailer.
- `README.md` — the repository-level README, which describes the
  repository and lists the available addons.

The addon-specific README is copied from the master development
repository. The repository-level README is maintained separately
and should be reviewed and updated if necessary when publishing
a release.

Commit the changes using a message identifying the PDF Thumbnailer release version.

Then publish:

```bash
git push origin main
```

Confirm that the repository is clean and synchronized:

```bash
git status --short --branch
git log -1 --oneline
```

The public addon project URLs are:

**Gramps 5.2**

`https://raw.githubusercontent.com/johnvitlin/Gramps-Addons/main/gramps52`

**Gramps 6.0**

`https://raw.githubusercontent.com/johnvitlin/Gramps-Addons/main/gramps60`

Perform a final installation or update check using the public addon project URLs.

## 10. Updating the README independently of an addon release

The README may be updated more frequently than the addon itself.

Make documentation changes in the master development repository:

```bash
cd ~/Gramps-Addons-Source/PDFThumbnailer

git diff -- README.md
git add README.md
git diff --cached --check
git commit -m "Update PDF Thumbnailer documentation"
```

Copy the updated README into the distribution repository:

```bash
cp ~/Gramps-Addons-Source/PDFThumbnailer/README.md \
   ~/GrampsAddonBuild/Gramps-Addons/PDFThumbnailer/README.md
```

Review and publish the changes:

```bash
cd ~/GrampsAddonBuild/Gramps-Addons

git diff -- README.md PDFThumbnailer/README.md
git add PDFThumbnailer/README.md
git diff --cached --check
git commit -m "Update PDF Thumbnailer documentation"
git push origin main
```

It is not necessary to increment the addon version, regenerate the listings or rebuild the addon archives for documentation-only changes.

The updated README will be included in both addon archives when the next release is prepared.

## 11. Development following release 0.1.0

The initial development repository was established after the publication of PDF Thumbnailer 0.1.0.

The more complete Gramps 5.2 source files were adopted as the master files.

### Improvements implemented for release 0.1.1

- Unified Python source for Gramps 5.2 and 6.0.
- Copyright and GPL headers in the master source and registration files.
- Correct author information in the master registration file.
- Improved Poppler directory-search error handling.
- Ghostscript support as the preferred PDF renderer.
- Automatic fallback to Poppler when Ghostscript is unavailable or fails.
- Compatibility with older and newer Pillow resampling interfaces.
- Handling of Pillow's `DecompressionBombError`, allowing fallback to Poppler.
- Improved diagnostic logging and warning messages.
- Updated documentation covering Ghostscript and optional Poppler installation.

### Testing

Release 0.1.0 was successfully installed and tested using Gramps 5.2.3 and Gramps 6.0.8 on Windows 10.

The unified source for release 0.1.1 has been successfully tested under both Gramps versions, including Ghostscript and Poppler rendering, automatic renderer fallback, normal and large thumbnail sizes, and preservation of the original page aspect ratio.

Additional testing included simulated renderer failures, unavailable dependencies, Pillow image size limit exception handling and thumbnail generation from large PDF documents.

### Outstanding items

- Verify that both release packages contain the unified source, copyright and GPL headers, and correct author information.
- Consider adding `help_url` to the registration file so that the standard Gramps listing generator includes the documentation URL. This is not essential because the shared `update_listing.py` utility currently sets the URL when preparing the distribution listings.
- Obtain testing feedback from Linux and macOS users.

Linux and macOS testing has not yet been completed.

## 12. Release checklist

- [ ] Complete source code changes in the master development repository.
- [ ] Update the master README if necessary.
- [ ] Test with Gramps 5.2 and Gramps 6.0.
- [ ] Update the addon version.
- [ ] Commit the master source and documentation.
- [ ] Prepare the Gramps 5.2 packaging files.
- [ ] Build the Gramps 5.2 archive and generate its listing.
- [ ] Commit the Gramps 5.2 packaging changes locally.
- [ ] Prepare the Gramps 6.0 packaging files.
- [ ] Build the Gramps 6.0 archive and generate its listing.
- [ ] Commit the Gramps 6.0 packaging changes locally.
- [ ] Verify both archives and listings.
- [ ] Confirm that the DWE listing entries are unchanged.
- [ ] Copy the archives, update the listings and copy the addon README into the distribution repository.
- [ ] Update the distribution repository root README if necessary.
- [ ] Test installation through the local addon projects.
- [ ] Commit and publish the distribution files.
- [ ] Verify installation through the public addon projects.
- [ ] Tag the release in the master development repository.
- [ ] Announce the release if appropriate.