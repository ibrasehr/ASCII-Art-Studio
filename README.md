# ASCII Art Studio 🎨✨

An interactive desktop application built with Python, Tkinter, and Pillow that converts images into live ASCII text art in real time. Features a dark Visual Studio theme, typography in **Baskerville Old Face**, a welcome startup canvas, and rich export capabilities.

---

## 🌟 Key Features

* **Custom Image Startup & Welcome Canvas**:
  * Loads a local project asset (`assets/welcome.jpg`, `assets/welcome.png`, or `background.png`) fitted proportionally inside the central canvas on startup.
  * Graceful fallback to a dark canvas if no image asset is found.
  * Centered helper banner with **Baskerville Old Face** typography guiding the user to drag-and-drop or upload their photo.
  * Smooth transition to live ASCII rendering as soon as an image is loaded.
* **Modern Dark Theme (Visual Studio Palette)**:
  * Sleek `#1E1E1E` background, `#252526` toolbar, and `#0E639C` accent buttons with hover states.
  * True deep-black canvas (`#000000`) for high-contrast character rendering.
  * Typography set to **Baskerville Old Face** for all UI controls, with strict monospaced alignment (`Courier New` / `Consolas`) on the ASCII canvas.
* **Real-time Live Adjustments**:
  * **Brightness Slider** (-100 to 100).
  * **Contrast Slider** (-100 to 100).
  * **Detail Resolution Slider** (30 to 300 columns).
  * **Live Numerical Indicators** reflecting exact slider values.
* **3 Vibrant Color Modes**:
  * 🟢 **Green Matrix**: Classic terminal digital rain style with luminance-based intensity.
  * 🌈 **Rainbow Gradient**: Dynamic multi-color spectrum across characters.
  * ⚪ **Classic Monochrome**: Crisp grayscale ASCII rendering.
* **Versatile Export Actions**:
  * 📋 **Copy to Clipboard**: Instant plaintext copy of ASCII glyphs.
  * 🖼️ **Export PNG**: High-resolution rendered graphic with deep-black background.
  * 🌐 **Export HTML**: Styled standalone webpage preserving color tags and monospace formatting.
* **Cross-Platform Drag & Drop**:
  * Full drag-and-drop support via `tkinterdnd2` with graceful fallback to standard file dialog if the library is not installed.
* **Standalone Executable Ready**:
  * Dynamic resource resolver (`sys._MEIPASS`) ensures bundled background images work out-of-the-box in PyInstaller single-file builds.

---

## 📁 Project Structure

```
ascii-art-studio/
├── assets/
│   └── welcome.jpg           # Startup background asset
├── ascii_art_studio.py       # Main application source code
├── launch.bat                # Silent launcher for Windows (pythonw)
├── launch.sh                 # Executable launcher for macOS / Linux
├── ascii.jpeg                # Sample image asset
├── .gitignore                # Git ignore rules for Python & build files
└── README.md                 # Project documentation
```

---

## 🚀 Quick Start

### 1. Prerequisites & Dependencies

Install required libraries:

```bash
pip install pillow
```

*(Optional for Drag-and-Drop file uploads):*
```bash
pip install tkinterdnd2
```

### 2. Running the Application

* **On Windows (Silent double-click without terminal window):**
  Double-click `launch.bat` or run:
  ```cmd
  launch.bat
  ```

* **On macOS / Linux:**
  Ensure the script is executable and launch:
  ```bash
  chmod +x launch.sh
  ./launch.sh
  ```

* **Direct Python execution:**
  ```bash
  python ascii_art_studio.py
  ```

---

## 🎨 Customizing the Welcome Screen

You can personalize the startup graphic at any time by placing your preferred image inside the project root or `assets/` directory using any of the following filenames:

* `assets/welcome.png` or `assets/welcome.jpg`
* `background.png` or `background.jpg`
* `ascii.jpeg` or `ascii.png`

The application automatically scales the graphic proportionally to fit the canvas viewport on startup and re-centers it on window resize.

---

## 📦 Building a Standalone Single-File Executable

You can compile **ASCII Art Studio** into a standalone `.exe` (Windows) or binary (macOS/Linux) that does not require users to install Python or dependencies.

### Windows (Single `.exe` with bundled assets):

```cmd
pyinstaller --noconsole --onefile --name "ASCII-Art-Studio" ^
  --add-data "assets;assets" ^
  --add-data "ascii.jpeg;." ^
  --hidden-import tkinterdnd2 ^
  ascii_art_studio.py
```

> **Note on path separators**: On Windows, the `--add-data` flag separates source and destination with a semicolon (`;`).

### macOS / Linux (Single binary with bundled assets):

```bash
pyinstaller --noconsole --onefile --name "ASCII-Art-Studio" \
  --add-data "assets:assets" \
  --add-data "ascii.jpeg:." \
  --hidden-import tkinterdnd2 \
  ascii_art_studio.py
```

> **Note on path separators**: On macOS/Linux, the `--add-data` flag separates source and destination with a colon (`:`).

The compiled binary will be placed inside the `dist/` folder ready for distribution.

---

## 🛠️ Git Setup & Repository Workflow

To initialize, commit, and push updates to the `ascii-art-studio` GitHub repository:

```bash
# 1. Initialize git (if not already initialized)
git init

# 2. Stage updated files
git add .

# 3. Commit changes with a descriptive message
git commit -m "feat: upgrade to modern dark UI, Baskerville typography, startup screen, and launchers"

# 4. Ensure main branch
git branch -M main

# 5. Set remote repository URL (replace with your URL if needed)
git remote add origin https://github.com/ibrasehr/ascii-art-studio.git

# 6. Push changes to GitHub
git push -u origin main
```

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
