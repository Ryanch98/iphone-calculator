"""Main Tkinter application and calculator interaction controller."""

from __future__ import annotations

import random
import tkinter as tk
from pathlib import Path

from calculator import CalculatorEngine, CalculationError, HistoryStore
from . import theme
from .widgets import RoundButton


STANDARD_BUTTONS = [
    ["⌫", "AC", "%", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["+/-", "0", ".", "="],
]
SCIENTIFIC_BUTTONS = [
    ["(", ")", "mc", "m+", "m-", "mr"],
    ["2nd", "x²", "x³", "xʸ", "eˣ", "10ˣ"],
    ["1/x", "²√x", "³√x", "ʸ√x", "ln", "log"],
    ["n!", "sin", "cos", "tan", "e", "EE"],
    ["Rand", "sinh", "cosh", "tanh", "π", "Rad"],
]
SCIENTIFIC_FUNCTIONS = {
    "sin": "sin(", "cos": "cos(", "tan": "tan(",
    "ln": "ln(", "log": "log(", "²√x": "sqrt(", "³√x": "cbrt(",
    "eˣ": "exp(", "10ˣ": "tenpow(", "sinh": "sinh(",
    "cosh": "cosh(", "tanh": "tanh(",
}


class CalculatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("iPhone Calculator")
        self.root.geometry(f"{theme.WINDOW_WIDTH}x{theme.WINDOW_HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=theme.BLACK)

        self.engine = CalculatorEngine()
        self.memory = 0.0
        self.scientific_mode = False
        self.second_mode = False
        self.history_visible = False
        self.history_store = HistoryStore(Path(__file__).resolve().parents[1] / "calculator_history.json")
        self.expression = tk.StringVar()
        self.history_text = tk.StringVar()

        self._build_layout()
        self._refresh_history()
        self.root.bind_all("<Key>", self._handle_keyboard)

    def _build_layout(self):
        header = tk.Frame(self.root, bg=theme.BLACK)
        header.pack(fill="x", padx=25, pady=(25, 8))

        self.history_toggle = tk.Label(header, text="▦", bg="#222222", fg=theme.WHITE,
                                       font=("Arial", 19), width=2, cursor="hand2")
        self.history_toggle.pack(side="right")
        self.history_toggle.bind("<Button-1>", lambda _event: self.toggle_history())

        self.mode_toggle = tk.Label(header, text="ƒx", bg="#222222", fg=theme.WHITE,
                                     font=("Arial", 19), width=2, cursor="hand2")
        self.mode_toggle.pack(side="left")
        self.mode_toggle.bind("<Button-1>", lambda _event: self.switch_mode())

        self.display_frame = tk.Frame(self.root, bg=theme.BLACK)
        self.display_frame.pack(fill="x", padx=30, pady=(95, 15))
        tk.Label(self.display_frame, textvariable=self.history_text, bg=theme.BLACK,
                 fg=theme.GRAY, font=("Arial", 17), anchor="e").pack(fill="x")
        tk.Entry(self.display_frame, textvariable=self.expression, font=("Arial", 43),
                 justify="right", state="readonly", readonlybackground=theme.BLACK,
                 fg=theme.WHITE, bd=0, highlightthickness=0).pack(fill="x", pady=(5, 0))

        self.history_frame = tk.Frame(self.root, bg=theme.PANEL)
        tk.Label(self.history_frame, text="Calculation History", bg=theme.PANEL,
                 fg=theme.WHITE, font=("Arial", 18, "bold")).pack(anchor="w", padx=15, pady=10)
        self.history_list = tk.Listbox(self.history_frame, bg=theme.PANEL, fg=theme.WHITE,
                                       font=("Arial", 14), selectbackground=theme.ORANGE,
                                       selectforeground=theme.WHITE, bd=0, highlightthickness=0, height=5)
        self.history_list.pack(fill="both", expand=True, padx=10)
        self.history_list.bind("<<ListboxSelect>>", self._select_history)
        tk.Button(self.history_frame, text="Clear History", bg=theme.ORANGE, fg=theme.WHITE,
                  font=("Arial", 12, "bold"), bd=0, command=self.clear_history).pack(
                      anchor="e", padx=12, pady=10)

        self.buttons_frame = tk.Frame(self.root, bg=theme.BLACK)
        self.buttons_frame.pack(fill="both", expand=True, padx=25, pady=(5, 25))
        self._build_buttons()

    def _button_style(self, value, row_index, column_index):
        if not self.scientific_mode:
            if row_index == 0 and column_index < 3:
                return theme.LIGHT, theme.BLACK, "pill", 30
            if column_index == 3:
                return theme.ORANGE, theme.WHITE, "pill", 30
            return theme.DARK, theme.WHITE, "pill", 30
        if value in {"AC", "%", "⌫"}:
            return theme.LIGHT, theme.BLACK, "circle", 18
        if value in {"÷", "×", "-", "+", "="}:
            return theme.ORANGE, theme.WHITE, "circle", 24
        return theme.DARK, theme.WHITE, "circle", 15

    def _build_buttons(self):
        for child in self.buttons_frame.winfo_children():
            child.destroy()
        for index in range(6 if self.scientific_mode else 4):
            self.buttons_frame.columnconfigure(index, weight=1, uniform="columns")

        if self.scientific_mode:
            scientific_frame = tk.Frame(self.buttons_frame, bg=theme.BLACK)
            scientific_frame.pack(fill="both", expand=True)
            for column in range(6):
                scientific_frame.columnconfigure(column, weight=1, uniform="scientific")
            for row_index, row in enumerate(SCIENTIFIC_BUTTONS):
                scientific_frame.rowconfigure(row_index, weight=1, uniform="scientific_rows")
                for column_index, value in enumerate(row):
                    button = RoundButton(scientific_frame, value, self.handle_button,
                                         theme.DARK, theme.WHITE, font_size=15)
                    button.grid(row=row_index, column=column_index, sticky="nsew", padx=1, pady=2)

        standard_frame = tk.Frame(self.buttons_frame, bg=theme.BLACK)
        standard_frame.pack(fill="both", expand=True)
        for column in range(4):
            standard_frame.columnconfigure(column, weight=1, uniform="standard")
        for row_index, row in enumerate(STANDARD_BUTTONS):
            standard_frame.rowconfigure(row_index, weight=1, uniform="standard_rows")
            for column_index, value in enumerate(row):
                bg, fg, shape, font_size = self._button_style(value, row_index, column_index)
                button = RoundButton(standard_frame, value, self.handle_button, bg, fg,
                                     font_size=font_size, shape=shape)
                button.grid(row=row_index, column=column_index, sticky="nsew", padx=2, pady=2)

    def switch_mode(self):
        self.scientific_mode = not self.scientific_mode
        self.display_frame.pack_configure(pady=(55 if self.scientific_mode else 95, 12))
        self._build_buttons()

    def toggle_history(self):
        self.history_visible = not self.history_visible
        if self.history_visible:
            self.history_frame.pack(before=self.buttons_frame, fill="x", padx=15, pady=5)
            self._refresh_history()
        else:
            self.history_frame.pack_forget()

    def _refresh_history(self):
        self.history_list.delete(0, tk.END)
        for item in reversed(self.history_store.entries):
            self.history_list.insert(tk.END, f"{item['expression']} = {item['result']}")

    def _select_history(self, _event=None):
        selection = self.history_list.curselection()
        if selection:
            index = len(self.history_store.entries) - 1 - selection[0]
            self.expression.set(self.history_store.entries[index]["result"])

    def clear_history(self):
        self.history_store.clear()
        self._refresh_history()
        self.history_text.set("")

    def _calculate(self):
        original = self.expression.get().strip()
        try:
            result = self.engine.evaluate(original)
            formatted = self.engine.format_result(result)
        except (CalculationError, ArithmeticError):
            self.expression.set("Math Error")
            return
        self.history_text.set(f"{original} =")
        self.expression.set(formatted)
        try:
            self.history_store.add(original, formatted)
            self._refresh_history()
        except OSError:
            self.history_text.set("Result calculated (history could not be saved)")

    def _append(self, value):
        current = self.expression.get()
        if current == "Math Error" or current.startswith("Cannot"):
            current = ""
        self.expression.set(current + value)

    def _wrap_current(self, prefix, suffix=")"):
        current = self.expression.get()
        if current:
            self.expression.set(f"{prefix}{current}{suffix}")

    def handle_button(self, value):
        current = self.expression.get()
        if value == "AC":
            self.expression.set("")
            self.history_text.set("")
        elif value == "⌫":
            self.expression.set(current[:-1])
        elif value == "=":
            self._calculate()
        elif value == "%":
            self._append("/100")
        elif value == "+/-":
            if current:
                self.expression.set(current[1:] if current.startswith("-") else "-" + current)
        elif value in SCIENTIFIC_FUNCTIONS:
            function = SCIENTIFIC_FUNCTIONS[value]
            if self.second_mode and value in {"sin", "cos", "tan"}:
                function = {"sin": "asin(", "cos": "acos(", "tan": "atan("}[value]
            self._append(function)
        elif value == "2nd":
            self.second_mode = not self.second_mode
        elif value == "x²":
            self._append("**2")
        elif value == "x³":
            self._append("**3")
        elif value == "xʸ":
            self._append("**")
        elif value == "ʸ√x":
            self._append("**(1/")
        elif value == "1/x":
            self._wrap_current("1/(")
        elif value == "n!":
            self._wrap_current("factorial(")
        elif value == "π":
            self._append("π")
        elif value == "e":
            self._append("e")
        elif value == "Rand":
            self._append(str(random.random()))
        elif value == "mc":
            self.memory = 0.0
        elif value in {"m+", "m-"}:
            try:
                number = float(self.engine.evaluate(current))
                self.memory += number if value == "m+" else -number
            except (CalculationError, ValueError, ArithmeticError):
                pass
        elif value == "mr":
            self._append(self.engine.format_result(self.memory))
        elif value == "Rad":
            self.engine.angle_mode = "RAD" if self.engine.angle_mode == "DEG" else "DEG"
        elif value == "EE":
            self._append("e")
        else:
            self._append(value)

    def _handle_keyboard(self, event):
        if event.keysym in {"Return", "KP_Enter"}:
            self._calculate()
            return "break"
        if event.keysym == "BackSpace":
            self.expression.set(self.expression.get()[:-1])
            return "break"
        if event.keysym in {"Escape", "Delete"}:
            self.expression.set("")
            self.history_text.set("")
            return "break"
        if event.char in "0123456789.+-()%":
            self._append(event.char)
            return "break"
        if event.char == "*":
            self._append("×")
            return "break"
        if event.char == "/":
            self._append("÷")
            return "break"
        return "break"


def main():
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
