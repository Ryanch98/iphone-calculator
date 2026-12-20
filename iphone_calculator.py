import tkinter as tk
import math
import ast
import operator
import random
import json
import os


def load_history():
    global history_records

    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                history_records = json.load(file)
    except Exception:
        history_records = []


def save_history():
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history_records, file, ensure_ascii=False, indent=4)


def add_to_history(expr, result):
    history_records.append({"expression": expr, "result": str(result)})

    save_history()
    refresh_history()


def refresh_history():
    if history_listbox is None:
        return

    history_listbox.delete(0, tk.END)

    for item in reversed(history_records):
        history_listbox.insert(tk.END, f'{item["expression"]} = {item["result"]}')


def select_history(event):
    selection = history_listbox.curselection()

    if selection:
        index = len(history_records) - 1 - selection[0]
        expression.set(history_records[index]["result"])


def clear_history():
    global history_records

    history_records.clear()
    save_history()
    refresh_history()
    history.set("")


load_history()


def toggle_history(event=None):
    global history_visible

    history_visible = not history_visible

    if history_visible:
        history_frame.pack(before=button_frame, fill="x", padx=15, pady=5)
        refresh_history()
    else:
        history_frame.pack_forget()


def sin_func(x):
    return math.sin(math.radians(x))


def cos_func(x):
    return math.cos(math.radians(x))


def tan_func(x):
    return math.tan(math.radians(x))


def sqrt_func(x):
    return math.sqrt(x)


def cbrt_func(x):
    return math.cbrt(x)


def log_func(x):
    return math.log10(x)


def ln_func(x):
    return math.log(x)


def factorial_func(x):

    if x < 0 or not float(x).is_integer():
        raise ValueError("Invalid factorial")

    return math.factorial(int(x))


def safe_eval(node):

    if isinstance(node, ast.Constant):

        if type(node.value) in (int, float):
            return node.value

        raise ValueError("Invalid number")

    elif isinstance(node, ast.Name):

        constants = {"pi": math.pi, "e": math.e}

        if node.id in constants:
            return constants[node.id]

        raise ValueError("Invalid constant")

    elif isinstance(node, ast.BinOp):

        op_type = type(node.op)

        if op_type not in operators:
            raise ValueError("Invalid operator")

        left = safe_eval(node.left)
        right = safe_eval(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent too large")

        result = operators[op_type](left, right)

        if isinstance(result, complex):
            raise ValueError("Invalid result")

        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError("Invalid result")

        return result

    elif isinstance(node, ast.UnaryOp):

        op_type = type(node.op)

        if op_type not in operators:
            raise ValueError("Invalid operator")

        return operators[op_type](safe_eval(node.operand))

    elif isinstance(node, ast.Call):

        if not isinstance(node.func, ast.Name):
            raise ValueError("Invalid function")

        functions = {
            "sin": sin_func,
            "cos": cos_func,
            "tan": tan_func,
            "sqrt": sqrt_func,
            "cbrt": cbrt_func,
            "log": log_func,
            "ln": ln_func,
            "factorial": factorial_func,
            "exp": math.exp,
            "tenpow": lambda x: 10**x,
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
        }

        name = node.func.id

        if name not in functions or len(node.args) != 1:
            raise ValueError("Invalid function")

        return functions[name](safe_eval(node.args[0]))

    else:

        raise ValueError("Invalid expression")


def calculate():

    try:

        original = expression.get()

        expr = original

        expr = expr.replace("×", "*")
        expr = expr.replace("÷", "/")
        expr = expr.replace("^", "**")
        expr = expr.replace("π", "pi")

        tree = ast.parse(expr, mode="eval")

        result = safe_eval(tree.body)

        history.set(original + " =")

        if isinstance(result, float):
            final_result = str(round(result, 10))
        else:
            final_result = str(result)

        expression.set(final_result)

        add_to_history(original, final_result)

    except ZeroDivisionError:

        expression.set("Cannot divide by zero")

    except Exception:

        expression.set("Math Error")


def button_click(value):

    global memory

    current = expression.get()

    if value == "AC":

        expression.set("")
        history.set("")

    elif value == "⌫":

        expression.set(current[:-1])

    elif value == "=":

        calculate()

    elif value == "%":

        expression.set(current + "/100")

    elif value == "+/-":

        if current:

            if current.startswith("-"):
                expression.set(current[1:])
            else:
                expression.set("-" + current)

    elif value in [
        "sin",
        "cos",
        "tan",
        "log",
        "ln",
        "√",
        "²√x",
        "³√x",
        "x²",
        "x³",
        "xʸ",
        "eˣ",
        "10ˣ",
        "sinh",
        "cosh",
        "tanh",
    ]:

        functions = {
            "sin": "sin(",
            "cos": "cos(",
            "tan": "tan(",
            "log": "log(",
            "ln": "ln(",
            "√": "sqrt(",
            "²√x": "sqrt(",
            "³√x": "cbrt(",
            "x²": "**2",
            "x³": "**3",
            "xʸ": "**",
            "eˣ": "exp(",
            "10ˣ": "tenpow(",
            "sinh": "sinh(",
            "cosh": "cosh(",
            "tanh": "tanh(",
        }

        expression.set(current + functions[value])

    elif value == "1/x":

        expression.set("1/(" + current + ")")

    elif value == "n!":

        expression.set("factorial(" + current + ")")

    elif value == "π":

        expression.set(current + "π")

    elif value == "e":

        expression.set(current + "e")

    elif value == "Rand":

        expression.set(current + str(random.random()))

    elif value == "mc":

        memory = 0

    elif value == "m+":

        try:
            memory += float(current)
        except Exception:
            pass

    elif value == "m-":

        try:
            memory -= float(current)
        except Exception:
            pass

    elif value == "mr":

        expression.set(current + str(memory))

    elif value == "C":

        expression.set("")

    elif value == "EE":

        expression.set(current + "e")

    else:

        expression.set(current + value)


def create_button(parent, value, bg_color, fg_color, shape="normal", font_size=29):

    canvas = tk.Canvas(
        parent, width=80, height=80, bg=BLACK, highlightthickness=0, cursor="hand2"
    )

    def draw_button(event):

        canvas.delete("all")

        w = event.width
        h = event.height

        pad = 3

        if shape == "circle":

            diameter = min(w, h) - 6

            x = (w - diameter) / 2
            y = (h - diameter) / 2

            canvas.create_oval(
                x, y, x + diameter, y + diameter, fill=bg_color, outline=""
            )

        elif shape == "pill":

            canvas.create_oval(pad, pad, w - pad, h - pad, fill=bg_color, outline="")

        else:

            canvas.create_oval(pad, pad, w - pad, h - pad, fill=bg_color, outline="")

        if shape == "circle":

            font = max(9, min(font_size, int(h * 0.32), int(w * 0.32)))

        elif shape == "pill":

            font = max(11, min(font_size, int(h * 0.42)))

        else:

            font = font_size

        if shape == "normal":

            text_x = w / 2
            text_y = h / 2

        else:

            text_x = w / 2
            text_y = h / 2

        canvas.create_text(
            text_x, text_y, text=value, fill=fg_color, font=("Arial", font)
        )

    canvas.bind("<Configure>", draw_button)

    canvas.bind("<Button-1>", lambda event, v=value: button_click(v))

    return canvas


def build_buttons():

    for widget in button_frame.winfo_children():
        widget.destroy()

    for i in range(12):

        button_frame.columnconfigure(i, weight=0, uniform="")

        button_frame.rowconfigure(i, weight=0, uniform="")

    if scientific_mode:

        for i in range(12):

            button_frame.columnconfigure(i, weight=1, uniform="columns")

        for row_index, row in enumerate(scientific_buttons):

            button_frame.rowconfigure(row_index, weight=1, uniform="rows")

            for col_index, value in enumerate(row):

                btn = create_button(
                    button_frame, value, DARK, WHITE, shape="circle", font_size=14
                )

                btn.grid(
                    row=row_index,
                    column=col_index * 2,
                    columnspan=2,
                    sticky="nsew",
                    padx=1,
                    pady=2,
                )

        start_row = len(scientific_buttons)

        for row_index, row in enumerate(standard_buttons):

            real_row = start_row + row_index

            button_frame.rowconfigure(real_row, weight=1, uniform="rows")

            for col_index, value in enumerate(row):

                if row_index == 0 and col_index < 3:

                    bg = LIGHT
                    fg = BLACK

                elif col_index == 3:

                    bg = ORANGE
                    fg = WHITE

                else:

                    bg = DARK
                    fg = WHITE

                btn = create_button(
                    button_frame, value, bg, fg, shape="pill", font_size=30
                )

                btn.grid(
                    row=real_row,
                    column=col_index * 3,
                    columnspan=3,
                    sticky="nsew",
                    padx=3,
                    pady=3,
                )

    else:

        for i in range(4):

            button_frame.columnconfigure(i, weight=1, uniform="columns")

        for row_index, row in enumerate(standard_buttons):

            button_frame.rowconfigure(row_index, weight=1, uniform="rows")

            for col_index, value in enumerate(row):

                if row_index == 0 and col_index < 3:

                    bg = LIGHT
                    fg = BLACK

                elif col_index == 3:

                    bg = ORANGE
                    fg = WHITE

                else:

                    bg = DARK
                    fg = WHITE

                btn = create_button(
                    button_frame, value, bg, fg, shape="normal", font_size=36
                )

                btn.grid(row=row_index, column=col_index, sticky="nsew", padx=2, pady=2)


def switch_mode(event=None):

    global scientific_mode

    scientific_mode = not scientific_mode

    display_frame.pack_configure(fill="x", padx=30, pady=(100, 15))

    button_frame.pack_configure(fill="both", expand=True, padx=25, pady=(5, 25))

    build_buttons()

    window.update_idletasks()


def rounded_rectangle(canvas, x1, y1, x2, y2, radius, color):

    canvas.create_arc(
        x1,
        y1,
        x1 + radius * 2,
        y1 + radius * 2,
        start=90,
        extent=90,
        fill=color,
        outline=color,
    )

    canvas.create_arc(
        x2 - radius * 2,
        y1,
        x2,
        y1 + radius * 2,
        start=0,
        extent=90,
        fill=color,
        outline=color,
    )

    canvas.create_arc(
        x2 - radius * 2,
        y2 - radius * 2,
        x2,
        y2,
        start=270,
        extent=90,
        fill=color,
        outline=color,
    )

    canvas.create_arc(
        x1,
        y2 - radius * 2,
        x1 + radius * 2,
        y2,
        start=180,
        extent=90,
        fill=color,
        outline=color,
    )

    canvas.create_rectangle(x1 + radius, y1, x2 - radius, y2, fill=color, outline=color)

    canvas.create_rectangle(x1, y1 + radius, x2, y2 - radius, fill=color, outline=color)


def keyboard_input(event):

    key = event.keysym
    char = event.char

    if key in ("Return", "KP_Enter"):
        calculate()
        return "break"

    elif key == "BackSpace":
        current = expression.get()
        expression.set(current[:-1])
        return "break"

    elif key in ("Escape", "Delete"):
        expression.set("")
        history.set("")
        return "break"

    elif key in ("asterisk",):
        expression.set(expression.get() + "×")
        return "break"

    elif key == "slash":
        expression.set(expression.get() + "÷")
        return "break"

    elif char in "0123456789.+-()%":

        expression.set(expression.get() + char)
        return "break"

    return "break"


window = tk.Tk()
window.title("iPhone Calculator")
window.geometry("430x850")
window.resizable(False, False)
window.configure(bg="black")

expression = tk.StringVar()
history = tk.StringVar()

scientific_mode = False
memory = 0


history_records = []
HISTORY_FILE = "calculator_history.json"

BLACK = "#000000"
DARK = "#333333"
LIGHT = "#A5A5A5"
ORANGE = "#FF9500"
WHITE = "#FFFFFF"
GRAY = "#888888"


top_frame = tk.Frame(window, bg=BLACK)
top_frame.pack(fill="x", padx=25, pady=(25, 10))

frame_canvas = tk.Canvas(window, bg=BLACK, highlightthickness=0)

frame_canvas.place(x=8, y=8, width=414, height=834)

rounded_rectangle(frame_canvas, 2, 2, 412, 832, 35, "#333333")

rounded_rectangle(frame_canvas, 5, 5, 409, 829, 32, BLACK)

# IPHONE SIDE BUTTONS

# LEFT SIDE - SILENT BUTTON
rounded_rectangle(frame_canvas, -3, 145, 5, 190, 4, "#777777")

# LEFT SIDE - VOLUME UP
rounded_rectangle(frame_canvas, -3, 210, 5, 265, 4, "#777777")

# LEFT SIDE - VOLUME DOWN
rounded_rectangle(frame_canvas, -3, 280, 5, 335, 4, "#777777")

# RIGHT SIDE - POWER BUTTON
rounded_rectangle(frame_canvas, 415, 205, 423, 290, 4, "#777777")

window.tk.call("lower", frame_canvas._w)
mode_button = tk.Label(
    top_frame,
    text="▦",
    bg="#222222",
    fg=WHITE,
    font=("Arial", 19),
    width=2,
    height=1,
    cursor="hand2",
)

mode_button.pack(side="right")


display_frame = tk.Frame(window, bg=BLACK)
display_frame.pack(fill="x", padx=30, pady=(100, 15))


history_label = tk.Label(
    display_frame,
    textvariable=history,
    bg=BLACK,
    fg=GRAY,
    font=("Arial", 17),
    anchor="e",
)

history_label.pack(fill="x")


display = tk.Entry(
    display_frame,
    textvariable=expression,
    font=("Arial", 48),
    justify="right",
    state="readonly",
    readonlybackground=BLACK,
    fg=WHITE,
    bd=0,
    highlightthickness=0,
)

display.pack(fill="x", pady=(5, 0))


history_frame = tk.Frame(window, bg="#1C1C1E")

history_title = tk.Label(
    history_frame,
    text="Calculation History",
    bg="#1C1C1E",
    fg=WHITE,
    font=("Arial", 18, "bold"),
)
history_title.pack(anchor="w", padx=15, pady=10)

history_listbox = tk.Listbox(
    history_frame,
    bg="#1C1C1E",
    fg=WHITE,
    font=("Arial", 15),
    selectbackground=ORANGE,
    selectforeground=WHITE,
    bd=0,
    highlightthickness=0,
    height=5,
)

history_listbox.pack(fill="both", expand=True, padx=10)

history_listbox.bind("<<ListboxSelect>>", select_history)

clear_history_button = tk.Button(
    history_frame,
    text="Clear History",
    bg=ORANGE,
    fg=WHITE,
    font=("Arial", 12, "bold"),
    bd=0,
    command=clear_history,
)

clear_history_button.pack(anchor="e", padx=12, pady=10)

history_listbox = history_listbox
refresh_history()

history_visible = False


operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


standard_buttons = [
    ["⌫", "AC", "%", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["+/-", "0", ".", "="],
]


scientific_buttons = [
    ["(", ")", "mc", "m+", "m-", "mr"],
    ["2nd", "x²", "x³", "xʸ", "eˣ", "10ˣ"],
    ["1/x", "²√x", "³√x", "ʸ√x", "ln", "log"],
    ["n!", "sin", "cos", "tan", "e", "EE"],
    ["Rand", "sinh", "cosh", "tanh", "π", "Rad"],
]


button_frame = tk.Frame(window, bg=BLACK)

button_frame.pack(fill="both", expand=True, padx=35, pady=(5, 30))


mode_button.bind("<Button-1>", toggle_history)

scientific_button = tk.Label(
    top_frame,
    text="ƒx",
    bg="#222222",
    fg=WHITE,
    font=("Arial", 19),
    width=2,
    cursor="hand2",
)

scientific_button.pack(side="left")
scientific_button.bind("<Button-1>", switch_mode)


build_buttons()

window.bind_all("<Key>", keyboard_input)
window.mainloop()
