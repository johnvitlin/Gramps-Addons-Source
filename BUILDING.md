# PDF Thumbnailer — Development and Build Instructions

## 1. Repository and directory structure

PDF Thumbnailer is developed independently of Dynamic Web Extended (DWE), although both addons are distributed through the same DWE-Addons repository.

### 1.1 Master development repository

The master development repository is located at:

`~/PDFThumbnailer/`

This repository contains:

| File | Purpose |
|---|---|
| `PDFThumbnailer.py` | Master Python source |
| `PDFThumbnailer.gpr.py` | Master addon registration |
| `README.md` | Master user documentation |
| `license-gpl-2.0.txt` | Software licence |
| `BUILDING.md` | Development and build instructions |
| `MANIFEST` | Master packaging manifest |
| `.gitignore` | Git exclusion rules |

All source code and documentation changes should originate in this repository.

The development repository is deliberately located outside the Gramps plugins directories to prevent it from being overwritten when installing or updating the addon through the Gramps Addon Manager.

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

`~/GrampsAddonBuild/DWE-Addons/`

The GitHub repository is:

https://github.com/johnvitlin/DWE-Addons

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
cd ~/PDFThumbnailer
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
cp ~/PDFThumbnailer/PDFThumbnailer.py PDFThumbnailer/
cp ~/PDFThumbnailer/PDFThumbnailer.gpr.py PDFThumbnailer/
cp ~/PDFThumbnailer/README.md PDFThumbnailer/
cp ~/PDFThumbnailer/license-gpl-2.0.txt PDFThumbnailer/
cp ~/PDFThumbnailer/MANIFEST PDFThumbnailer/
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
cp ~/PDFThumbnailer/PDFThumbnailer.py PDFThumbnailer/
cp ~/PDFThumbnailer/PDFThumbnailer.gpr.py PDFThumbnailer/
cp ~/PDFThumbnailer/README.md PDFThumbnailer/
cp ~/PDFThumbnailer/license-gpl-2.0.txt PDFThumbnailer/
cp ~/PDFThumbnailer/MANIFEST PDFThumbnailer/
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

### Gramps 5.2

```bash
GRAMPSPATH=../gramps /c/msys64/mingw64/bin/python.exe \
    make.py gramps52 listing PDFThumbnailer
```

### Gramps 6.0

```bash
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
- Correct author.
- Correct archive filename.
- Correct documentation URL.

The documentation URL should be:

`https://github.com/johnvitlin/DWE-Addons/blob/main/PDFThumbnailer/README.md`

This URL is stored in the listing's `"h"` field.

Until automatic generation of this field is implemented in the registration file, it may need to be added manually.

Ensure that the existing Dynamic Web Extended listing entries remain unchanged.

Commit the packaging changes locally on each packaging branch.

## 7. Preparing the distribution repository

Copy the generated archives and English listings into the local distribution repository:

```bash
cd ~/GrampsAddonBuild

cp addons/gramps52/download/PDFThumbnailer.addon.tgz DWE-Addons/gramps52/download/
cp addons/gramps52/listings/addons-en.json DWE-Addons/gramps52/listings/

cp addons/gramps60/download/PDFThumbnailer.addon.tgz DWE-Addons/gramps60/download/
cp addons/gramps60/listings/addons-en.json DWE-Addons/gramps60/listings/

cp ~/PDFThumbnailer/README.md DWE-Addons/PDFThumbnailer/
```

Review the changes:

```bash
cd ~/GrampsAddonBuild/DWE-Addons

git status --short
git diff --check
git diff --stat
git diff -- gramps52/listings/addons-en.json
git diff -- gramps60/listings/addons-en.json
```

Do not publish the distribution files until installation testing has been completed.

## 8. Testing installation through Gramps Addon Manager

Use the local distribution repository to test installation before publishing the release.

Configure the Addon Manager with the appropriate local addon project URL.

**Gramps 5.2**

`file:///C:/Users/john2/GrampsAddonBuild/DWE-Addons/gramps52`

**Gramps 6.0**

`file:///C:/Users/john2/GrampsAddonBuild/DWE-Addons/gramps60`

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

Poppler must be installed for thumbnail generation to operate.

## 9. Publishing a release

After successful testing of both packages, commit the distribution files:

```bash
cd ~/GrampsAddonBuild/DWE-Addons

git add gramps52/download/PDFThumbnailer.addon.tgz
git add gramps52/listings/addons-en.json
git add gramps60/download/PDFThumbnailer.addon.tgz
git add gramps60/listings/addons-en.json
git add PDFThumbnailer/README.md

git diff --cached --check
git diff --cached --stat
```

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

`https://raw.githubusercontent.com/johnvitlin/DWE-Addons/main/gramps52`

**Gramps 6.0**

`https://raw.githubusercontent.com/johnvitlin/DWE-Addons/main/gramps60`

Perform a final installation or update check using the public addon project URLs.

## 10. Updating the README independently of an addon release

The README may be updated more frequently than the addon itself.

Make documentation changes in the master development repository:

```bash
cd ~/PDFThumbnailer

git diff -- README.md
git add README.md
git diff --cached --check
git commit -m "Update PDF Thumbnailer documentation"
```

Copy the updated README into the distribution repository:

```bash
cp ~/PDFThumbnailer/README.md \
   ~/GrampsAddonBuild/DWE-Addons/PDFThumbnailer/README.md
```

Review and publish the changes:

```bash
cd ~/GrampsAddonBuild/DWE-Addons

git diff -- README.md PDFThumbnailer/README.md
git add PDFThumbnailer/README.md
git diff --cached --check
git commit -m "Update PDF Thumbnailer documentation"
git push origin main
```

It is not necessary to increment the addon version, regenerate the listings or rebuild the addon archives for documentation-only changes.

The updated README will be included in both addon archives when the next release is prepared.

## 11. Outstanding items following release 0.1.0

The initial development repository was established after the publication of PDF Thumbnailer 0.1.0.

The more complete Gramps 5.2 source files were adopted as the master files.

The following items should be addressed before the next release:

- Use the master Python source for both Gramps versions.
- Include the copyright and GPL headers in both packages.
- Use the correct author in both registration files.
- Include the improved Poppler directory-search error handling in both packages.
- Include the improved warning message when Poppler cannot be located.
- Investigate adding `help_url` to the registration file to generate the documentation link automatically.
- Test the unified source under both Gramps versions.
- Obtain testing feedback from Linux and macOS users.

Release 0.1.0 was successfully installed and tested using Gramps 5.2.3 and Gramps 6.0.8 on Windows 10.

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
- [ ] Copy the archives, listings and README into the distribution repository.
- [ ] Test installation through the local addon projects.
- [ ] Commit and publish the distribution files.
- [ ] Verify installation through the public addon projects.
- [ ] Tag the release in the master development repository.
- [ ] Announce the release if appropriate.