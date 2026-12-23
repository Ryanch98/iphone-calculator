"""Reusable Tkinter widget factory functions."""

import tkinter as tk
from ui.theme import BLACK


def create_round_button(parent, text, background, foreground, command, shape="circle", font_size=28):
    canvas = tk.Canvas(parent, width=80, height=80, bg=BLACK, highlightthickness=0, cursor="hand2")

    def draw_button(event=None):
        width, height = canvas.winfo_width(), canvas.winfo_height()
        canvas.delete("all")
        padding = 3
        canvas.create_oval(padding, padding, width-padding, height-padding, fill=background, outline="")
        font = max(9, min(font_size, int(height * (0.32 if shape == "circle" else 0.42))))
        canvas.create_text(width/2, height/2, text=text, fill=foreground, font=("Arial", font))

    canvas.bind("<Configure>", draw_button)
    canvas.bind("<Button-1>", lambda event: command(text))
    return canvas


def draw_rounded_rectangle(canvas, x1, y1, x2, y2, radius, color):
    corners = [
        (x1, y1, x1+2*radius, y1+2*radius, 90),
        (x2-2*radius, y1, x2, y1+2*radius, 0),
        (x2-2*radius, y2-2*radius, x2, y2, 270),
        (x1, y2-2*radius, x1+2*radius, y2, 180),
    ]
    for left, top, right, bottom, start in corners:
        canvas.create_arc(left, top, right, bottom, start=start, extent=90, fill=color, outline=color)
    canvas.create_rectangle(x1+radius, y1, x2-radius, y2, fill=color, outline=color)
    canvas.create_rectangle(x1, y1+radius, x2, y2-radius, fill=color, outline=color)
