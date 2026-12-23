# iPhone Style Calculator 🧮

A desktop calculator inspired by the iPhone calculator, built with Python and Tkinter. The project is organized into a calculation layer, a persistence layer, and a Tkinter presentation layer.

## Features

- Standard arithmetic and keyboard input
- Scientific mode with trigonometric, logarithmic, exponential, root, and factorial functions
- Degree/radian angle mode
- Memory keys (MC, M+, M-, MR)
- Persistent calculation history stored as JSON
- Restricted AST-based expression evaluator (no `eval` or arbitrary Python execution)
- Unit tests for calculation and history behavior

## Requirements

- Python 3.11+
- Tkinter (usually included with the official Python installer)
- No third-party dependencies

## Run

From the repository root:

```bash
python main.py
```

The previous entry point is retained for compatibility:

```bash
python iphone_calculator.py
```

## Test

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
iphone-calculator/
├── calculator/
│   ├── __init__.py
│   ├── engine.py       # Safe mathematical expression evaluation
│   └── history.py      # JSON history persistence
├── ui/
│   ├── __init__.py
│   ├── app.py          # Tkinter application and interaction controller
│   ├── theme.py        # Colors and window dimensions
│   └── widgets.py      # Reusable round canvas button
├── tests/
│   ├── test_engine.py
│   └── test_history.py
├── main.py
├── iphone_calculator.py
├── calculator_history.json
├── requirements.txt
└── readme.md
```

## Architecture

- `calculator.engine` contains the calculation rules and does not depend on Tkinter.
- `calculator.history` owns JSON loading, validation, and atomic saving.
- `ui.app` coordinates user interaction and renders the application.
- `ui.widgets` and `ui.theme` keep reusable presentation details out of the controller.

## Notes

The existing `calculator_history.json` file is kept in the repository root and remains the application's history store. The legacy `iphone_calculator.py` launcher remains available.
