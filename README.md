# Student Record Management System (SRMS)

A lightweight desktop GUI application built with Python and Tkinter for managing student records (Create, Read, Update, Delete, and Search) with local JSON storage.

---

## 1. Download & Run Prebuilt Executables

Standalone binaries for Linux, macOS, and Windows are available on the [GitHub Releases](https://github.com/ajdev-gh/srms/releases) page—no Python installation required.

| Platform | Binary | Run Command |
| :--- | :--- | :--- |
| **Linux (x64)** | `srms-linux-x64` | `chmod +x srms-linux-x64 && ./srms-linux-x64` |
| **macOS (Apple Silicon)** | `srms-macos-arm64` | `chmod +x srms-macos-arm64 && ./srms-macos-arm64` |
| **Windows (x64)** | `srms-windows-x64.exe` | Double-click `srms-windows-x64.exe` |

---

## 2. Build & Run from Source

### Clone the Repository

```bash
git clone [https://github.com/ajdev-gh/srms.git](https://github.com/ajdev-gh/srms.git)
cd srms
```

### Option A: Using Nix

**Run directly in a development shell:**
```bash
nix develop
python -m src
```

**Compile a standalone binary:**
```bash
nix build
./result/bin/srms
```

### Option B: Using Standard Python (3.11+)

**Set up a virtual environment and run:**
```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .
python -m src
```

**Compile a standalone binary with PyInstaller:**
```bash
pip install -e . pyinstaller
pyinstaller --noconfirm --onefile --windowed --name srms --paths . src/__main__.py
```

The compiled executable will be generated at `dist/srms` (Linux/macOS) or `dist\srms.exe` (Windows).
