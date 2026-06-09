# 2D Graphics Editor in C

A menu-driven, console-based 2D Graphics Editor written in standard C. This editor uses a 2D character array of size 20 (height) × 60 (width) as a canvas. The canvas is initialized with `_` (underscores) and shapes are drawn on it using `*` (asterisks).

The editor supports a vector-like structure under the hood: it maintains an active list of shapes in memory, allowing them to be dynamically added, deleted, or modified without damaging overlapping figures.

## Features
- **Drawing Canvas**: A $20 \times 60$ character grid with row and column indicators for easy coordinate alignment.
- **Drawings**:
  - **Line**: Drawn using Bresenham's Line Algorithm.
  - **Rectangle**: Outlined border drawing.
  - **Circle**: Drawn using the Midpoint Circle Algorithm.
  - **Triangle**: Drawn by linking three coordinate points.
- **Interactive Operations**:
  - **Add Shape**: Add lines, rectangles, circles, or triangles.
  - **Delete Shape**: Choose a shape by its unique ID and remove it.
  - **Modify Shape**: Choose a shape by its unique ID and edit its coordinate parameters.
  - **Clear Canvas**: Reset the canvas, removing all shapes.
  - **Input Validation**: Robust user-input reading that prevents infinite loops when invalid types (e.g. text characters) are entered.

## How to Compile and Run

### Requirements
- A C compiler (e.g., GCC, Clang, or MSVC) installed and available in the system PATH.

### Compile
Open your terminal (PowerShell, Command Prompt, or Bash) and run:
```bash
gcc -o editor editor.c
```

### Run
To start the program, run:
```bash
./editor
```

---

## Coordinate System
- Coordinate axes:
  - `x`: Horizontal axis ranging from `0` to `59`.
  - `y`: Vertical axis ranging from `0` to `19`.
- The origin `(0, 0)` is located at the **top-left** corner of the canvas.
