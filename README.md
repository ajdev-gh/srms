# Student Record Management System (SRMS)

A multi-file Python 3 desktop GUI application for managing student records (Create, Read, Update, Delete, and Search) backed by JSON.

## Persistent Storage Locations

SRMS stores `students.json` automatically in each OS's standard user data directory via `platformdirs`:

- **Linux:** `~/.local/share/SRMS/students.json`
- **macOS:** `~/Library/Application Support/SRMS/students.json`
- **Windows:** `%APPDATA%\SRMS\students.json`

---

## Local Testing (Interpreted with System Python)

### Using Nix Flake `devShell`

```bash
nix develop
python -m src
```

### Using Standard Python + Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .
python -m src
```

---

## Compiling Standalone Executables (No System Python Required)

### Single-Line Compilation via Nix (`nix build`)

```bash
nix build
```

The standalone executable will be available at `./result/bin/srms`.

### Manual Compilation via PyInstaller

```bash
pip install -e . pyinstaller
pyinstaller --noconfirm --onefile --windowed --name srms --paths . src/__main__.py
```

- **Linux / macOS output:** `dist/srms`
- **Windows output:** `dist\srms.exe`

Both the Nix-built binary and the PyInstaller binary bundle the Python runtime, `tkinter`, and `platformdirs` into a self-contained executable that runs on target machines without Python installed.
