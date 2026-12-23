"""Reusable Tkinter widgets."""

import tkinter as tk


class RoundButton(tk.Canvas):
    """Canvas button that redraws its rounded background when resized."""

    def __init__(self, parent, text, command, background, foreground, font_size=28, shape="circle"):
        super().__init__(
            parent,
            width=80,
            height=80,
            background=parent.cget("background"),
            highlightthickness=0,
            cursor="hand2",
        )
        self.text = text
        self.command = command
        self.button_background = background
        self.foreground = foreground
        self.font_size = font_size
        self.shape = shape
        self.bind("<Configure>", self._draw)
        self.bind("<Button-1>", self._on_click)

    def _draw(self, event):
        self.delete("all")
        inset = 3
        if self.shape == "pill":
            self.create_oval(inset, inset, event.width-inset, event.height-inset,
                             fill=self.button_background, outline="")
        else:
            diameter = min(event.width, event.height) - 6
            x = (event.width - diameter) / 2
            y = (event.height - diameter) / 2
            self.create_oval(x, y, x+diameter, y+diameter,
                             fill=self.button_background, outline="")
        size = min(self.font_size, max(10, int(min(event.width, event.height) * 0.32)))
        self.create_text(event.width/2, event.height/2, text=self.text,
                         fill=self.foreground, font=("Arial", size))

    def _on_click(self, _event):
        self.command(self.text)
