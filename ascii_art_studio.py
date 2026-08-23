"""
Interactive ASCII Art & Meme Studio (Python version)
-----------------------------------------------------
Drag & drop (or "Load Image") any picture and it is converted live
into ASCII text art. Sliders control brightness, contrast and level
of detail; a dropdown switches the color theme.

HOW THE CONVERSION WORKS (read this if you're learning):
  1. The source image is shrunk down to a small grid of
     "columns x rows" cells (this is the "Detail" slider).
  2. For every cell we read the pixel color and turn it into a
     single brightness number from 0 (black) to 255 (white).
  3. Brightness/Contrast sliders nudge that number up or down.
  4. The number is used as an index into a "ramp" string of
     characters ordered from sparse (' ') to dense ('@').
     Brighter pixels -> denser characters (classic terminal
     ASCII-art / "digital rain" look).
  5. Each character also gets a color depending on the chosen
     theme (Green Matrix, Rainbow Gradient, or Classic Monochrome).

DEPENDENCIES:
    pip install pillow tkinterdnd2 --break-system-packages
    (tkinterdnd2 is optional - only needed for drag & drop. Without
    it, the app still works fully via the "Load Image..." button.)

RUN:
    python3 ascii_art_studio.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, font as tkfont
from PIL import Image, ImageDraw, ImageFont

# Drag-and-drop is optional. Fall back gracefully if the library
# isn't installed - the "Load Image..." button still works.
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

# Characters ordered from "emptiest" looking glyph to "densest".
RAMP = " .'`,:;\"^~-_+<>i!lI?/\\|()1{}[]t7fjxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

FONT_FAMILY = "Courier New"
FONT_SIZE = 8


class AsciiArtStudio:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive ASCII Art & Meme Studio")
        self.root.geometry("1100x750")

        self.source_image = None   # PIL Image, original
        self.ascii_chars = []      # 2D list of characters
        self.ascii_colors = []     # 2D list of "#rrggbb" strings
        self.grid_cols = 120
        self.grid_rows = 60

        self.mono_font = tkfont.Font(family=FONT_FAMILY, size=FONT_SIZE)
        self.cell_w = self.mono_font.measure("X")
        self.cell_h = self.mono_font.metrics("linespace")

        self._build_ui()
        if DND_AVAILABLE:
            self._enable_drag_and_drop()
        else:
            self.status.set('Drag & drop unavailable (install "tkinterdnd2" to enable it). '
                             'Use "Load Image..." instead.')

    # ------------------------------------------------------------- UI

    def _build_ui(self):
        bar = ttk.Frame(self.root, padding=6)
        bar.pack(side="top", fill="x")

        ttk.Button(bar, text="Load Image...", command=self.choose_and_load_image).pack(side="left", padx=4)

        self.brightness = tk.IntVar(value=0)
        self.contrast = tk.IntVar(value=0)
        self.density = tk.IntVar(value=120)
        self.color_mode = tk.StringVar(value="Green Matrix")

        self._add_slider(bar, "Brightness:", self.brightness, -100, 100)
        self._add_slider(bar, "Contrast:", self.contrast, -100, 100)
        self._add_slider(bar, "Detail:", self.density, 30, 300)

        ttk.Label(bar, text="  Color Mode:").pack(side="left")
        mode_menu = ttk.OptionMenu(
            bar, self.color_mode, self.color_mode.get(),
            "Green Matrix", "Rainbow Gradient", "Classic Monochrome",
            command=lambda _: self.reconvert_and_render(),
        )
        mode_menu.pack(side="left", padx=4)

        ttk.Button(bar, text="Copy to Clipboard", command=self.copy_to_clipboard).pack(side="left", padx=4)
        ttk.Button(bar, text="Export PNG", command=self.export_png).pack(side="left", padx=4)
        ttk.Button(bar, text="Export HTML", command=self.export_html).pack(side="left", padx=4)

        # Scrollable black canvas for the ASCII art.
        canvas_frame = ttk.Frame(self.root)
        canvas_frame.pack(side="top", fill="both", expand=True)

        self.canvas = tk.Canvas(canvas_frame, background="black", highlightthickness=0)
        vbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        hbar = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        vbar.grid(row=0, column=1, sticky="ns")
        hbar.grid(row=1, column=0, sticky="ew")
        canvas_frame.rowconfigure(0, weight=1)
        canvas_frame.columnconfigure(0, weight=1)

        self.status = tk.StringVar(value='Drag & drop an image here, or click "Load Image..."')
        ttk.Label(self.root, textvariable=self.status, padding=4).pack(side="bottom", fill="x")

    def _add_slider(self, parent, label, var, lo, hi):
        ttk.Label(parent, text="  " + label).pack(side="left")
        scale = ttk.Scale(
            parent, from_=lo, to=hi, orient="horizontal", length=120,
            variable=var, command=lambda _v: self.reconvert_and_render(),
        )
        scale.pack(side="left", padx=4)

    # ------------------------------------------------------- DRAG & DROP

    def _enable_drag_and_drop(self):
        self.canvas.drop_target_register(DND_FILES)
        self.canvas.dnd_bind("<<Drop>>", self._on_drop)

    def _on_drop(self, event):
        # event.data may contain one or more paths, brace-wrapped if they
        # have spaces, e.g. "{C:/path with space/file.png}"
        raw = event.data.strip()
        paths = self.root.tk.splitlist(raw)
        if paths:
            self.load_image(paths[0])

    def choose_and_load_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.webp")]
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
        self.status.set(f"Loaded: {path}")
        self.reconvert_and_render()

    # ------------------------------------------------------------ CONVERT

    def reconvert_and_render(self):
        if self.source_image is None:
            return

        cols = int(self.density.get())
        w, h = self.source_image.size
        rows = max(1, int((h / w) * cols * 0.5))  # 0.5 corrects for tall/narrow characters
        self.grid_cols, self.grid_rows = cols, rows

        small = self.source_image.resize((cols, rows), Image.LANCZOS)
        pixels = small.load()

        brightness_adj = self.brightness.get() * 1.5           # -150..150
        contrast_raw = self.contrast.get() * 2.55                # -255..255
        contrast_factor = (259.0 * (contrast_raw + 255)) / (255.0 * (259 - contrast_raw))
        mode = self.color_mode.get()

        chars = [[" "] * cols for _ in range(rows)]
        colors = [["#000000"] * cols for _ in range(rows)]

        for r in range(rows):
            for c in range(cols):
                red, green, blue = pixels[c, r]
                luminance = 0.299 * red + 0.587 * green + 0.114 * blue
                adjusted = contrast_factor * (luminance - 128) + 128 + brightness_adj
                adjusted = max(0, min(255, adjusted))

                ramp_index = int(adjusted / 255.0 * (len(RAMP) - 1))
                chars[r][c] = RAMP[ramp_index]
                colors[r][c] = self._color_for(mode, adjusted, r, c, rows, cols)

        self.ascii_chars = chars
        self.ascii_colors = colors
        self._render_canvas()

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
        import colorsys
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return int(r * 255), int(g * 255), int(b * 255)

    # -------------------------------------------------------------- DRAW

    def _render_canvas(self):
        self.canvas.delete("all")
        rows, cols = len(self.ascii_chars), self.grid_cols
        for r in range(rows):
            y = r * self.cell_h
            for c in range(cols):
                ch = self.ascii_chars[r][c]
                if ch == " ":
                    continue
                self.canvas.create_text(
                    c * self.cell_w, y, text=ch, anchor="nw",
                    fill=self.ascii_colors[r][c], font=self.mono_font,
                )
        self.canvas.configure(scrollregion=(0, 0, cols * self.cell_w, rows * self.cell_h))

    # -------------------------------------------------------------- EXPORT

    def _plain_text(self):
        return "\n".join("".join(row) for row in self.ascii_chars)

    def copy_to_clipboard(self):
        text = self._plain_text()
        if not text:
            self.status.set("Nothing to copy yet - load an image first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()  # keeps clipboard contents available after focus changes
        self.status.set("ASCII art copied to clipboard as plain text!")

    def export_png(self):
        if not self.ascii_chars:
            self.status.set("Nothing to export yet - load an image first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", initialfile="ascii-art.png")
        if not path:
            return

        rows, cols = len(self.ascii_chars), self.grid_cols
        img = Image.new("RGB", (cols * self.cell_w, rows * self.cell_h), "black")
        draw = ImageDraw.Draw(img)
        try:
            pil_font = ImageFont.truetype("DejaVuSansMono.ttf", FONT_SIZE + 4)
        except Exception:
            pil_font = ImageFont.load_default()

        for r in range(rows):
            for c in range(cols):
                ch = self.ascii_chars[r][c]
                if ch == " ":
                    continue
                draw.text((c * self.cell_w, r * self.cell_h), ch,
                          fill=self.ascii_colors[r][c], font=pil_font)

        img.save(path)
        self.status.set(f"Exported PNG to {path}")

    def export_html(self):
        if not self.ascii_chars:
            self.status.set("Nothing to export yet - load an image first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".html", initialfile="ascii-art.html")
        if not path:
            return

        parts = [
            "<!DOCTYPE html><html><head><meta charset='utf-8'>",
            "<style>body{background:#000;} pre{font-family:'Courier New',monospace;"
            "line-height:1;letter-spacing:0;font-size:10px;}</style></head><body><pre>",
        ]
        for r, row in enumerate(self.ascii_chars):
            for c, ch in enumerate(row):
                safe = {"&": "&amp;", "<": "&lt;", ">": "&gt;", " ": "&nbsp;"}.get(ch, ch)
                parts.append(f"<span style='color:{self.ascii_colors[r][c]}'>{safe}</span>")
            parts.append("\n")
        parts.append("</pre></body></html>")

        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(parts))
        self.status.set(f"Exported HTML to {path}")


def main():
    root = TkinterDnD.Tk() if DND_AVAILABLE else tk.Tk()
    AsciiArtStudio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
