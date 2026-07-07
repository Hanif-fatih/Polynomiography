# Polynomiography – Fixed-Point Iteration Analyser

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-GUI-green.svg)
![NumPy](https://img.shields.io/badge/NumPy-Scientific-orange.svg)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

A desktop application for generating high-quality Polynomiographs using multiple fixed-point iteration schemes.

This software provides an interactive graphical interface for analysing the convergence behaviour of iterative numerical methods and visualising their basins of attraction.

---

## Features

- Modern dark-themed PySide6 interface
- Generate high-resolution Polynomiographs
- 18 advanced fixed-point iteration methods
- Adjustable iteration parameters (ρ, ψ, η)
- Randomized or fixed basin colouring
- Speed-based convergence visualization
- Background colour customization
- Performance comparison between all iteration schemes
- Convergence statistics
- Multi-threaded image generation
- Progress tracking
- Responsive GUI

---

## Implemented Iteration Methods

- Picard
- Mann
- Ishikawa
- Noor
- Agarwal
- Abbas–Nazir
- Thakur
- S-Iteration
- Picard–Mann
- Picard–Noor
- Picard–Ishikawa
- Picard–S
- M-Iteration
- Picard–Abbas
- CR Iteration
- General Hybrid
- Viscosity
- HK Method

---

## Mathematical Model

The application currently visualizes

\[
W(z)=z^6-1
\]

whose six roots are

\[
e^{2\pi i k/6}, \qquad k=0,\dots,5
\]

Each pixel in the complex plane is treated as an initial approximation.

The selected iterative scheme is repeatedly applied until convergence.

Pixels are coloured according to

- converged root
- convergence speed

forming the well-known **basins of attraction**.

---

## Technologies

- Python
- PySide6
- NumPy
- Matplotlib

---

## Installation

Clone the repository

```bash
git clone https://github.com/USERNAME/Polynomiography.git
```

Go into the project

```bash
cd Polynomiography
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run

```bash
python Polynomiograph_Gui.py
```

---

## Screenshots

Add screenshots inside

```
screenshots/
```

Example:

- Main Window
- Generated Polynomiograph
- Performance Comparison

---

## Future Improvements

- Support arbitrary polynomials
- GPU acceleration
- Export images in SVG/PDF
- Animation of parameter changes
- Julia and Mandelbrot style comparisons
- User-defined iteration methods
- Parallel computation

---

## License

Released under the MIT License.

---

## Author

Hanif Ullah

BS Botany (2026)

Interested in Scientific Computing, Artificial Intelligence, Numerical Analysis and Computational Mathematics.
