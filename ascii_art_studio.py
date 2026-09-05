"""
Interactive ASCII Art & Meme Studio (Modern Visual Studio Edition)
------------------------------------------------------------------
A sleek, dark-themed visual desktop application that converts images
into live, interactive ASCII text art with customizable resolution,
brightness, contrast, and vivid color modes.

Features:
  - Startup welcome screen displaying custom project background/graphic
    with graceful fallback and Baskerville Old Face typography overlay.
  - Live ASCII conversion with real-time slider updates (Brightness, Contrast, Detail).
  - 3 Color Modes: Green Matrix, Rainbow Gradient, Classic Monochrome.
  - Deep-black canvas (#000000) for vibrant aesthetic contrast.
  - Modern Visual Studio dark theme (#1E1E1E / #252526 / #0E639C).
  - Export to PNG, HTML, and Copy Plaintext to Clipboard.
  - Optional drag-and-drop support via tkinterdnd2 with graceful fallback.
  - PyInstaller single-file bundle support (dynamic _MEIPASS asset path resolution).
"""

import os
import sys
import colorsys
import tkinter as tk
from tkinter import ttk, filedialog, font as tkfont
from PIL import Image, ImageDraw, ImageFont, ImageTk

# Drag-and-drop is optional. Fall back gracefully if tkinterdnd2 is unavailable.
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

# Characters ordered from "emptiest" looking glyph to "densest".
RAMP = " .'`,:;\"^~-_+<>i!lI?/\\|()1{}[]t7fjxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

# Monospaced font strictly for ASCII rendering grid fidelity
MONO_FONT_FAMILY = "Courier New"
MONO_FONT_SIZE = 8

# Dark Theme Visual Palette
COLOR_BG = "#1E1E1E"              # Main window background (charcoal)
COLOR_PANEL = "#252526"           # Control panel toolbar
COLOR_PANEL_BORDER = "#333333"    # Divider borders
COLOR_CANVAS = "#000000"          # True deep-black canvas
COLOR_TEXT = "#E0E0E0"            # High-contrast primary text
COLOR_TEXT_MUTED = "#9E9E9E"      # Secondary / label text
COLOR_ACCENT = "#0E639C"          # Primary button background
COLOR_ACCENT_HOVER = "#1177BB"    # Primary button hover
COLOR_ACCENT_ACTIVE = "#094771"   # Primary button active
COLOR_BTN_SEC = "#2D2D30"         # Secondary button background
COLOR_BTN_SEC_HOVER = "#3E3E42"   # Secondary button hover
COLOR_BTN_SEC_BORDER = "#454545"  # Secondary button border
COLOR_STATUS = "#141414"          # Status bar background
COLOR_STATUS_BORDER = "#2B2B2B"   # Status bar border
COLOR_SLIDER_TROUGH = "#333333"   # Slider trough color
COLOR_CARD_BG = "#18181A"         # Welcome card background
COLOR_CARD_BORDER = "#2F2F35"     # Welcome card border


def get_resource_path(relative_path):
    """
    Get absolute path to resource, resolving properly in both
    standard development and PyInstaller single-file bundle modes.
    """
    # PyInstaller creates a temp folder and stores path in _MEIPASS
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    target = os.path.join(base_path, relative_path)
    if os.path.exists(target):
        return target

    # Also check current working directory
    cwd_target = os.path.join(os.getcwd(), relative_path)
    if os.path.exists(cwd_target):
        return cwd_target

    return target


def find_welcome_image():
    """
    Look for candidate welcome / background images in project folders.
    """
    candidates = [
        os.path.join("assets", "welcome.png"),
        os.path.join("assets", "welcome.jpg"),
        os.path.join("assets", "welcome.jpeg"),
        "background.png",
        "background.jpg",
        "background.jpeg",
        "ascii.jpeg",
        "ascii.jpg",
        "ascii.png",
        "welcome.png",
        "welcome.jpg",
    ]
    for rel in candidates:
        path = get_resource_path(rel)
        if os.path.isfile(path):
            return path
    return None


def resolve_ui_font_family():
    """
    Resolve the primary UI font family to 'Baskerville Old Face' with
    standard serif fallbacks ('Baskerville', 'Georgia', 'serif').
    """
    try:
        available = set(tkfont.families())
        for preferred in ["Baskerville Old Face", "Baskerville", "Georgia"]:
            if preferred in available:
                return preferred
    except Exception:
        pass
    return "Georgia"


class AsciiArtStudio:
    def __init__(self, root):
        self.root = root
        self.root.title("ASCII Art Studio - Modern Visual Studio Edition")
        self.root.geometry("1200x820")
        self.root.minsize(960, 640)
        self.root.configure(bg=COLOR_BG)

        # Typography configuration
        self.ui_font_family = resolve_ui_font_family()
        self.font_title = (self.ui_font_family, 13, "bold")
        self.font_ui = (self.ui_font_family, 10)
        self.font_ui_bold = (self.ui_font_family, 10, "bold")
        self.font_ui_small = (self.ui_font_family, 9)
        self.font_status = (self.ui_font_family, 9)

        # State variables
        self.source_image = None       # PIL Image, original
        self.ascii_chars = []          # 2D list of characters
        self.ascii_colors = []         # 2D list of "#rrggbb" strings
        self.grid_cols = 120
        self.grid_rows = 60

        # Welcome screen state
        self.welcome_img_path = find_welcome_image()
        self.welcome_raw_image = None
        self.welcome_photo_image = None
        if self.welcome_img_path:
            try:
                self.welcome_raw_image = Image.open(self.welcome_img_path).convert("RGB")
            except Exception:
                self.welcome_raw_image = None

        # Monospace font for ASCII rendering
        self.mono_font = tkfont.Font(family=MONO_FONT_FAMILY, size=MONO_FONT_SIZE)
        self.cell_w = self.mono_font.measure("X")
        self.cell_h = self.mono_font.metrics("linespace")

        # Configure styles & build UI
        self._configure_ttk_styles()
        self._build_ui()

        # Drag-and-drop setup
        if DND_AVAILABLE:
            self._enable_drag_and_drop()
            self.status.set("Ready. Drag & drop an image here or click 'Upload Image' to begin.")
        else:
            self.status.set("Drag & drop unavailable (install 'tkinterdnd2'). Use 'Upload Image' to begin.")

        # Render initial welcome state once canvas is drawn
        self.root.after(100, self._render_welcome_screen)

    # ------------------------------------------------------------- STYLES

    def _configure_ttk_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        # Configure common widget styles
        style.configure(".", background=COLOR_PANEL, foreground=COLOR_TEXT, font=self.font_ui)
        style.configure("TFrame", background=COLOR_PANEL)
        style.configure("Dark.TFrame", background=COLOR_BG)
        style.configure("TLabel", background=COLOR_PANEL, foreground=COLOR_TEXT, font=self.font_ui)
        style.configure("Muted.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXT_MUTED, font=self.font_ui_small)
        style.configure("Title.TLabel", background=COLOR_PANEL, foreground="#FFFFFF", font=self.font_title)
        style.configure("Status.TLabel", background=COLOR_STATUS, foreground=COLOR_TEXT_MUTED, font=self.font_status)

        # Modern OptionMenu / Combobox
        style.configure(
            "TMenubutton",
            background=COLOR_BTN_SEC,
            foreground=COLOR_TEXT,
            font=self.font_ui,
            borderwidth=1,
            relief="solid",
            padding=(8, 4),
        )
        style.map(
            "TMenubutton",
            background=[("active", COLOR_BTN_SEC_HOVER), ("pressed", COLOR_BG)],
            foreground=[("active", "#FFFFFF")],
        )

        # Custom Scrollbars
        style.configure(
            "Vertical.TScrollbar",
            background="#2D2D30",
            troughcolor="#1A1A1A",
            bordercolor="#1A1A1A",
            arrowcolor="#AAAAAA",
            relief="flat",
        )
        style.configure(
            "Horizontal.TScrollbar",
            background="#2D2D30",
            troughcolor="#1A1A1A",
            bordercolor="#1A1A1A",
            arrowcolor="#AAAAAA",
            relief="flat",
        )

    # ------------------------------------------------------------- UI BUILD

    def _build_ui(self):
        # 1. Top Control Bar (Toolbar)
        top_bar = tk.Frame(self.root, bg=COLOR_PANEL, bd=0, highlightthickness=0)
        top_bar.pack(side="top", fill="x")

        # Top border line for subtle elevation
        divider_bottom = tk.Frame(self.root, bg=COLOR_PANEL_BORDER, height=1)
        divider_bottom.pack(side="top", fill="x")

        # Ribbon inner container
        ribbon = tk.Frame(top_bar, bg=COLOR_PANEL, padx=12, pady=10)
        ribbon.pack(side="top", fill="x")

        # Left Section: Upload Button
        self.btn_upload = self._create_custom_button(
            ribbon,
            text=" Upload Image ",
            command=self.choose_and_load_image,
            primary=True,
        )
        self.btn_upload.pack(side="left", padx=(0, 16))

        # Middle Section: Sliders (Brightness, Contrast, Detail)
        self.brightness = tk.IntVar(value=0)
        self.contrast = tk.IntVar(value=0)
        self.density = tk.IntVar(value=120)
        self.color_mode = tk.StringVar(value="Green Matrix")

        self.lbl_bright = self._add_slider_control(ribbon, "Brightness", self.brightness, -100, 100)
        self.lbl_contrast = self._add_slider_control(ribbon, "Contrast", self.contrast, -100, 100)
        self.lbl_detail = self._add_slider_control(ribbon, "Detail", self.density, 30, 300)

        # Color Mode Selector
        mode_frame = tk.Frame(ribbon, bg=COLOR_PANEL)
        mode_frame.pack(side="left", padx=(12, 16))

        lbl_mode = tk.Label(mode_frame, text="Color Mode", font=self.font_ui_small, bg=COLOR_PANEL, fg=COLOR_TEXT_MUTED)
        lbl_mode.pack(anchor="w")

        mode_menu = ttk.OptionMenu(
            mode_frame,
            self.color_mode,
            self.color_mode.get(),
            "Green Matrix",
            "Rainbow Gradient",
            "Classic Monochrome",
            command=lambda _: self.reconvert_and_render(),
        )
        mode_menu.pack(anchor="w", pady=(2, 0))

        # Right Section: Export Actions
        export_frame = tk.Frame(ribbon, bg=COLOR_PANEL)
        export_frame.pack(side="right")

        self.btn_export_html = self._create_custom_button(
            export_frame, text="Export HTML", command=self.export_html, primary=False
        )
        self.btn_export_html.pack(side="right", padx=(4, 0))

        self.btn_export_png = self._create_custom_button(
            export_frame, text="Export PNG", command=self.export_png, primary=False
        )
        self.btn_export_png.pack(side="right", padx=4)

        self.btn_copy = self._create_custom_button(
            export_frame, text="Copy to Clipboard", command=self.copy_to_clipboard, primary=False
        )
        self.btn_copy.pack(side="right", padx=4)

        # 2. Central Scrollable True-Black Canvas
        canvas_container = tk.Frame(self.root, bg=COLOR_BG, bd=0, highlightthickness=0)
        canvas_container.pack(side="top", fill="both", expand=True, padx=8, pady=8)

        canvas_border = tk.Frame(canvas_container, bg=COLOR_PANEL_BORDER, bd=1)
        canvas_border.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            canvas_border,
            background=COLOR_CANVAS,
            highlightthickness=0,
            bd=0,
        )
        self.vbar = ttk.Scrollbar(canvas_border, orient="vertical", command=self.canvas.yview, style="Vertical.TScrollbar")
        self.hbar = ttk.Scrollbar(canvas_border, orient="horizontal", command=self.canvas.xview, style="Horizontal.TScrollbar")
        self.canvas.configure(yscrollcommand=self.vbar.set, xscrollcommand=self.hbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.vbar.grid(row=0, column=1, sticky="ns")
        self.hbar.grid(row=1, column=0, sticky="ew")
        canvas_border.rowconfigure(0, weight=1)
        canvas_border.columnconfigure(0, weight=1)

        # Canvas resize listener to handle dynamic welcome screen fitting
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        # 3. Bottom Status Bar
        status_bar = tk.Frame(self.root, bg=COLOR_STATUS, bd=0, height=28)
        status_bar.pack(side="bottom", fill="x")

        status_divider = tk.Frame(status_bar, bg=COLOR_STATUS_BORDER, height=1)
        status_divider.pack(side="top", fill="x")

        status_content = tk.Frame(status_bar, bg=COLOR_STATUS, padx=12, pady=4)
        status_content.pack(fill="x")

        self.status = tk.StringVar(value="Initializing...")
        lbl_status = tk.Label(
            status_content,
            textvariable=self.status,
            bg=COLOR_STATUS,
            fg=COLOR_TEXT_MUTED,
            font=self.font_status,
            anchor="w",
        )
        lbl_status.pack(side="left")

        self.lbl_stats = tk.Label(
            status_content,
            text=f"Font: {self.ui_font_family} | Output: {MONO_FONT_FAMILY}",
            bg=COLOR_STATUS,
            fg=COLOR_TEXT_MUTED,
            font=self.font_status,
            anchor="e",
        )
        self.lbl_stats.pack(side="right")

    def _create_custom_button(self, parent, text, command, primary=False):
        """
        Creates a custom-styled button with crisp dark-theme borders,
        Baskerville typography, and smooth hover feedback.
        """
        bg_color = COLOR_ACCENT if primary else COLOR_BTN_SEC
        hover_color = COLOR_ACCENT_HOVER if primary else COLOR_BTN_SEC_HOVER
        active_color = COLOR_ACCENT_ACTIVE if primary else COLOR_BG
        fg_color = "#FFFFFF" if primary else COLOR_TEXT
        bd_color = COLOR_ACCENT if primary else COLOR_BTN_SEC_BORDER

        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=self.font_ui_bold if primary else self.font_ui,
            bg=bg_color,
            fg=fg_color,
            activebackground=active_color,
            activeforeground="#FFFFFF",
            relief="flat",
            bd=1,
            highlightthickness=0,
            cursor="hand2",
            padx=12,
            pady=5,
        )

        def on_enter(e):
            if btn["state"] != "disabled":
                btn.configure(bg=hover_color)

        def on_leave(e):
            if btn["state"] != "disabled":
                btn.configure(bg=bg_color)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def _add_slider_control(self, parent, label_text, var, lo, hi):
        """
        Builds a modern slider with live value indicator and Baskerville typography.
        """
        frame = tk.Frame(parent, bg=COLOR_PANEL)
        frame.pack(side="left", padx=8)

        header_frame = tk.Frame(frame, bg=COLOR_PANEL)
        header_frame.pack(fill="x")

        lbl_title = tk.Label(header_frame, text=label_text, font=self.font_ui_small, bg=COLOR_PANEL, fg=COLOR_TEXT_MUTED)
        lbl_title.pack(side="left")

        lbl_val = tk.Label(header_frame, text=f"{var.get()}", font=self.font_ui_small, bg=COLOR_PANEL, fg=COLOR_TEXT)
        lbl_val.pack(side="right")

        def on_slide(v):
            val_int = int(float(v))
            lbl_val.config(text=f"{val_int}")
            self.reconvert_and_render()

        scale = tk.Scale(
            frame,
            from_=lo,
            to=hi,
            orient="horizontal",
            length=110,
            variable=var,
            command=on_slide,
            showvalue=0,
            bg=COLOR_PANEL,
            fg=COLOR_TEXT,
            troughcolor=COLOR_SLIDER_TROUGH,
            highlightthickness=0,
            bd=0,
            activebackground=COLOR_ACCENT_HOVER,
            sliderrelief="flat",
            width=10,
        )
        scale.pack(pady=(2, 0))
        return lbl_val

    # ------------------------------------------------------------- WELCOME STATE

    def _on_canvas_resize(self, event):
        """
        If no image has been processed yet, keep the welcome screen
        properly scaled and centered within the newly resized canvas.
        """
        if self.source_image is None:
            self._render_welcome_screen()

    def _render_welcome_screen(self):
        """
        Draws the startup state: loads the custom welcome image scaled to fit,
        or gracefully renders a dark background if missing, with an elegant
        Baskerville Old Face helper overlay.
        """
        if self.source_image is not None:
            return

        self.canvas.delete("all")
        canvas_w = max(self.canvas.winfo_width(), 700)
        canvas_h = max(self.canvas.winfo_height(), 480)

        # Draw deep-black base
        self.canvas.create_rectangle(0, 0, canvas_w, canvas_h, fill=COLOR_CANVAS, outline="")

        has_bg_image = False
        if self.welcome_raw_image:
            try:
                # Scale welcome image to fit within canvas margins preserving aspect ratio
                max_w = max(100, canvas_w - 60)
                max_h = max(100, canvas_h - 60)
                img_w, img_h = self.welcome_raw_image.size

                scale = min(max_w / img_w, max_h / img_h, 1.0)
                new_w = max(1, int(img_w * scale))
                new_h = max(1, int(img_h * scale))

                resized = self.welcome_raw_image.resize((new_w, new_h), Image.LANCZOS)
                self.welcome_photo_image = ImageTk.PhotoImage(resized)

                center_x = canvas_w // 2
                center_y = canvas_h // 2
                self.canvas.create_image(center_x, center_y, image=self.welcome_photo_image, anchor="center")
                has_bg_image = True
            except Exception as e:
                has_bg_image = False

        center_x = canvas_w // 2
        center_y = canvas_h // 2

        # Overlay text & prompt banner in Baskerville Old Face
        card_w = min(560, canvas_w - 40)
        card_h = 130
        x1 = center_x - (card_w // 2)
        y1 = center_y + (canvas_h // 5) if has_bg_image else center_y - (card_h // 2)
        x2 = x1 + card_w
        y2 = y1 + card_h

        # Semi-transparent / framed background card for the helper overlay
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=COLOR_CARD_BG,
            outline=COLOR_CARD_BORDER,
            width=1.5,
        )

        title_font = (self.ui_font_family, 18, "bold")
        sub_font = (self.ui_font_family, 12, "italic")
        badge_font = (self.ui_font_family, 9)

        # Header Title
        self.canvas.create_text(
            center_x,
            y1 + 30,
            text="Interactive ASCII Art Studio",
            fill="#FFFFFF",
            font=title_font,
            anchor="center",
        )

        # Helper Prompt
        self.canvas.create_text(
            center_x,
            y1 + 65,
            text="Drag & Drop an image here or click 'Upload Image' to begin",
            fill="#4EC9B0",
            font=sub_font,
            anchor="center",
        )

        # Drag-and-drop availability badge
        dnd_note = "Drag & Drop Supported" if DND_AVAILABLE else "Upload via 'Upload Image' button"
        self.canvas.create_text(
            center_x,
            y1 + 98,
            text=f"• {dnd_note} • Ready for PNG, JPG, WEBP, GIF, BMP •",
            fill=COLOR_TEXT_MUTED,
            font=badge_font,
            anchor="center",
        )

        self.canvas.configure(scrollregion=(0, 0, canvas_w, canvas_h))

    # ------------------------------------------------------------- DRAG & DROP

    def _enable_drag_and_drop(self):
        try:
            self.canvas.drop_target_register(DND_FILES)
            self.canvas.dnd_bind("<<Drop>>", self._on_drop)
        except Exception as ex:
            self.status.set(f"Drag & drop initialization note: {ex}")

    def _on_drop(self, event):
        raw = event.data.strip()
        paths = self.root.tk.splitlist(raw)
        if paths:
            self.load_image(paths[0])

    def choose_and_load_image(self):
        path = filedialog.askopenfilename(
            title="Upload Image for ASCII Conversion",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                ("All Files", "*.*"),
            ],
        )
        if path:
            self.load_image(path)

    def load_image(self, path):
        try:
            img = Image.open(path).convert("RGB")
        except Exception as ex:
            self.status.set(f"Error loading image: {ex}")
            return

        self.source_image = img
        base_name = os.path.basename(path)
        self.status.set(f"Loaded: {base_name} ({img.width}x{img.height}px)")
        self.reconvert_and_render()

    # ------------------------------------------------------------- CONVERSION LOGIC

    def reconvert_and_render(self):
        if self.source_image is None:
            return

        cols = int(self.density.get())
        w, h = self.source_image.size
        # 0.5 corrects for monospace character height being ~twice its width
        rows = max(1, int((h / w) * cols * 0.5))
        self.grid_cols, self.grid_rows = cols, rows

        small = self.source_image.resize((cols, rows), Image.LANCZOS)
        pixels = small.load()

        brightness_adj = self.brightness.get() * 1.5           # -150..150
        contrast_raw = self.contrast.get() * 2.55                # -255..255
        contrast_factor = (259.0 * (contrast_raw + 255)) / (255.0 * (259 - contrast_raw))
        mode = self.color_mode.get()

        chars = [[" "] * cols for _ in range(rows)]
        colors = [["#000000"] * cols for _ in range(rows)]

        ramp_len = len(RAMP) - 1

        for r in range(rows):
            for c in range(cols):
                red, green, blue = pixels[c, r]
                luminance = 0.299 * red + 0.587 * green + 0.114 * blue
                adjusted = contrast_factor * (luminance - 128) + 128 + brightness_adj
                adjusted = max(0, min(255, adjusted))

                ramp_index = int(adjusted / 255.0 * ramp_len)
                chars[r][c] = RAMP[ramp_index]
                colors[r][c] = self._color_for(mode, adjusted, r, c, rows, cols)

        self.ascii_chars = chars
        self.ascii_colors = colors
        self._render_canvas()
        self.lbl_stats.config(
            text=f"Resolution: {cols}x{rows} | Mode: {mode} | Font: {self.ui_font_family}"
        )

    def _color_for(self, mode, brightness, row, col, rows, cols):
        level = brightness / 255.0
        if mode == "Green Matrix":
            g = int(60 + level * 195)
            return f"#00{g:02x}00"
        elif mode == "Rainbow Gradient":
            hue = ((col / cols) + (row / rows)) / 2.0
            r, g, b = self._hsv_to_rgb(hue, 1.0, max(0.2, level))
            return f"#{r:02x}{g:02x}{b:02x}"
        else:  # Classic Monochrome
            v = int(level * 255)
            return f"#{v:02x}{v:02x}{v:02x}"

    @staticmethod
    def _hsv_to_rgb(h, s, v):
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return int(r * 255), int(g * 255), int(b * 255)

    # ------------------------------------------------------------- CANVAS RENDER

    def _render_canvas(self):
        """
        Draws the live ASCII art characters onto the deep-black canvas.
        """
        self.canvas.delete("all")
        rows, cols = len(self.ascii_chars), self.grid_cols
        total_w = cols * self.cell_w
        total_h = rows * self.cell_h

        # True-black backdrop
        self.canvas.create_rectangle(0, 0, total_w, total_h, fill=COLOR_CANVAS, outline="")

        for r in range(rows):
            y = r * self.cell_h
            for c in range(cols):
                ch = self.ascii_chars[r][c]
                if ch == " ":
                    continue
                self.canvas.create_text(
                    c * self.cell_w,
                    y,
                    text=ch,
                    anchor="nw",
                    fill=self.ascii_colors[r][c],
                    font=self.mono_font,
                )

        self.canvas.configure(scrollregion=(0, 0, total_w, total_h))

    # ------------------------------------------------------------- EXPORT ACTIONS

    def _plain_text(self):
        return "\n".join("".join(row) for row in self.ascii_chars)

    def copy_to_clipboard(self):
        text = self._plain_text()
        if not text:
            self.status.set("Nothing to copy yet - upload an image first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        self.status.set("ASCII art copied to clipboard as plain text!")

    def export_png(self):
        if not self.ascii_chars:
            self.status.set("Nothing to export yet - upload an image first.")
            return

        path = filedialog.asksaveasfilename(
            title="Export ASCII Art as PNG",
            defaultextension=".png",
            initialfile="ascii-art.png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
        )
        if not path:
            return

        rows, cols = len(self.ascii_chars), self.grid_cols
        img = Image.new("RGB", (cols * self.cell_w, rows * self.cell_h), COLOR_CANVAS)
        draw = ImageDraw.Draw(img)

        try:
            pil_font = ImageFont.truetype("DejaVuSansMono.ttf", MONO_FONT_SIZE + 4)
        except Exception:
            try:
                pil_font = ImageFont.truetype("cour.ttf", MONO_FONT_SIZE + 4)
            except Exception:
                pil_font = ImageFont.load_default()

        for r in range(rows):
            for c in range(cols):
                ch = self.ascii_chars[r][c]
                if ch == " ":
                    continue
                draw.text(
                    (c * self.cell_w, r * self.cell_h),
                    ch,
                    fill=self.ascii_colors[r][c],
                    font=pil_font,
                )

        img.save(path)
        self.status.set(f"Exported PNG successfully to {os.path.basename(path)}")

    def export_html(self):
        if not self.ascii_chars:
            self.status.set("Nothing to export yet - upload an image first.")
            return

        path = filedialog.asksaveasfilename(
            title="Export ASCII Art as HTML",
            defaultextension=".html",
            initialfile="ascii-art.html",
            filetypes=[("HTML File", "*.html"), ("All Files", "*.*")],
        )
        if not path:
            return

        parts = [
            "<!DOCTYPE html>",
            "<html lang='en'>",
            "<head>",
            "  <meta charset='utf-8'>",
            "  <title>ASCII Art Studio Export</title>",
            "  <style>",
            "    body { background-color: #000000; margin: 0; padding: 24px; display: flex; justify-content: center; }",
            "    pre { font-family: 'Courier New', Consolas, monospace; line-height: 1.0; letter-spacing: 0; font-size: 10px; }",
            "  </style>",
            "</head>",
            "<body>",
            "<pre>",
        ]
        for r, row in enumerate(self.ascii_chars):
            for c, ch in enumerate(row):
                safe = {"&": "&amp;", "<": "&lt;", ">": "&gt;", " ": "&nbsp;"}.get(ch, ch)
                parts.append(f"<span style='color:{self.ascii_colors[r][c]}'>{safe}</span>")
            parts.append("\n")
        parts.append("</pre></body></html>")

        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(parts))
        self.status.set(f"Exported HTML successfully to {os.path.basename(path)}")


def main():
    root = TkinterDnD.Tk() if DND_AVAILABLE else tk.Tk()
    AsciiArtStudio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
