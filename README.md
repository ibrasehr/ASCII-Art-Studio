# ASCII Art Studio

A sleek, dark-themed desktop application that converts images into live, customizable ASCII art with real-time brightness, contrast, detail, and color controls. Built with Python, Tkinter, and Pillow for creators, developers, and terminal-art enthusiasts who want instant visual feedback and clean exports.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-252526)
![Imaging](https://img.shields.io/badge/Imaging-Pillow-0E639C)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-454545)

---

## Table of Contents

- [Preview](#preview)
- [Key Features](#key-features)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running the App](#running-the-app)
  - [Building a Standalone Executable (Optional)](#building-a-standalone-executable-optional)
- [Usage](#usage)
- [Architecture Overview](#architecture-overview)
  - [Repository Structure](#repository-structure)
  - [Processing Pipeline](#processing-pipeline)
- [Contributing](#contributing)
- [License](#license)

---

## Preview

<!-- TODO: Replace placeholders with actual captures of the running application -->
![ASCII Art Studio Screenshot](docs/screenshot-placeholder.png)
*Placeholder: Main studio window showing the dark toolbar, live sliders, and true-black ASCII canvas.*

![ASCII Art Studio Demo](docs/demo-placeholder.gif)
*Placeholder: Short demo GIF showing drag-and-drop loading, live slider adjustments, and color mode switching.*

---

## Key Features

- **Real-Time Image-to-ASCII Conversion:** Maps pixel luminance across a 70-character density ramp with automatic `0.5` vertical aspect-ratio correction for monospace grids.
- **Live Adjustment Sliders:** Tune **Brightness** (`-100` to `100`), **Contrast** (`-100` to `100`), and **Detail** (`30` to `300` columns) with instant canvas re-rendering.
- **Three Color Modes:**
  - **Green Matrix:** Classic phosphor-green intensity scaling.
  - **Rainbow Gradient:** Smooth diagonal HSV color sweep modulated by pixel brightness.
  - **Classic Monochrome:** Crisp grayscale luminance rendering.
- **Modern Dark UI:** Visual Studio-inspired dark palette (`#1E1E1E` / `#252526` / `#0E639C`) paired with a true-black (`#000000`) scrollable canvas and Baskerville / Georgia serif UI typography.
- **Animated Welcome Screen:** Displays a startup welcome graphic (`assets/welcome.jpg` or fallback root image) with an ease-out zoom-in animation.
- **Flexible Image Input:** Supports PNG, JPG/JPEG, BMP, GIF, and WEBP via the **Upload Image** dialog, plus optional drag-and-drop via `tkinterdnd2`.
- **Multi-Format Export:**
  - **Copy to Clipboard:** Copies plain-text ASCII art directly to the system clipboard.
  - **Export PNG:** Renders the colored ASCII grid to a `.png` image using Pillow.
  - **Export HTML:** Generates a self-contained dark-themed `.html` page with per-character `<span style="color:...">` formatting.
- **Cross-Platform Launchers & Bundle Support:** Includes dedicated launchers for Windows, macOS, and Linux, plus `sys._MEIPASS` resource resolution for PyInstaller single-file builds.

---

## Getting Started

### Prerequisites

- **Python 3.x** with **Tkinter** (included in standard Python installers on Windows and macOS; on some Linux distributions, install via `sudo apt install python3-tk`).
- **Pillow** (`PIL`) for image loading, resizing, and PNG export.
- **tkinterdnd2** *(optional)* for drag-and-drop image support.

> **Environment Variables:** None required. All configuration is self-contained within the application.

### Installation

```bash
git clone https://github.com/ibrasehr/ascii-art-studio.git
cd ascii-art-studio

# Install required dependency
pip install pillow

# Optional: enable drag-and-drop support
pip install tkinterdnd2
```

### Running the App

**Direct Python execution (all platforms):**

```bash
python ascii_art_studio.py
```

**Windows (silent launcher without a persistent console window):**

Double-click `launch.bat` or run it from a terminal:

```bat
launch.bat
```

`launch.bat` automatically checks for Spyder's runtime `pythonw.exe`, `pythonw`, `pyw`, `python`, and `py` in order.

**macOS / Linux:**

```bash
chmod +x launch.sh
./launch.sh
```

On **macOS**, you can also double-click `launch.command` in Finder to launch the app.

### Building a Standalone Executable (Optional)

The application supports PyInstaller single-file bundles via `get_resource_path()` (`sys._MEIPASS`). To package it on Windows:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --add-data "assets;assets" ascii_art_studio.py
```

*(On macOS/Linux, replace `;` with `:` in `--add-data`.)*

---

## Usage

1. **Launch** the application using Python or one of the platform launchers.
2. **Load an image** by clicking **Upload Image** (or dragging and dropping a file onto the canvas if `tkinterdnd2` is installed).
3. **Adjust the output** in real time:
   - Slide **Detail** (`30`–`300`) to set character column width.
   - Tune **Brightness** and **Contrast** (`-100`–`100`) to bring out highlights or edges.
   - Switch **Color Mode** between `Green Matrix`, `Rainbow Gradient`, and `Classic Monochrome`.
4. **Export** your artwork using **Copy to Clipboard**, **Export PNG**, or **Export HTML**.

---

## Architecture Overview

### Repository Structure

```text
ascii-art-studio/
├── ascii_art_studio.py   # Main application entry point, UI, conversion engine, and exporters
├── assets/
│   └── welcome.jpg       # Default startup welcome screen graphic
├── ascii.jpeg            # Fallback welcome graphic in repository root
├── launch.bat            # Windows silent launcher (pythonw / pyw / python fallback)
├── launch.sh             # macOS & Linux bash launcher
├── launch.command        # macOS Finder double-click wrapper for launch.sh
├── .gitignore            # Excludes __pycache__, venvs, build/dist artifacts, and exports
└── README.md             # Project documentation
```

### Processing Pipeline

```text
[Image Input (Dialog / Drag & Drop)]
                 │
                 ▼
[Resize to (cols, rows * 0.5) via LANCZOS]
                 │
                 ▼
[Luminance (0.299R + 0.587G + 0.114B) + Brightness / Contrast]
                 │
                 ▼
[Map to 70-Char RAMP + Apply Color Mode (Matrix / Rainbow / Mono)]
                 │
                 ▼
[Render to True-Black Tkinter Canvas] ──▶ [Export: Clipboard / PNG / HTML]
```

**Core Components in `ascii_art_studio.py`:**

- **Resource & Font Helpers:** `get_resource_path()`, `find_welcome_image()`, and `resolve_ui_font_family()` handle PyInstaller asset resolution, welcome graphic discovery, and serif font fallbacks.
- **`AsciiArtStudio`:** Manages the Tkinter window, ttk dark styling, live slider bindings, ease-out welcome zoom animation (`_start_welcome_zoom` / `_step_welcome_zoom`), image-to-ASCII conversion (`reconvert_and_render`), canvas rendering (`_render_canvas`), and export handlers (`copy_to_clipboard`, `export_png`, `export_html`).

---

## Contributing

Contributions are welcome:

1. Fork the repository and create a feature branch (`git checkout -b feature/your-feature`).
2. Make your changes and test the GUI manually across image formats and export modes.
3. Open a pull request with a clear description of the change.

*(Note: There is currently no automated test suite in this repository.)*

---

## License

No `LICENSE` file is currently included in this repository. Add a license (e.g., MIT) if you intend for others to reuse or distribute the project.
