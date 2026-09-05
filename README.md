# ASCII Art Studio

A desktop application built with Python, Tkinter, and Pillow that converts digital images into live ASCII text art in real time. The interface follows a dark, developer-tool aesthetic inspired by Visual Studio, with Baskerville Old Face typography for controls and strict monospace alignment for rendered output.

---

## Overview

ASCII Art Studio provides a live, adjustable pipeline for transforming raster images into character-based art. Users can load an image via drag-and-drop or a standard file dialog, then tune brightness, contrast, and resolution in real time while previewing the result on a dedicated rendering canvas. The application supports multiple color rendering modes and several export formats for downstream use.

---

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3 |
| GUI Framework | Tkinter |
| Image Processing | Pillow (PIL) |
| Drag-and-Drop | tkinterdnd2 (optional) |
| Packaging | PyInstaller |

---

## Key Features

### Interface and Typography

- Dark theme modeled on the Visual Studio color palette: `#1E1E1E` background, `#252526` toolbar surface, and `#0E639C` accent color for interactive controls, including hover states.
- A true deep-black (`#000000`) rendering canvas for maximum contrast against generated characters.
- All interface controls are set in Baskerville Old Face, while the ASCII output canvas uses a strictly monospaced font (Courier New or Consolas) to preserve character alignment.

### Startup Experience

- An animated welcome canvas loads a configurable background asset (`assets/welcome.jpg`, `assets/welcome.png`, or `background.png`) on launch, scaled proportionally to fit the viewport.
- A centered instructional banner, set in Baskerville Old Face, guides the user to drag and drop or upload an image.
- If no asset is found, the application falls back gracefully to a plain dark canvas without error.
- On image load, the interface transitions smoothly from the welcome canvas to live ASCII rendering.

### Live Image Adjustment

- Brightness control, ranging from -100 to 100.
- Contrast control, ranging from -100 to 100.
- Detail resolution control, ranging from 30 to 300 output columns.
- Numerical indicators display the exact current value of each control as it is adjusted.

### Color Rendering Modes

- **Green Matrix** — a classic terminal-style rendering with luminance-based intensity.
- **Rainbow Gradient** — a dynamic, multi-color spectrum applied across characters.
- **Classic Monochrome** — a crisp grayscale rendering of the source image.

### Export Options

- Copy the generated ASCII art directly to the clipboard as plain text.
- Export a high-resolution PNG rendering of the ASCII art against a deep-black background.
- Export a standalone HTML file that preserves color formatting and monospace alignment for web viewing.

### Input Handling

- Cross-platform drag-and-drop support via `tkinterdnd2`, with automatic fallback to a standard file dialog if the library is unavailable.

### Distribution

- A dynamic resource resolver using `sys._MEIPASS` ensures bundled assets function correctly in single-file PyInstaller builds, without requiring a separate assets directory alongside the executable.

---

## Project Structure

```
ascii-art-studio/
├── assets/
│   └── welcome.jpg           # Startup background asset
├── ascii_art_studio.py       # Main application source code
├── launch.bat                # Windows launcher (silent, no console window)
├── launch.sh                 # macOS / Linux launcher
├── ascii.jpeg                # Sample image asset
├── .gitignore                # Git ignore rules for Python and build artifacts
└── README.md                 # Project documentation
```

---

## Installation

### Prerequisites

Python 3.8 or later is required.

### Required Dependencies

```bash
pip install pillow
```

### Optional Dependency

Drag-and-drop file upload requires an additional package:

```bash
pip install tkinterdnd2
```

If this package is not installed, the application will fall back to a standard file-open dialog with no loss of core functionality.

---

## Running the Application

### Windows

Double-click `launch.bat`, or run it from a command prompt:

```cmd
launch.bat
```

This launches the application silently, without an accompanying console window.

### macOS / Linux

Grant execute permission once, then launch:

```bash
chmod +x launch.sh
./launch.sh
```

### Direct Python Execution

The application can also be run directly with Python on any platform:

```bash
python ascii_art_studio.py
```

---

## Customizing the Welcome Screen

The startup graphic can be personalized by placing an image file in the project root or the `assets/` directory, using one of the following filenames:

- `assets/welcome.png` or `assets/welcome.jpg`
- `background.png` or `background.jpg`
- `ascii.jpeg` or `ascii.png`

The application scales the selected image proportionally to fit the canvas on startup and re-centers it automatically on window resize.

---

## Building a Standalone Executable

ASCII Art Studio can be compiled into a standalone executable that does not require an existing Python installation on the target machine, using PyInstaller.

### Windows

```cmd
pyinstaller --noconsole --onefile --name "ASCII-Art-Studio" ^
  --add-data "assets;assets" ^
  --add-data "ascii.jpeg;." ^
  --hidden-import tkinterdnd2 ^
  ascii_art_studio.py
```

On Windows, the `--add-data` flag separates the source path and destination path with a semicolon (`;`).

### macOS / Linux

```bash
pyinstaller --noconsole --onefile --name "ASCII-Art-Studio" \
  --add-data "assets:assets" \
  --add-data "ascii.jpeg:." \
  --hidden-import tkinterdnd2 \
  ascii_art_studio.py
```

On macOS and Linux, the `--add-data` flag separates the source and destination paths with a colon (`:`).

The compiled binary is placed in the `dist/` directory upon completion, ready for distribution.

---

## Repository Workflow

To initialize the repository and publish changes to GitHub:

```bash
# Initialize git, if not already initialized
git init

# Stage all updated files
git add .

# Commit with a descriptive message
git commit -m "feat: upgrade to modern dark UI, Baskerville typography, startup screen, and launchers"

# Ensure the default branch is named main
git branch -M main

# Configure the remote repository
git remote add origin https://github.com/ibrasehr/ascii-art-studio.git

# Push changes to GitHub
git push -u origin main
```

---

## License

Distributed under the MIT License. See `LICENSE` for full terms.
