"""Function-based Tkinter calculator application."""

import os
import random
import tkinter as tk

from calculator.engine import calculate_expression, format_result
from calculator.history import add_history_record, load_history, save_history
from ui.theme import BLACK, DARK, LIGHT, ORANGE, WHITE, GRAY, WINDOW_WIDTH, WINDOW_HEIGHT
from ui.widgets import create_round_button, draw_rounded_rectangle

STANDARD_BUTTONS = [
    ["⌫", "AC", "%", "÷"], ["7", "8", "9", "×"],
    ["4", "5", "6", "-"], ["1", "2", "3", "+"], ["+/-", "0", ".", "="],
]
SCIENTIFIC_BUTTONS = [
    ["(", ")", "mc", "m+", "m-", "mr"],
    ["2nd", "x²", "x³", "xʸ", "eˣ", "10ˣ"],
    ["1/x", "²√x", "³√x", "ʸ√x", "ln", "log"],
    ["n!", "sin", "cos", "tan", "e", "EE"],
    ["Rand", "sinh", "cosh", "tanh", "π", "Rad"],
]


def set_expression(state, value):
    state["expression"].set(value)


def refresh_history(state):
    state["history_list"].delete(0, tk.END)
    for item in reversed(state["history_records"]):
        state["history_list"].insert(tk.END, f'{item["expression"]} = {item["result"]}')


def calculate(state):
    original = state["expression"].get()
    try:
        result = calculate_expression(original, state["degrees"])
        formatted = format_result(result)
        state["history_text"].set(original + " =")
        set_expression(state, formatted)
        add_history_record(state["history_records"], original, formatted, state["history_file"])
        refresh_history(state)
    except ZeroDivisionError:
        set_expression(state, "Cannot divide by zero")
    except (ValueError, SyntaxError, OverflowError, TypeError):
        set_expression(state, "Math Error")
    except OSError:
        set_expression(state, "History save error")


def function_expression(state, name, current):
    if name == "2nd":
        state["inverse_mode"] = not state["inverse_mode"]
        return current
    if state["inverse_mode"] and name in ("sin", "cos", "tan"):
        state["inverse_mode"] = False
        return current + {"sin": "asin(", "cos": "acos(", "tan": "atan("}[name]
    mapping = {
        "sin": "sin(", "cos": "cos(", "tan": "tan(", "log": "log(", "ln": "ln(",
        "√": "sqrt(", "²√x": "sqrt(", "³√x": "cbrt(", "x²": "**2", "x³": "**3",
        "xʸ": "**", "eˣ": "exp(", "10ˣ": "tenpow(", "sinh": "sinh(",
        "cosh": "cosh(", "tanh": "tanh(",
    }
    return current + mapping.get(name, "")


def button_click(state, value):
    current = state["expression"].get()
    if value == "AC":
        set_expression(state, "")
        state["history_text"].set("")
    elif value == "⌫":
        set_expression(state, current[:-1])
    elif value == "=":
        calculate(state)
    elif value == "%":
        set_expression(state, current + "/100")
    elif value == "+/-" and current:
        set_expression(state, current[1:] if current.startswith("-") else "-" + current)
    elif value in ("sin", "cos", "tan", "log", "ln", "√", "²√x", "³√x", "x²", "x³", "xʸ", "eˣ", "10ˣ", "sinh", "cosh", "tanh", "2nd"):
        set_expression(state, function_expression(state, value, current))
    elif value == "1/x":
        set_expression(state, "1/(" + current + ")")
    elif value == "n!":
        set_expression(state, "factorial(" + current + ")")
    elif value == "π":
        set_expression(state, current + "π")
    elif value == "e":
        set_expression(state, current + "e")
    elif value == "Rand":
        set_expression(state, current + str(random.random()))
    elif value == "mc":
        state["memory"] = 0.0
    elif value in ("m+", "m-"):
        try:
            number = float(current)
            state["memory"] += number if value == "m+" else -number
        except ValueError:
            pass
    elif value == "mr":
        set_expression(state, current + str(state["memory"]))
    elif value == "Rad":
        state["degrees"] = not state["degrees"]
        state["angle_label"].configure(text="DEG" if state["degrees"] else "RAD")
    elif value == "EE":
        set_expression(state, current + "*10**")
    elif value == "ʸ√x":
        set_expression(state, current + "**(1/")
    else:
        set_expression(state, current + value)


def choose_history_item(event, state):
    selected = state["history_list"].curselection()
    if selected:
        index = len(state["history_records"]) - 1 - selected[0]
        set_expression(state, state["history_records"][index]["result"])


def clear_history(state):
    state["history_records"].clear()
    save_history(state["history_records"], state["history_file"])
    refresh_history(state)


def toggle_history(state):
    state["history_visible"] = not state["history_visible"]
    if state["history_visible"]:
        state["history_frame"].pack(before=state["button_frame"], fill="x", padx=15, pady=5)
        refresh_history(state)
    else:
        state["history_frame"].pack_forget()


def keyboard_input(event, state):
    key, char = event.keysym, event.char
    if key in ("Return", "KP_Enter"):
        calculate(state)
    elif key == "BackSpace":
        set_expression(state, state["expression"].get()[:-1])
    elif key in ("Escape", "Delete"):
        set_expression(state, "")
        state["history_text"].set("")
    elif key == "asterisk":
        set_expression(state, state["expression"].get() + "×")
    elif key == "slash":
        set_expression(state, state["expression"].get() + "÷")
    elif char and char in "0123456789.+-()%":
        set_expression(state, state["expression"].get() + char)
    return "break"


def button_colors(row_index, column_index):
    if row_index == 0 and column_index < 3:
        return LIGHT, BLACK
    if column_index == 3:
        return ORANGE, WHITE
    return DARK, WHITE


def build_buttons(state):
    frame = state["button_frame"]
    for widget in frame.winfo_children():
        widget.destroy()
    scientific = state["scientific_mode"]
    rows = (SCIENTIFIC_BUTTONS if scientific else []) + STANDARD_BUTTONS
    column_count = 12 if scientific else 4
    for column in range(column_count):
        frame.columnconfigure(column, weight=1, uniform="columns")
    for row_index, row in enumerate(rows):
        frame.rowconfigure(row_index, weight=1, uniform="rows")
        for column_index, value in enumerate(row):
            if scientific and row_index < len(SCIENTIFIC_BUTTONS):
                background, foreground, shape, span, column, font_size = DARK, WHITE, "circle", 2, column_index * 2, 14
            else:
                standard_row = row_index - (len(SCIENTIFIC_BUTTONS) if scientific else 0)
                background, foreground = button_colors(standard_row, column_index)
                shape, span = ("pill", 3) if scientific else ("circle", 1)
                column = column_index * 3 if scientific else column_index
                font_size = 29 if scientific else 34
            widget = create_round_button(frame, value, background, foreground, lambda item: button_click(state, item), shape, font_size)
            widget.grid(row=row_index, column=column, columnspan=span, sticky="nsew", padx=2, pady=2)


def switch_mode(state):
    state["scientific_mode"] = not state["scientific_mode"]
    build_buttons(state)


def create_history_panel(state, root):
    panel = tk.Frame(root, bg="#1C1C1E")
    state["history_frame"] = panel
    tk.Label(panel, text="Calculation History", bg="#1C1C1E", fg=WHITE, font=("Arial", 18, "bold")).pack(anchor="w", padx=15, pady=10)
    history_list = tk.Listbox(panel, bg="#1C1C1E", fg=WHITE, font=("Arial", 15), selectbackground=ORANGE, selectforeground=WHITE, bd=0, highlightthickness=0, height=5)
    history_list.pack(fill="both", expand=True, padx=10)
    history_list.bind("<<ListboxSelect>>", lambda event: choose_history_item(event, state))
    state["history_list"] = history_list
    tk.Button(panel, text="Clear History", bg=ORANGE, fg=WHITE, font=("Arial", 12, "bold"), bd=0, command=lambda: clear_history(state)).pack(anchor="e", padx=12, pady=10)


def create_display(state, root):
    frame = tk.Frame(root, bg=BLACK)
    frame.pack(fill="x", padx=30, pady=(75, 15))
    tk.Label(frame, textvariable=state["history_text"], bg=BLACK, fg=GRAY, font=("Arial", 17), anchor="e").pack(fill="x")
    tk.Entry(frame, textvariable=state["expression"], font=("Arial", 44), justify="right", state="readonly", readonlybackground=BLACK, fg=WHITE, bd=0, highlightthickness=0).pack(fill="x", pady=(5, 0))
    state["angle_label"] = tk.Label(frame, text="DEG", bg=BLACK, fg=GRAY, font=("Arial", 10), anchor="e")
    state["angle_label"].pack(fill="x")


def create_device_frame(root):
    canvas = tk.Canvas(root, bg=BLACK, highlightthickness=0)
    canvas.place(x=8, y=8, width=414, height=834)
    draw_rounded_rectangle(canvas, 2, 2, 412, 832, 35, "#333333")
    draw_rounded_rectangle(canvas, 5, 5, 409, 829, 32, BLACK)
    draw_rounded_rectangle(canvas, -3, 145, 5, 190, 4, "#777777")
    draw_rounded_rectangle(canvas, -3, 210, 5, 265, 4, "#777777")
    draw_rounded_rectangle(canvas, -3, 280, 5, 335, 4, "#777777")
    draw_rounded_rectangle(canvas, 415, 205, 423, 290, 4, "#777777")
    root.tk.call("lower", canvas._w)


def run():
    root = tk.Tk()
    root.title("iPhone Calculator")
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    root.resizable(False, False)
    root.configure(bg=BLACK)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    history_file = os.path.join(project_root, "calculator_history.json")
    state = {
        "expression": tk.StringVar(), "history_text": tk.StringVar(),
        "history_records": load_history(history_file), "history_file": history_file,
        "scientific_mode": False, "degrees": True, "inverse_mode": False,
        "memory": 0.0, "history_visible": False,
    }
    create_device_frame(root)
    top = tk.Frame(root, bg=BLACK)
    top.pack(fill="x", padx=25, pady=(25, 10))
    history_button = tk.Label(top, text="▦", bg="#222222", fg=WHITE, font=("Arial", 19), width=2, cursor="hand2")
    history_button.pack(side="right")
    history_button.bind("<Button-1>", lambda event: toggle_history(state))
    scientific_button = tk.Label(top, text="ƒx", bg="#222222", fg=WHITE, font=("Arial", 19), width=2, cursor="hand2")
    scientific_button.pack(side="left")
    scientific_button.bind("<Button-1>", lambda event: switch_mode(state))
    create_display(state, root)
    create_history_panel(state, root)
    state["button_frame"] = tk.Frame(root, bg=BLACK)
    state["button_frame"].pack(fill="both", expand=True, padx=35, pady=(5, 30))
    build_buttons(state)
    refresh_history(state)
    root.bind_all("<Key>", lambda event: keyboard_input(event, state))
    root.mainloop()
