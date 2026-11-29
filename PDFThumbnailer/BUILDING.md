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
| `tests/test_pdfthumbnailer.py` | Thumbnail generation and renderer fallback unit tests |
| `tests/test_renderer_config.py` | Renderer configuration unit tests |
| `tests/test_renderer_discovery.py` | Executable discovery unit tests |
| `tests/check_pdf_rendering.py` | Standalone rendering integration tests |
| `tests/check_cross_filesystem.py` | Cross-filesystem integration regression test |

The test scripts are maintained in the master development
repository and are not included in the distributed addon
archives.

All Python test scripts include the same copyright and GPL
licence header as the main addon source.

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

When updating the addon listings, preserve any existing
entries for other addons.

### 1.4 Installed addon directories

The installed addon directories are:

**Gramps 5.2**

`~/AppData/Roaming/gramps/gramps52/plugins/PDFThumbnailer/`

**Gramps 6.0**

`~/AppData/Roaming/gramps/gramps60/plugins/PDFThumbnailer/`

These directories are used for normal operation of the addon.

For development and release testing, separate isolated Gramps
environments are recommended. See Section 2 for instructions.

They are not development repositories and may be overwritten by the Gramps Addon Manager.

## 2. Development and testing

### 2.1 Development workflow

Make all source code changes in the master development repository or a dedicated development branch or clone.

The normal master development directory is:

```bash
cd ~/Gramps-Addons-Source/PDFThumbnailer
```

Use the appropriate development directory when working in a separate clone.

Development testing should include:

- Automated unit tests.
- Standalone rendering integration tests.
- Runtime testing within Gramps 5.2 and Gramps 6.0.
- Independent testing of Ghostscript and Poppler.
- Installation testing through the Gramps Addon Manager before publication.

Use isolated Gramps environments wherever possible to avoid interfering with existing family trees, installed addons, configuration settings and thumbnail caches.

### 2.2 Automated unit tests

The `tests` directory contains the following unit test modules:

| Test module | Purpose |
|---|---|
| `test_renderer_config.py` | Configuration files, environment variables and configuration precedence |
| `test_renderer_discovery.py` | Executable discovery and platform-specific search locations |
| `test_pdfthumbnailer.py` | Thumbnail generation, renderer fallback, temporary files and error handling |

The tests use Python's standard `unittest` framework and mock external dependencies where appropriate.

The `tests` directory also contains standalone integration
test scripts:

- `check_pdf_rendering.py` — verifies thumbnail generation
  using actual Ghostscript and Poppler installations.
- `check_cross_filesystem.py` — verifies thumbnail generation
  across different filesystems and reproduces the original
  cross-filesystem replacement error.

These scripts are run independently of the unit test suite,
as described in Sections 2.3 and 2.10 respectively.

The tests require access to the Gramps Python modules and a Python environment with PyGObject (`gi`) installed.

On the Windows development system, use the MSYS2 MinGW64 Python environment and the local Gramps source repository.

From the PDFThumbnailer development directory, run:

```bash
PYTHONPATH="/c/Users/john2/GrampsAddonBuild/gramps" \
    /c/msys64/mingw64/bin/python.exe \
    -m unittest discover -s tests -p "test_*.py" -v
```

The local Gramps source repository used during compatibility development was on the `maintenance/gramps52` branch.

Warnings about unavailable translations or PyICU may appear when using the local Gramps source repository. These warnings did not prevent the PDF Thumbnailer tests from running successfully.

The unit tests do not require actual Ghostscript or Poppler installations.

During development of the cross-platform compatibility improvements, the complete unit test suite passed on both Windows and Ubuntu Linux running under Windows Subsystem for Linux (WSL).

Platform-specific discovery tests simulate Windows, Linux and macOS conditions. Platform simulation is isolated from Python's shared operating system modules to avoid interfering with native filesystem handling.

These simulated tests do not replace testing on the actual operating systems.

### 2.3 Standalone rendering integration tests

The script:

`tests/check_pdf_rendering.py`

tests actual PDF rendering independently of the Gramps graphical application.

Unlike the unit tests, these tests require working installations of both Ghostscript and Poppler, together with Pillow in the Python environment used to run the tests.

If Pillow is not installed in the MSYS2 MinGW64 Python environment, install it using:

```bash
pacman -S mingw-w64-x86_64-python-pillow
```

Run the integration tests from the PDFThumbnailer development directory:

```bash
PYTHONPATH="/c/Users/john2/GrampsAddonBuild/gramps" \
    /c/msys64/mingw64/bin/python.exe \
    tests/check_pdf_rendering.py \
    "C:/path/to/sample.pdf"
```

Replace the example PDF path with the actual path to a suitable test document.

The current integration test expects an A4 portrait PDF because it checks the aspect ratio against A4 page dimensions.

A multi-page PDF containing text and graphics is suitable for testing.

The script independently tests:

- Ghostscript — normal thumbnail.
- Ghostscript — large thumbnail.
- Poppler — normal thumbnail.
- Poppler — large thumbnail.

The tests check successful thumbnail generation, PNG image format, expected thumbnail dimensions, preservation of the page aspect ratio and cleanup of temporary rendering directories.

The generated thumbnail images are retained in a temporary test directory whose location is displayed by the script.

Inspect the images visually to confirm that the first page has been rendered correctly. Remove the temporary test directory when the images are no longer required.

All standalone rendering integration tests passed on both Windows and Ubuntu Linux (WSL) during development of the compatibility improvements.

Both renderers produced identical thumbnail dimensions on the two operating systems when using the same sample PDF.

### 2.4 Isolated Gramps runtime testing environments

Separate Gramps testing environments can be created without modifying the normal Gramps installation or its user data.

The following procedure has been tested on Windows 10 with Gramps AIO64 5.2.3 and 6.0.8.

Create the test directories:

```bash
mkdir -p ~/Gramps-PDF-Test/5.2
mkdir -p ~/Gramps-PDF-Test/6.0/cache
```

Close any running Gramps sessions before starting an isolated test session.

#### Gramps 5.2

Launch Gramps using:

```bash
GRAMPSHOME="C:/Users/john2/Gramps-PDF-Test/5.2" \
    "/c/Program Files/GrampsAIO64-5.2.3/gramps.exe"
```

The isolated directories include:

| Component | Directory relative to `Gramps-PDF-Test/5.2` |
|---|---|
| Configuration | `gramps/gramps52` |
| Plugins | `gramps/gramps52/plugins` |
| Family tree databases | `gramps/grampsdb` |
| Normal thumbnails | `gramps/thumb/normal` |
| Large thumbnails | `gramps/thumb/large` |

#### Gramps 6.0

Gramps 6.0 uses GLib to determine its cache directory.

Setting `GRAMPSHOME` alone does not isolate the thumbnail cache.

Use both `GRAMPSHOME` and `XDG_CACHE_HOME`:

```bash
GRAMPSHOME="C:/Users/john2/Gramps-PDF-Test/6.0" \
XDG_CACHE_HOME="C:/Users/john2/Gramps-PDF-Test/6.0/cache" \
    "/c/Program Files/GrampsAIO64-6.0.8/gramps.exe"
```

The isolated directories include:

| Component | Directory relative to `Gramps-PDF-Test/6.0` |
|---|---|
| Configuration | `gramps/gramps60` |
| Plugins | `gramps/gramps60/plugins` |
| Family tree databases | `gramps/grampsdb` |
| Normal thumbnails | `cache/gramps/thumb/normal` |
| Large thumbnails | `cache/gramps/thumb/large` |

On the tested Windows system, overriding `LOCALAPPDATA` did not change the cache directory returned by GLib, whereas `XDG_CACHE_HOME` worked correctly.

The environment variables specified in these commands apply only to the launched process and its child processes. No permanent changes to Windows environment variables are required.

When starting either isolated environment for the first time, confirm that Gramps opens with a fresh configuration and no existing family trees.

Verify that the expected isolated directories have been created before proceeding.

### 2.5 Installing development files into the isolated environments

Close the relevant Gramps session before copying the development files.

Run the following commands from the PDFThumbnailer development directory.

**Gramps 5.2**

```bash
TEST_PLUGIN="$HOME/Gramps-PDF-Test/5.2/gramps/gramps52/plugins/PDFThumbnailer"

mkdir -p "$TEST_PLUGIN"

cp PDFThumbnailer.py PDFThumbnailer.gpr.py "$TEST_PLUGIN/"
```

**Gramps 6.0**

```bash
TEST_PLUGIN="$HOME/Gramps-PDF-Test/6.0/gramps/gramps60/plugins/PDFThumbnailer"

mkdir -p "$TEST_PLUGIN"

cp PDFThumbnailer.py PDFThumbnailer.gpr.py "$TEST_PLUGIN/"
```

Change the target version in the isolated Gramps 6.0 registration file:

```bash
sed -i 's/gramps_target_version="5.2"/gramps_target_version="6.0"/' \
    "$TEST_PLUGIN/PDFThumbnailer.gpr.py"
```

Verify the target version:

```bash
grep gramps_target_version "$TEST_PLUGIN/PDFThumbnailer.gpr.py"
```

The master registration file must retain the Gramps 5.2 target.

PDF Thumbnailer is registered as a startup addon and is activated when Gramps starts.

Restart the appropriate isolated Gramps session after copying or modifying the addon files.

### 2.6 Runtime testing and diagnostic logging

Launch the isolated Gramps environment with diagnostic logging enabled.

**Gramps 5.2**

```bash
GRAMPSHOME="C:/Users/john2/Gramps-PDF-Test/5.2" \
    "/c/Program Files/GrampsAIO64-5.2.3/gramps.exe" \
    --debug=.thumbnail \
    > ~/Gramps-PDF-Test/5.2/debug-ghostscript.log 2>&1
```

**Gramps 6.0**

```bash
GRAMPSHOME="C:/Users/john2/Gramps-PDF-Test/6.0" \
XDG_CACHE_HOME="C:/Users/john2/Gramps-PDF-Test/6.0/cache" \
    "/c/Program Files/GrampsAIO64-6.0.8/gramps.exe" \
    --debug=.thumbnail \
    > ~/Gramps-PDF-Test/6.0/debug-ghostscript.log 2>&1
```

The leading dot in `.thumbnail` is required for the logger used by PDF Thumbnailer.

For each Gramps version:

1. Confirm that PDF Thumbnailer appears in the Plugin Manager.
2. Create or open a dedicated test family tree.
3. Add one or more PDF media objects.
4. Confirm that the MIME type is `application/pdf`.
5. Confirm that the first-page thumbnail is displayed.
6. Confirm that double-clicking the media opens the original PDF.
7. Confirm that normal and large thumbnail files have been generated in the isolated cache.
8. Inspect the diagnostic log to identify the renderer used.

Typical diagnostic messages include:

```
Ghostscript executable found: ...
PDF thumbnail generated using Ghostscript
```

The tested Gramps AIO64 installations automatically located their bundled Ghostscript executables:

| Gramps version | Bundled executable |
|---|---|
| 5.2.3 | `lib/gswin32c.EXE` |
| 6.0.8 | `lib/gswin64c.EXE` |

No additional Ghostscript configuration was required.

### 2.7 Testing Poppler independently

Ghostscript is the preferred renderer. If Ghostscript is available and working correctly, Poppler will not normally be exercised.

To test Poppler independently within Gramps, temporarily reverse the renderer order in the isolated test copy of `PDFThumbnailer.py`.

Do not modify the master development source.

In the `run()` method, temporarily change the renderer order to:

```python
renderers = (
    ("Poppler", find_pdftoppm, render_poppler),
    ("Ghostscript", find_ghostscript, render_ghostscript),
)
```

Close Gramps before modifying the addon or removing cached thumbnails.

Existing cached thumbnails must be removed or new PDF media paths used to ensure that the addon is called again.

To remove generated PNG thumbnails from the dedicated test caches:

**Gramps 5.2**

```bash
rm -f ~/Gramps-PDF-Test/5.2/gramps/thumb/normal/*.png
rm -f ~/Gramps-PDF-Test/5.2/gramps/thumb/large/*.png
```

**Gramps 6.0**

```bash
rm -f ~/Gramps-PDF-Test/6.0/cache/gramps/thumb/normal/*.png
rm -f ~/Gramps-PDF-Test/6.0/cache/gramps/thumb/large/*.png
```

These commands must only be used with the dedicated test environments, not the normal Gramps thumbnail caches.

Restart Gramps using the diagnostic logging commands in Section 2.6, but change the log filename to `debug-poppler.log` to preserve the previous Ghostscript test results.

Repeat the runtime tests and confirm that the diagnostic log contains messages such as:

```
Poppler executable found: ...
PDF thumbnail generated using Poppler
```

Both Gramps versions successfully located and used the separately installed Poppler executable during compatibility testing.

### 2.8 Restoring the isolated test copies

After completing the independent Poppler tests, close Gramps and restore the original Python source file from the development directory.

```bash
cp PDFThumbnailer.py \
    ~/Gramps-PDF-Test/5.2/gramps/gramps52/plugins/PDFThumbnailer/

cp PDFThumbnailer.py \
    ~/Gramps-PDF-Test/6.0/gramps/gramps60/plugins/PDFThumbnailer/
```

Verify that the restored files are identical to the development source:

```bash
diff PDFThumbnailer.py \
    ~/Gramps-PDF-Test/5.2/gramps/gramps52/plugins/PDFThumbnailer/PDFThumbnailer.py

diff PDFThumbnailer.py \
    ~/Gramps-PDF-Test/6.0/gramps/gramps60/plugins/PDFThumbnailer/PDFThumbnailer.py
```

There should be no differences.

Retain the appropriate Gramps target version in each isolated registration file.

Check the development repository:

```bash
git status --short --branch
```

The temporary renderer order change must not appear in the development repository or release packages.

The isolated Gramps environments may be retained for future development and release testing.

### 2.9 Linux testing using WSL

Windows Subsystem for Linux (WSL) provides an additional development testing environment without requiring a separate Linux computer.

During development of the cross-platform compatibility improvements, Ubuntu 22.04 LTS running under WSL 2 was used successfully for unit testing, executable discovery, actual PDF rendering and cross-filesystem integration testing.

#### Installing the Linux dependencies

From the Ubuntu terminal:

```bash
sudo apt update
sudo apt install git python3 python3-gi python3-pil \
    ghostscript poppler-utils
```

Verify the installed components:

```bash
python3 --version
git --version
gs --version
pdftoppm -v
python3 -c "import gi; import PIL; print(PIL.__version__)"
```

#### Obtaining the Gramps source code

Clone the Gramps source repository into the Linux home directory:

```bash
cd ~

git clone --branch maintenance/gramps52 --single-branch \
    https://github.com/gramps-project/gramps.git
```

Verify that the Gramps Python modules can be imported:

```bash
PYTHONPATH="$HOME/gramps" \
    python3 -c "from gramps.gen.const import VERSION_DIR; print(VERSION_DIR)"
```

Warnings about unavailable translations or PyICU may appear when using the Gramps source repository directly.

A complete Gramps graphical installation is not required for these standalone tests.

#### Creating a Linux development test repository

During compatibility development, a separate Windows development repository was used for the `pdf-compatibility` branch.

The repository was cloned directly from the Windows filesystem into the Linux home directory:

```bash
cd ~

git clone --no-local --progress --branch pdf-compatibility --single-branch \
    /mnt/c/Users/john2/Gramps-Addons-Source-Compatibility \
    Gramps-Addons-Source-Compatibility
```

The `--no-local` option was required because the initial clone using Git's local filesystem optimisations did not complete.

This creates an independent Git repository on the Linux filesystem without requiring unpublished development changes to be pushed to GitHub.

For future development, adjust the source repository path and branch name as appropriate.

#### Synchronising development changes

Make and commit source code changes in the primary Windows development repository.

From the Ubuntu terminal, update the Linux test repository:

```bash
cd ~/Gramps-Addons-Source-Compatibility/PDFThumbnailer

git pull --ff-only

git status --short --branch
git log -1 --oneline
```

Confirm that the latest commit matches the Windows development repository.

#### Running the unit tests

From the Linux PDFThumbnailer development directory:

```bash
PYTHONPATH="$HOME/gramps" \
    python3 -m unittest discover -s tests -p "test_*.py" -v
```

#### Running the standalone rendering integration tests

Copy a suitable A4 portrait sample PDF to a dedicated Linux test directory.

For example:

```bash
mkdir -p ~/Gramps-PDF-Test

cp "/mnt/c/path/to/sample.pdf" \
    ~/Gramps-PDF-Test/sample.pdf
```

Replace the example source path with the actual location of the sample PDF.

Run the integration tests:

```bash
PYTHONPATH="$HOME/gramps" \
    python3 tests/check_pdf_rendering.py \
    "$HOME/Gramps-PDF-Test/sample.pdf"
```

Both Ghostscript and Poppler should be discovered automatically when installed using the Ubuntu package manager.

Inspect the test results and generated thumbnail images.

WSL testing provides useful verification of Linux compatibility, but does not replace testing within a native Linux Gramps desktop installation.

### 2.10 Cross-filesystem integration testing

The script:

`tests/check_cross_filesystem.py`

provides a regression test for the cross-filesystem file replacement problem reported by a Linux user following release 0.1.1.

The original implementation generated temporary rendering files in the system temporary directory. Moving the generated thumbnail into the destination cache using `os.replace()` failed when the two locations were on different filesystems.

The revised implementation creates its temporary rendering directory on the same filesystem as the destination thumbnail, allowing atomic file replacement to be retained.

#### Test environment

The integration test requires:

- Access to the Gramps Python modules.
- Working installations of Ghostscript and Poppler.
- Pillow.
- A suitable source PDF.
- An existing writable destination directory on a different filesystem from the system temporary directory.

Unlike the standalone rendering integration test described in section 2.3, this test does not require an A4 portrait PDF.

Under WSL, the Linux filesystem and the mounted Windows filesystem provide suitable locations for reproducing the original problem.

Verify the filesystem types and device identifiers:

```bash
df -T /tmp "$HOME" /mnt/c

stat -c '%d %n' /tmp "$HOME" /mnt/c
```

The system temporary directory and the intended destination directory must have different filesystem device identifiers.

#### Running the integration test

Create a dedicated destination directory on the Windows filesystem:

```bash
mkdir -p /mnt/c/Users/john2/Gramps-PDF-Test/cross-filesystem
```

From the Linux PDFThumbnailer development directory, run:

```bash
PYTHONPATH="$HOME/gramps" \
    python3 tests/check_cross_filesystem.py \
    "$HOME/Gramps-PDF-Test/sample.pdf" \
    "/mnt/c/Users/john2/Gramps-PDF-Test/cross-filesystem"
```

The script:

- Verifies that the system temporary and destination directories are on different filesystems.
- Reproduces the original cross-device file replacement error (`EXDEV`).
- Tests the revised thumbnail generation implementation independently with Ghostscript and Poppler.
- Verifies the generated PNG images and expected thumbnail dimensions.
- Checks that temporary rendering directories have been removed.

Each execution creates a unique output directory within the supplied destination directory.

The generated thumbnails are retained for visual inspection. Remove the output directory when the images are no longer required.

A successful test run should report no failed checks.

#### Verified results

During compatibility development, the original cross-device replacement error was successfully reproduced under Ubuntu Linux running in WSL.

The revised implementation successfully generated thumbnails using both Ghostscript and Poppler under the same filesystem conditions.

All cross-filesystem integration checks passed, including image validation and temporary directory cleanup.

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

## 4. Building the Gramps 5.2 package

Complete all steps in this section before switching to the Gramps 6.0 packaging branch.

### 4.1 Preparing the packaging files

```bash
cd ~/GrampsAddonBuild/addons-source

git switch maintenance/gramps52
git status --short --branch
```

Check for unexpected changes before proceeding. Copy the master files:

```bash
cp ~/Gramps-Addons-Source/PDFThumbnailer/PDFThumbnailer.py PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/PDFThumbnailer.gpr.py PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/README.md PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/license-gpl-2.0.txt PDFThumbnailer/
cp ~/Gramps-Addons-Source/PDFThumbnailer/MANIFEST PDFThumbnailer/
```

Confirm the addon version and Gramps target (5.2):

```bash
grep -n 'version=' PDFThumbnailer/PDFThumbnailer.gpr.py
```

The master `MANIFEST` is copied unchanged. It identifies the README for inclusion when using the standard Gramps build mechanism, but is not itself included in the distributed archive.

### 4.2 Building and verifying the addon archive

The standard Gramps `make.py build` command can increment the addon version number. Use Python's `tarfile` module instead to retain explicit control of the version number.

```bash
mkdir -p ../addons/gramps52/download
```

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

Verify the archive contents and registration information:

```bash
tar -tzf ../addons/gramps52/download/PDFThumbnailer.addon.tgz
tar -xOzf ../addons/gramps52/download/PDFThumbnailer.addon.tgz \
    PDFThumbnailer/PDFThumbnailer.gpr.py | grep -n 'version='
```

Confirm that the archive contains exactly the four files listed above, with the intended addon version and Gramps target 5.2. Development instructions, tests and other development-only files must not be included.

### 4.3 Generating and verifying the addon listing

Remain on the `maintenance/gramps52` packaging branch:

```bash
GRAMPSPATH=../gramps /c/msys64/mingw64/bin/python.exe \
    make.py gramps52 listing PDFThumbnailer

python -m json.tool ../addons/gramps52/listings/addons-en.json
```

Check the PDF Thumbnailer entry for the correct name, identifier (`pdfthumbnailer`), addon version, Gramps target (5.2) and archive filename (`PDFThumbnailer.addon.tgz`).

The generated listing may contain entries for other addons. Do not copy it directly into the distribution repository. The documentation URL is set in Section 7.

### 4.4 Committing the packaging changes

Review and stage only the PDF Thumbnailer packaging files:

```bash
git status --short --branch
git diff -- PDFThumbnailer/
git add PDFThumbnailer/PDFThumbnailer.py
git add PDFThumbnailer/PDFThumbnailer.gpr.py
git add PDFThumbnailer/README.md
git add PDFThumbnailer/license-gpl-2.0.txt
git add PDFThumbnailer/MANIFEST
git diff --cached --check
git diff --cached --stat
```

Commit using a message identifying the addon version and Gramps target. Verify the result:

```bash
git status --short --branch
git log -1 --oneline
```

Keep these commits local. Do not push them to the official Gramps addons-source repository. Leave unrelated files untouched.

## 5. Building the Gramps 6.0 package

Complete all steps in this section before proceeding to final packaging verification.

### 5.1 Preparing the packaging files

```bash
cd ~/GrampsAddonBuild/addons-source

git switch maintenance/gramps60
git status --short --branch
```

Check for unexpected changes before proceeding. Copy the master files:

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

Do not change the master registration file. Confirm that the addon version is identical to that used for the Gramps 5.2 package.

Confirm the addon version and Gramps target (6.0):

```bash
grep -n 'version=' PDFThumbnailer/PDFThumbnailer.gpr.py
```

The master `MANIFEST` is copied unchanged. It identifies the README for inclusion when using the standard Gramps build mechanism, but is not itself included in the distributed archive.

### 5.2 Building and verifying the addon archive

The standard Gramps `make.py build` command can increment the addon version number. Use Python's `tarfile` module instead to retain explicit control of the version number.

```bash
mkdir -p ../addons/gramps60/download
```

```bash
python - <<'PY'
import tarfile

archive = "../addons/gramps60/download/PDFThumbnailer.addon.tgz"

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

Verify the archive contents and registration information:

```bash
tar -tzf ../addons/gramps60/download/PDFThumbnailer.addon.tgz
tar -xOzf ../addons/gramps60/download/PDFThumbnailer.addon.tgz \
    PDFThumbnailer/PDFThumbnailer.gpr.py | grep -n 'version='
```

Confirm that the archive contains exactly the four files listed above, with the intended addon version and Gramps target 6.0. Development instructions, tests and other development-only files must not be included.

### 5.3 Generating and verifying the addon listing

Remain on the `maintenance/gramps60` packaging branch:

```bash
GRAMPSPATH=../gramps /c/msys64/mingw64/bin/python.exe \
    make.py gramps60 listing PDFThumbnailer

python -m json.tool ../addons/gramps60/listings/addons-en.json
```

Check the PDF Thumbnailer entry for the correct name, identifier (`pdfthumbnailer`), addon version, Gramps target (6.0) and archive filename (`PDFThumbnailer.addon.tgz`).

The generated listing may contain entries for other addons. Do not copy it directly into the distribution repository. The documentation URL is set in Section 7.

### 5.4 Committing the packaging changes

Review and stage only the PDF Thumbnailer packaging files:

```bash
git status --short --branch
git diff -- PDFThumbnailer/
git add PDFThumbnailer/PDFThumbnailer.py
git add PDFThumbnailer/PDFThumbnailer.gpr.py
git add PDFThumbnailer/README.md
git add PDFThumbnailer/license-gpl-2.0.txt
git add PDFThumbnailer/MANIFEST
git diff --cached --check
git diff --cached --stat
```

Commit using a message identifying the addon version and Gramps target. Verify the result:

```bash
git status --short --branch
git log -1 --oneline
```

Keep these commits local. Do not push them to the official Gramps addons-source repository. Leave unrelated files untouched.

## 6. Final packaging verification

Before preparing the distribution repository, verify both generated archives and listings from the packaging repository:

```bash
cd ~/GrampsAddonBuild/addons-source

for target in gramps52 gramps60; do
    echo "=== $target ==="
    tar -tzf "../addons/$target/download/PDFThumbnailer.addon.tgz"
    tar -xOzf "../addons/$target/download/PDFThumbnailer.addon.tgz" \
        PDFThumbnailer/PDFThumbnailer.gpr.py | grep -n 'version='
    python -m json.tool "../addons/$target/listings/addons-en.json"
done
```

Confirm that both archives contain exactly the four required files, that both use the same intended addon version, and that each registration file and listing specifies the appropriate Gramps target. Confirm that the listing identifiers and archive filenames are correct and that both packaging branches have been committed locally.

Proceed to Section 7 only after both packages have been verified.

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
- No unrelated addon entries have been inadvertently included.
- Both addon archives and the published README are present.

Do not publish the distribution files until installation testing has been completed.

## 8. Testing installation through Gramps Addon Manager

Use the local distribution repository to test installation before publishing the release.

Use the isolated Gramps environments described in Section 2
for installation and update testing wherever possible.

Always launch the isolated environment using the appropriate
environment variables, including when restarting Gramps
after installing or updating the addon.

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

## 11. Development history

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

### Cross-platform compatibility improvements in release 0.1.2

Feedback from Linux and macOS users identified several
opportunities to improve renderer discovery and thumbnail
generation.

The following improvements were implemented:

- Creation of temporary rendering directories on the same
  filesystem as the destination thumbnail, avoiding
  cross-filesystem file replacement errors.
- Automatic discovery of Ghostscript and Poppler in standard
  macOS Homebrew and MacPorts installation directories.
- Automatic discovery of Ghostscript in standard Windows
  installation directories.
- Numerical version ordering when searching multiple
  Windows Ghostscript installations, with fallback to
  older installations if necessary.
- Support for environment variables specifying the Ghostscript
  and Poppler executable paths.
- Support for an optional, version-specific
  `pdfthumbnailer.ini` configuration file.
- Consistent executable discovery precedence.
- Improved renderer discovery and configuration diagnostics.
- Use of the Gramps-provided translation function in the
  addon registration file.
- Addition of automated unit tests and standalone rendering
  integration tests.
- Consistent copyright and GPL licence headers in all
  Python test files.
- Isolation of platform simulation in executable discovery
  tests to support execution on different operating systems.
- Addition of a standalone cross-filesystem integration
  regression test.

### Compatibility testing

The following tests were completed successfully:

- Automated unit tests on Windows and Ubuntu Linux (WSL).
- Standalone rendering integration tests on both platforms,
  covering both renderers and both thumbnail sizes.
- Automatic discovery of Ghostscript and Poppler on Linux.
- Reproduction of the original cross-filesystem replacement
  error under WSL.
- Successful cross-filesystem thumbnail generation using
  both renderers with the revised implementation.
- Runtime testing in isolated Gramps 5.2.3 and 6.0.8
  environments on Windows 10.
- Independent Ghostscript and Poppler rendering within
  both Gramps versions.
- Automatic discovery of bundled Ghostscript executables
  and a separately installed Poppler executable on Windows.
- Visual inspection of generated thumbnails on Windows.
- Verification of thumbnail cache isolation.
- Verification of archive contents, addon versions and Gramps
  target versions for both release packages.
- Successful Addon Manager installation and update testing
  for both supported Gramps versions, including final clean
  installations from the public addon project URLs.

Release 0.1.1 was also reported to work successfully on
Fedora Linux with Gramps 6.0.8.

The revised compatibility implementation has been tested
under Ubuntu Linux running in WSL, including successful
reproduction and resolution of the reported cross-filesystem
problem.

Gramps graphical runtime testing under WSL has been deferred
to future development. Native Linux desktop and macOS
testing of release 0.1.2 will be sought through user feedback.

### Outstanding items

- Obtain native Linux and macOS testing feedback for the
  revised compatibility implementation.
- Verify that the automated unit tests can run on macOS.
- Consider Gramps graphical runtime testing under WSL
  in future development.
- Consider extending the standalone rendering integration
  tests to verify aspect ratio preservation for landscape
  PDFs and other page sizes, in addition to the current
  A4 portrait test.
- Consider adding `help_url` to the registration file so
  that the standard Gramps listing generator includes the
  documentation URL. This is not essential because the
  shared `update_listing.py` utility currently sets the URL
  when preparing the distribution listings.

## 12. Release checklist

- [ ] Complete source code changes in the master development repository.
- [ ] Update the master README if necessary.
- [ ] Update BUILDING.md if necessary.
- [ ] Run all automated unit tests.
- [ ] Run the standalone rendering integration tests.
- [ ] Run the cross-filesystem integration test where suitable filesystems are available.
- [ ] Visually inspect the generated test thumbnails.
- [ ] Test within isolated Gramps 5.2 and Gramps 6.0 environments.
- [ ] Test Ghostscript and Poppler independently in both Gramps versions.
- [ ] Restore any temporarily modified isolated test files.
- [ ] Review available cross-platform testing feedback.
- [ ] Update the addon version.
- [ ] Commit the master source and documentation.
- [ ] Prepare the Gramps 5.2 packaging files (Section 4).
- [ ] Build the Gramps 5.2 archive and generate its listing.
- [ ] Commit the Gramps 5.2 packaging changes locally.
- [ ] Prepare the Gramps 6.0 packaging files (Section 5).
- [ ] Build the Gramps 6.0 archive and generate its listing.
- [ ] Commit the Gramps 6.0 packaging changes locally.
- [ ] Verify both archives and listings (Section 6).
- [ ] Confirm that development-only files and test scripts are excluded from both archives.
- [ ] Confirm that any existing listing entries for other
  addons are unchanged.
- [ ] Copy the archives, update the listings and copy the addon README into the distribution repository.
- [ ] Update the distribution repository root README if necessary.
- [ ] Test installation through the local addon projects.
- [ ] Commit and publish the distribution files.
- [ ] Verify installation through the public addon projects.
- [ ] Tag the release in the master development repository.
- [ ] Announce the release if appropriate.