# iPhone Style Calculator 🧮

A function-based calculator application built with Python and Tkinter, inspired by the iPhone calculator.

## Features

- Standard and scientific calculator modes
- Arithmetic, trigonometric, logarithmic, root, power, factorial and hyperbolic operations
- DEG/RAD switching and inverse trigonometric functions
- Memory controls, random number generation and calculation history
- Keyboard input and JSON history persistence
- Safe expression evaluation using Python AST
- No third-party dependencies and no custom classes

## Requirements

- Python 3.11+
- Tkinter

## Run

Run `python main.py` from the project directory. The legacy entry point `python iphone_calculator.py` is also supported.

## Project structure

    iphone-calculator/
    ├── calculator/
    │   ├── __init__.py
    │   ├── engine.py       # Safe mathematical evaluation
    │   └── history.py      # JSON history persistence
    ├── ui/
    │   ├── __init__.py
    │   ├── app.py          # Tkinter application and callbacks
    │   ├── theme.py        # Colors and dimensions
    │   └── widgets.py      # Reusable widget factory functions
    ├── calculator_history.json
    ├── main.py
    └── requirements.txt

## Design

The project uses functions and modules only. Calculation logic, history persistence, reusable Tkinter widgets, and application wiring are separated to keep the code easier to understand and maintain.

## Python concepts

Functions, modules, imports, dictionaries, lists, loops, conditionals, exception handling, file handling, JSON, AST parsing and Tkinter event handling.
