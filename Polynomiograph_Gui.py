import sys
import numpy as np

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QSlider, QCheckBox,
    QTabWidget, QSplitter, QScrollArea, QFrame, QProgressBar,
    QDoubleSpinBox, QColorDialog, QGroupBox, QStatusBar, QMessageBox,
)

import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

import polynomiograph_logic as logic


PALETTE = {
    "bg_base":      "#0D1117",
    "bg_elevated":  "#161B22",
    "bg_input":     "#21262D",
    "bg_hover":     "#30363D",
    "text_primary": "#E6EDF3",
    "text_muted":   "#8B949E",
    "text_link":    "#58A6FF",
    "accent":       "#388BFD",
    "accent2":      "#56D364",
    "accent3":      "#F78166",
    "border":       "#30363D",
    "plot_bg":      "#0D1117",
}

QSS = """
QMainWindow, QWidget#root {
    background: #0D1117;
}
QWidget#sidebar {
    background: #161B22;
    border-right: 1px solid #30363D;
}
QLabel {
    color: #E6EDF3;
    background: transparent;
}
QLabel#section_title {
    color: #8B949E;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
}
QLabel#brand_title {
    color: #58A6FF;
    font-size: 20px;
    font-weight: 800;
}
QLabel#brand_sub {
    color: #8B949E;
    font-size: 11px;
}
QGroupBox {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 8px;
    margin-top: 12px;
    padding: 8px;
    color: #8B949E;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 8px;
    color: #8B949E;
    letter-spacing: 1.5px;
}
QComboBox {
    background: #21262D;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    min-height: 32px;
}
QComboBox:hover { border-color: #388BFD; }
QComboBox:focus { border-color: #388BFD; outline: none; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #8B949E;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background: #21262D;
    border: 1px solid #30363D;
    color: #E6EDF3;
    selection-background-color: #388BFD;
    border-radius: 6px;
    padding: 4px;
}
QSlider::groove:horizontal {
    background: #30363D;
    height: 4px;
    border-radius: 2px;
}
QSlider::handle:horizontal {
    background: #388BFD;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
    border: 2px solid #0D1117;
}
QSlider::handle:horizontal:hover { background: #58A6FF; }
QSlider::sub-page:horizontal { background: #388BFD; border-radius: 2px; }
QDoubleSpinBox, QSpinBox {
    background: #21262D;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 6px;
    padding: 4px 6px;
    font-size: 12px;
    min-height: 28px;
}
QDoubleSpinBox:focus, QSpinBox:focus { border-color: #388BFD; }
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button,
QSpinBox::up-button, QSpinBox::down-button {
    background: #30363D;
    border: none;
    border-radius: 3px;
    width: 16px;
}
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover,
QSpinBox::up-button:hover, QSpinBox::down-button:hover { background: #388BFD; }
QCheckBox {
    color: #E6EDF3;
    spacing: 8px;
    font-size: 13px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #30363D;
    border-radius: 4px;
    background: #21262D;
}
QCheckBox::indicator:checked {
    background: #388BFD;
    border-color: #388BFD;
    image: none;
}
QCheckBox::indicator:hover { border-color: #58A6FF; }
QPushButton {
    background: #21262D;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
    min-height: 36px;
}
QPushButton:hover { background: #30363D; border-color: #58A6FF; }
QPushButton:pressed { background: #1C2128; }
QPushButton#btn_primary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4493F8, stop:1 #2A7FEC);
    color: white;
    border: none;
    font-size: 14px;
    font-weight: 700;
    min-height: 42px;
}
QPushButton#btn_primary:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #58A6FF, stop:1 #388BFD);
}
QPushButton#btn_primary:pressed { background: #2A7FEC; }
QPushButton#btn_primary:disabled { background: #21262D; color: #8B949E; }
QPushButton#btn_secondary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2EA043, stop:1 #238636);
    color: white;
    border: none;
    font-size: 13px;
    font-weight: 700;
    min-height: 38px;
}
QPushButton#btn_secondary:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3FB950, stop:1 #2EA043);
}
QPushButton#btn_secondary:pressed { background: #238636; }
QPushButton#btn_secondary:disabled { background: #21262D; color: #8B949E; }
QPushButton#btn_color {
    background: #21262D;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 8px;
    min-height: 34px;
    text-align: left;
    padding-left: 12px;
}
QPushButton#btn_color:hover { border-color: #388BFD; }
QProgressBar {
    background: #21262D;
    border: none;
    border-radius: 6px;
    height: 8px;
    text-align: center;
    color: transparent;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #388BFD, stop:1 #56D364);
    border-radius: 6px;
}
QTabWidget::pane {
    border: 1px solid #30363D;
    border-radius: 8px;
    background: #0D1117;
}
QTabBar::tab {
    background: transparent;
    color: #8B949E;
    padding: 10px 24px;
    border-bottom: 2px solid transparent;
    font-size: 13px;
    font-weight: 600;
}
QTabBar::tab:selected { color: #388BFD; border-bottom: 2px solid #388BFD; background: transparent; }
QTabBar::tab:hover:!selected { color: #E6EDF3; background: #161B22; }
QScrollBar:vertical { background: #0D1117; width: 8px; border-radius: 4px; }
QScrollBar::handle:vertical { background: #30363D; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #388BFD; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
QStatusBar {
    background: #161B22;
    color: #8B949E;
    font-size: 11px;
    border-top: 1px solid #30363D;
}
QFrame[frameShape="4"], QFrame[frameShape="5"] {
    color: #30363D;
    background: #30363D;
    border: none;
    max-height: 1px;
}
"""

TOOLBAR_STYLE = (
    "QToolBar { background:#161B22; border:none; }"
    "QToolButton { background:#21262D; color:#E6EDF3; border-radius:4px; padding:4px; margin:2px; }"
    "QToolButton:hover { background:#388BFD; }"
)


class GenerateWorker(QThread):
    progress = Signal(int)
    finished = Signal(np.ndarray, np.ndarray, np.ndarray)
    error = Signal(str)

    def __init__(self, iter_func, params, size, randomize, speed_variation, bg_rgb):
        super().__init__()
        self._iter_func = iter_func
        self._params = params
        self._size = size
        self._randomize = randomize
        self._speed_variation = speed_variation
        self._bg_rgb = bg_rgb
        # list so the inner loop in logic.generate_image can observe cancellation
        self._cancel_flag = [False]

    def cancel(self):
        self._cancel_flag[0] = True

    def run(self):
        try:
            image, root_map, iter_map = logic.generate_image(
                iter_func=self._iter_func,
                params=self._params,
                size=self._size,
                randomize_colors=self._randomize,
                apply_speed_variation=self._speed_variation,
                background_rgb=self._bg_rgb,
                progress_callback=lambda p: self.progress.emit(p) if not self._cancel_flag[0] else None,
                cancel_flag=self._cancel_flag,
            )
            if not self._cancel_flag[0]:
                self.finished.emit(image, root_map, iter_map)
        except Exception as exc:
            if not self._cancel_flag[0]:
                self.error.emit(str(exc))


class CompareWorker(QThread):
    progress = Signal(str, int)
    finished = Signal(list, list, list)
    error = Signal(str)

    def __init__(self, params, n_samples):
        super().__init__()
        self._params = params
        self._n = n_samples
        self._cancel_flag = [False]

    def cancel(self):
        self._cancel_flag[0] = True

    def run(self):
        try:
            K = 45
            u0_samples = (
                np.random.uniform(-2, 2, self._n) + 1j * np.random.uniform(-2, 2, self._n)
            )
            names, avgs, rates = [], [], []
            total = len(logic.METHODS)

            for idx, (name, func) in enumerate(logic.METHODS.items()):
                if self._cancel_flag[0]:
                    return
                self.progress.emit(f"Analysing {name}  ({idx+1}/{total})", int(idx / total * 100))

                total_iters, converged = 0, 0
                for u0 in u0_samples:
                    if self._cancel_flag[0]:
                        return
                    ri, iters = logic.solve_for_root(u0, logic.ROOTS, func, self._params, K, 0.001)
                    if ri >= 0:
                        total_iters += iters
                        converged += 1

                names.append(name)
                avgs.append(total_iters / converged if converged > 0 else K)
                rates.append(converged / self._n * 100)

            if not self._cancel_flag[0]:
                self.finished.emit(names, avgs, rates)
        except Exception as exc:
            if not self._cancel_flag[0]:
                self.error.emit(str(exc))


class HLine(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setFixedHeight(1)


class ParameterSlider(QWidget):
    valueChanged = Signal(float)

    def __init__(self, label: str, lo: float, hi: float, val: float):
        super().__init__()
        self._lo, self._hi, self._steps = lo, hi, 1000

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(8)

        lbl = QLabel(label)
        lbl.setFixedWidth(56)
        lbl.setStyleSheet("color:#8B949E; font-size:12px; font-weight:600;")
        layout.addWidget(lbl)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(0, self._steps)
        self._slider.setValue(self._to_tick(val))
        layout.addWidget(self._slider, stretch=1)

        self._spin = QDoubleSpinBox()
        self._spin.setRange(lo, hi)
        self._spin.setDecimals(3)
        self._spin.setSingleStep(0.01)
        self._spin.setValue(val)
        self._spin.setFixedWidth(72)
        layout.addWidget(self._spin)

        self._slider.valueChanged.connect(self._from_slider)
        self._spin.valueChanged.connect(self._from_spin)

    def _to_tick(self, v):
        return int((v - self._lo) / (self._hi - self._lo) * self._steps)

    def _to_val(self, t):
        return self._lo + t / self._steps * (self._hi - self._lo)

    def _from_slider(self, tick):
        v = self._to_val(tick)
        self._spin.blockSignals(True)
        self._spin.setValue(v)
        self._spin.blockSignals(False)
        self.valueChanged.emit(v)

    def _from_spin(self, v):
        self._slider.blockSignals(True)
        self._slider.setValue(self._to_tick(v))
        self._slider.blockSignals(False)
        self.valueChanged.emit(v)

    def value(self):
        return self._spin.value()

    def setValue(self, v):
        self._spin.setValue(v)


class ColorSwatch(QPushButton):
    colorChanged = Signal(tuple)

    def __init__(self, initial_hex="#141428", parent=None):
        super().__init__(parent)
        self.setObjectName("btn_color")
        self._hex = initial_hex
        self._refresh()
        self.clicked.connect(self._pick)

    def _refresh(self):
        r, g, b = self._to_float(self._hex)
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        fg = "#E6EDF3" if luma < 0.5 else "#0D1117"
        self.setStyleSheet(
            f"background:{self._hex}; color:{fg}; border:1px solid #30363D;"
            f"border-radius:8px; padding:6px 12px; font-weight:600; text-align:left;"
        )
        self.setText(f"  Background:  {self._hex.upper()}")

    def _pick(self):
        col = QColorDialog.getColor(QColor(self._hex), self, "Choose Background Colour")
        if col.isValid():
            self._hex = col.name()
            self._refresh()
            self.colorChanged.emit(self._to_float(self._hex))

    @staticmethod
    def _to_float(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))

    def rgb_float(self):
        return self._to_float(self._hex)


class Sidebar(QScrollArea):
    generate_requested = Signal()
    compare_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        container.setObjectName("sidebar")
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(16, 20, 16, 20)
        self._layout.setSpacing(6)
        self.setWidget(container)
        self._build()

    def iter_func(self):
        return logic.METHODS[self._method_combo.currentText()]

    def method_name(self):
        return self._method_combo.currentText()

    def params(self):
        return {"rho": self._rho.value(), "psi": self._psi.value(), "eta": self._eta.value()}

    def resolution(self):
        return int(self._res_combo.currentText())

    def randomize_colors(self):
        return self._chk_random.isChecked()

    def speed_variation(self):
        return self._chk_speed.isChecked()

    def bg_rgb(self):
        return self._color_btn.rgb_float()

    def n_samples(self):
        return int(self._samples_combo.currentText())

    def set_busy(self, busy):
        self._btn_generate.setEnabled(not busy)
        self._btn_compare.setEnabled(not busy)

    def _build(self):
        L = self._layout

        header = QWidget()
        hl = QVBoxLayout(header)
        hl.setContentsMargins(0, 0, 0, 12)
        hl.setSpacing(2)
        t1 = QLabel("Polynomiography")
        t1.setObjectName("brand_title")
        t2 = QLabel("Fixed-Point Iteration Analyser")
        t2.setObjectName("brand_sub")
        t3 = QLabel("18 Advanced Iteration Schemes")
        t3.setStyleSheet("color:#56D364; font-size:10px; font-weight:700;")
        hl.addWidget(t1)
        hl.addWidget(t2)
        hl.addWidget(t3)
        L.addWidget(header)
        L.addWidget(HLine())

        method_lbl = QLabel("ITERATION METHOD")
        method_lbl.setObjectName("section_title")
        method_lbl.setContentsMargins(0, 8, 0, 4)
        L.addWidget(method_lbl)

        self._method_combo = QComboBox()
        self._method_combo.addItems(list(logic.METHODS.keys()))
        self._method_combo.setCurrentText("HK-Method")
        self._method_combo.currentTextChanged.connect(self._on_method_changed)
        L.addWidget(self._method_combo)

        self._scheme_label = QLabel()
        self._scheme_label.setStyleSheet("color:#56D364; font-size:11px; padding-left:4px;")
        self._on_method_changed("HK-Method")
        L.addWidget(self._scheme_label)
        L.addSpacing(8)

        param_grp = QGroupBox("PARAMETERS  (ρ, ψ, η)")
        param_inner = QVBoxLayout(param_grp)
        param_inner.setSpacing(4)

        preset_row = QHBoxLayout()
        preset_lbl = QLabel("Preset:")
        preset_lbl.setStyleSheet("color:#8B949E; font-size:12px;")
        preset_lbl.setFixedWidth(46)
        self._preset_combo = QComboBox()
        self._preset_combo.addItem("— choose preset —")
        self._preset_combo.addItems(list(logic.PARAM_SETS.keys()))
        self._preset_combo.currentIndexChanged.connect(self._on_preset)
        preset_row.addWidget(preset_lbl)
        preset_row.addWidget(self._preset_combo)
        param_inner.addLayout(preset_row)
        param_inner.addSpacing(6)

        self._rho = ParameterSlider("ρ  rho", 0.0, 1.0, 0.03)
        self._psi = ParameterSlider("ψ  psi", 0.0, 1.0, 0.06)
        self._eta = ParameterSlider("η  eta", 0.0, 1.0, 0.06)
        param_inner.addWidget(self._rho)
        param_inner.addWidget(self._psi)
        param_inner.addWidget(self._eta)
        L.addWidget(param_grp)
        L.addSpacing(4)

        vis_grp = QGroupBox("VISUALISATION")
        vis_inner = QVBoxLayout(vis_grp)
        vis_inner.setSpacing(8)

        self._chk_random = QCheckBox("Randomise basin colours")
        self._chk_speed = QCheckBox("Speed-based brightness")
        self._chk_speed.setChecked(True)
        vis_inner.addWidget(self._chk_random)
        vis_inner.addWidget(self._chk_speed)

        res_row = QHBoxLayout()
        res_lbl = QLabel("Resolution:")
        res_lbl.setStyleSheet("color:#8B949E; font-size:12px;")
        res_lbl.setFixedWidth(78)
        self._res_combo = QComboBox()
        self._res_combo.addItems(["300", "400", "500", "600", "800", "1000"])
        self._res_combo.setCurrentText("500")
        res_row.addWidget(res_lbl)
        res_row.addWidget(self._res_combo)
        vis_inner.addLayout(res_row)

        self._color_btn = ColorSwatch("#141428")
        vis_inner.addWidget(self._color_btn)
        L.addWidget(vis_grp)
        L.addSpacing(4)

        cmp_grp = QGroupBox("COMPARISON")
        cmp_inner = QVBoxLayout(cmp_grp)
        cmp_inner.setSpacing(8)
        samples_row = QHBoxLayout()
        samp_lbl = QLabel("Samples:")
        samp_lbl.setStyleSheet("color:#8B949E; font-size:12px;")
        samp_lbl.setFixedWidth(62)
        self._samples_combo = QComboBox()
        self._samples_combo.addItems(["500", "1000", "2000", "5000"])
        self._samples_combo.setCurrentText("2000")
        samples_row.addWidget(samp_lbl)
        samples_row.addWidget(self._samples_combo)
        cmp_inner.addLayout(samples_row)
        L.addWidget(cmp_grp)

        L.addStretch()
        L.addWidget(HLine())

        self._btn_generate = QPushButton("▶   GENERATE")
        self._btn_generate.setObjectName("btn_primary")
        self._btn_generate.clicked.connect(self.generate_requested)

        self._btn_compare = QPushButton("⚡   COMPARE ALL  (18 schemes)")
        self._btn_compare.setObjectName("btn_secondary")
        self._btn_compare.clicked.connect(self.compare_requested)

        L.addWidget(self._btn_generate)
        L.addSpacing(6)
        L.addWidget(self._btn_compare)

    def _on_method_changed(self, name):
        names = list(logic.METHODS.keys())
        idx = names.index(name) + 1 if name in names else "?"
        self._scheme_label.setText(f"Scheme {idx} of {len(names)}")

    def _on_preset(self, idx):
        if idx == 0:
            return
        p = logic.PARAM_SETS.get(self._preset_combo.currentText())
        if p:
            self._rho.setValue(p["rho"])
            self._psi.setValue(p["psi"])
            self._eta.setValue(p["eta"])


class MplCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.fig = Figure(facecolor=PALETTE["plot_bg"])
        self.ax = self.fig.add_subplot(111)
        self._style_ax(self.ax)

        self.canvas = FigureCanvas(self.fig)
        self.toolbar = NavigationToolbar(self.canvas, self)
        self.toolbar.setStyleSheet(TOOLBAR_STYLE)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.toolbar)
        lay.addWidget(self.canvas, stretch=1)

    def _style_ax(self, ax):
        ax.set_facecolor(PALETTE["plot_bg"])
        ax.tick_params(colors=PALETTE["text_muted"])
        for spine in ax.spines.values():
            spine.set_color(PALETTE["border"])
        ax.xaxis.label.set_color(PALETTE["text_muted"])
        ax.yaxis.label.set_color(PALETTE["text_muted"])
        ax.title.set_color(PALETTE["text_link"])
        ax.grid(True, color=PALETTE["border"], linestyle="--", linewidth=0.4, alpha=0.5)


class PolyPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setFixedHeight(8)
        self._status = QLabel("Ready — configure settings and click Generate")
        self._status.setStyleSheet("color:#8B949E; font-size:11px;")
        lay.addWidget(self._progress)
        lay.addWidget(self._status)

        self._canvas = MplCanvas()
        lay.addWidget(self._canvas, stretch=1)

        self._stats = QLabel("")
        self._stats.setStyleSheet(
            "color:#8B949E; font-size:11px; padding:4px 8px;"
            "background:#161B22; border-radius:4px;"
        )
        lay.addWidget(self._stats)

    def set_progress(self, pct):
        self._progress.setValue(pct)

    def set_status(self, text):
        self._status.setText(text)

    def render(self, image, root_map, iter_map, title, params):
        ax = self._canvas.ax
        ax.clear()
        self._canvas._style_ax(ax)

        ax.imshow(image, extent=(-2.0, 2.0, -2.0, 2.0), origin="lower", aspect="equal")
        ax.scatter(
            logic.ROOTS.real, logic.ROOTS.imag,
            marker="*", color="#FFD700", edgecolors="#0D1117",
            s=220, zorder=10, linewidth=1.2, label="6th roots of unity",
        )
        ax.set_xlabel("Re(u)", fontsize=10)
        ax.set_ylabel("Im(u)", fontsize=10)
        ax.set_title(
            f"{title}  ·  W(u) = u⁶ − 1\n"
            f"ρ = {params['rho']:.3f},  ψ = {params['psi']:.3f},  η = {params['eta']:.3f}",
            fontsize=11, fontweight="bold", pad=10,
        )
        ax.legend(loc="upper right", fontsize=9,
                  facecolor=PALETTE["bg_elevated"], edgecolor=PALETTE["border"],
                  labelcolor=PALETTE["text_primary"])

        self._canvas.canvas.draw()
        self._progress.setValue(100)

        K = 45
        converged = np.sum(root_map >= 0)
        conv_rate = 100 * converged / root_map.size
        avg_iters = np.mean(iter_map[root_map >= 0]) if converged > 0 else K
        self._stats.setText(
            f"Convergence rate: {conv_rate:.1f}%   |   "
            f"Avg iterations (converged): {avg_iters:.2f}   |   "
            f"Resolution: {root_map.shape[0]}×{root_map.shape[1]}"
        )


class ComparePanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setFixedHeight(8)
        self._status = QLabel("Click  ⚡ COMPARE ALL  to analyse all 18 schemes")
        self._status.setStyleSheet("color:#8B949E; font-size:11px;")
        lay.addWidget(self._progress)
        lay.addWidget(self._status)

        self._fig = Figure(facecolor=PALETTE["plot_bg"])
        self._canvas = FigureCanvas(self._fig)
        self._toolbar = NavigationToolbar(self._canvas, self)
        self._toolbar.setStyleSheet(TOOLBAR_STYLE)
        lay.addWidget(self._toolbar)
        lay.addWidget(self._canvas, stretch=1)

        self._placeholder = QLabel("No data yet")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet("color:#30363D; font-size:48px; font-weight:800;")
        lay.addWidget(self._placeholder)
        self._canvas.hide()
        self._toolbar.hide()

    def set_progress(self, text, pct):
        self._progress.setValue(pct)
        self._status.setText(text)

    def render(self, names, avgs, rates, params, n_samples):
        self._placeholder.hide()
        self._canvas.show()
        self._toolbar.show()

        self._fig.clear()
        ax1 = self._fig.add_subplot(111)
        ax1.set_facecolor(PALETTE["plot_bg"])
        for spine in ax1.spines.values():
            spine.set_color(PALETTE["border"])
        ax1.tick_params(colors=PALETTE["text_muted"])

        x = np.arange(len(names))
        import matplotlib.cm as cm
        bar_colors = [cm.get_cmap("cool")(r / 100.0) for r in rates]

        bars = ax1.bar(x, avgs, width=0.6, color=bar_colors, alpha=0.9, zorder=2, edgecolor="none")
        for bar, v in zip(bars, avgs):
            ax1.text(
                bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                f"{v:.1f}", ha="center", va="bottom", fontsize=7.5,
                fontweight="bold", color=PALETTE["text_primary"],
            )

        ax1.axhline(y=3.0, color="#56D364", linestyle=":", linewidth=1.5, alpha=0.7)
        ax1.set_ylabel("Average Iterations to Converge", color=PALETTE["text_muted"], fontsize=11, fontweight="bold")
        ax1.set_xlabel("Iteration Schemes", color=PALETTE["text_muted"], fontsize=11, fontweight="bold")
        ax1.set_ylim(bottom=0, top=max(avgs) * 1.2 if avgs else 50)
        ax1.set_xticks(x)
        ax1.set_xticklabels([str(i + 1) for i in range(len(names))], fontsize=9, color=PALETTE["text_muted"])
        ax1.grid(True, axis="y", color=PALETTE["border"], linestyle="--", linewidth=0.5, alpha=0.5)
        ax1.spines["top"].set_visible(False)

        ax2 = ax1.twinx()
        ax2.set_facecolor("none")
        ax2.plot(x, rates, color="#F78166", marker="o", linewidth=2, markersize=5,
                 markeredgecolor=PALETTE["bg_base"], markeredgewidth=1.5, zorder=3)
        for xi, r in zip(x, rates):
            ax2.text(xi, r + 2.5, f"{r:.0f}%", ha="center", va="bottom",
                     fontsize=7.5, color="#F78166", fontweight="bold")
        ax2.set_ylabel("Basin Attraction (%)", color="#F78166", fontsize=11,
                       fontweight="bold", rotation=270, labelpad=20)
        ax2.set_ylim(0, 112)
        ax2.tick_params(colors="#F78166")
        for spine in ax2.spines.values():
            spine.set_color(PALETTE["border"])
        ax2.spines["right"].set_color("#F78166")
        ax2.spines["top"].set_visible(False)

        ax1.set_title(
            f"Performance Comparison — 18 Iteration Schemes\n"
            f"ρ={params['rho']:.3f}  ψ={params['psi']:.3f}  η={params['eta']:.3f}"
            f"   |   {n_samples} random sample points",
            fontsize=12, fontweight="bold", pad=12, color=PALETTE["text_link"],
        )
        handles = [
            mpatches.Patch(facecolor="#388BFD", alpha=0.85, label="Avg Iterations (low = better)"),
            Line2D([0], [0], color="#F78166", linewidth=2, marker="o", label="Basin Attraction % (high = better)"),
            Line2D([0], [0], color="#56D364", linewidth=1.5, linestyle=":", label="Optimal reference (3 iters)"),
        ]
        ax1.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.08),
                   ncol=3, facecolor=PALETTE["bg_elevated"], edgecolor=PALETTE["border"],
                   labelcolor=PALETTE["text_primary"], fontsize=9)

        self._fig.tight_layout()
        self._fig.subplots_adjust(bottom=0.14)
        self._canvas.draw()
        self._progress.setValue(100)
        best = names[avgs.index(min(avgs))]
        self._status.setText(
            f"Comparison complete — {len(names)} schemes   |   Best avg iters: {min(avgs):.2f} ({best})"
        )


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Polynomiography — Fixed-Point Iteration Analyser")
        self.resize(1380, 860)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(QSS)
        self._gen_worker = None
        self._cmp_worker = None
        self._build_ui()
        self._set_status("Ready — select a method, adjust parameters, and click  ▶ GENERATE")

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)

        root_lay = QHBoxLayout(central)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        self._splitter.setHandleWidth(4)
        self._splitter.setStyleSheet(
            "QSplitter::handle { background: #30363D; }"
            "QSplitter::handle:hover { background: #388BFD; }"
        )

        self._sidebar = Sidebar()
        self._sidebar.generate_requested.connect(self._on_generate)
        self._sidebar.compare_requested.connect(self._on_compare)
        self._sidebar.setMinimumWidth(260)
        self._sidebar.setMaximumWidth(480)
        self._splitter.addWidget(self._sidebar)

        content = QWidget()
        content.setObjectName("root")
        content_lay = QVBoxLayout(content)
        content_lay.setContentsMargins(8, 8, 8, 0)
        content_lay.setSpacing(0)

        self._tabs = QTabWidget()
        self._poly_panel = PolyPanel()
        self._cmp_panel = ComparePanel()
        self._tabs.addTab(self._poly_panel, "  Polynomiograph  ")
        self._tabs.addTab(self._cmp_panel, "  Scheme Comparison  ")
        content_lay.addWidget(self._tabs)
        self._splitter.addWidget(content)

        self._splitter.setStretchFactor(0, 0)
        self._splitter.setStretchFactor(1, 1)
        self._splitter.setSizes([310, 1070])

        root_lay.addWidget(self._splitter)
        self.setStatusBar(QStatusBar())

    def _on_generate(self):
        if self._gen_worker and self._gen_worker.isRunning():
            self._gen_worker.cancel()
            self._gen_worker.wait(500)

        params = self._sidebar.params()
        method = self._sidebar.method_name()
        size = self._sidebar.resolution()

        self._tabs.setCurrentIndex(0)
        self._poly_panel.set_progress(0)
        self._poly_panel.set_status(f"Generating  {method}  at {size}×{size}…")
        self._sidebar.set_busy(True)
        self._set_status(f"Computing {method} polynomiograph…")

        self._gen_worker = GenerateWorker(
            self._sidebar.iter_func(), params, size,
            self._sidebar.randomize_colors(), self._sidebar.speed_variation(), self._sidebar.bg_rgb()
        )
        self._gen_worker.progress.connect(self._poly_panel.set_progress)
        self._gen_worker.finished.connect(lambda img, rm, im: self._on_gen_done(img, rm, im, method, params))
        self._gen_worker.error.connect(self._on_gen_error)
        self._gen_worker.start()

    def _on_gen_done(self, image, root_map, iter_map, method, params):
        self._poly_panel.render(image, root_map, iter_map, method, params)
        self._poly_panel.set_status(f"Done — {method}")
        self._sidebar.set_busy(False)
        self._set_status(f"Polynomiograph ready: {method}")

    def _on_gen_error(self, msg):
        self._sidebar.set_busy(False)
        self._poly_panel.set_status(f"Error: {msg}")
        self._set_status("Error during generation")
        QMessageBox.critical(self, "Generation Error", msg)

    def _on_compare(self):
        if self._cmp_worker and self._cmp_worker.isRunning():
            return

        params = self._sidebar.params()
        n_samp = self._sidebar.n_samples()

        self._tabs.setCurrentIndex(1)
        self._cmp_panel.set_progress("Starting comparison…", 0)
        self._sidebar.set_busy(True)
        self._set_status("Comparing 18 iteration schemes…")

        self._cmp_worker = CompareWorker(params, n_samp)
        self._cmp_worker.progress.connect(self._cmp_panel.set_progress)
        self._cmp_worker.finished.connect(lambda n, a, r: self._on_cmp_done(n, a, r, params, n_samp))
        self._cmp_worker.error.connect(self._on_cmp_error)
        self._cmp_worker.start()

    def _on_cmp_done(self, names, avgs, rates, params, n_samp):
        self._cmp_panel.render(names, avgs, rates, params, n_samp)
        self._sidebar.set_busy(False)
        self._set_status("Comparison complete")

    def _on_cmp_error(self, msg):
        self._sidebar.set_busy(False)
        self._cmp_panel.set_progress(f"Error: {msg}", 0)
        self._set_status("Error during comparison")
        QMessageBox.critical(self, "Comparison Error", msg)

    def _set_status(self, text):
        self.statusBar().showMessage(f"  {text}")

    def closeEvent(self, event):
        for w in (self._gen_worker, self._cmp_worker):
            if w is not None and w.isRunning():
                w.cancel()
        for w in (self._gen_worker, self._cmp_worker):
            if w is not None and w.isRunning():
                if not w.wait(3000):
                    w.terminate()
                    w.wait(500)
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Polynomiography")
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    app.setStyleSheet(QSS)

    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window,          QColor("#0D1117"))
    pal.setColor(QPalette.ColorRole.WindowText,      QColor("#E6EDF3"))
    pal.setColor(QPalette.ColorRole.Base,            QColor("#161B22"))
    pal.setColor(QPalette.ColorRole.AlternateBase,   QColor("#21262D"))
    pal.setColor(QPalette.ColorRole.Text,            QColor("#E6EDF3"))
    pal.setColor(QPalette.ColorRole.Button,          QColor("#21262D"))
    pal.setColor(QPalette.ColorRole.ButtonText,      QColor("#E6EDF3"))
    pal.setColor(QPalette.ColorRole.Highlight,       QColor("#388BFD"))
    pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
    pal.setColor(QPalette.ColorRole.ToolTipBase,     QColor("#161B22"))
    pal.setColor(QPalette.ColorRole.ToolTipText,     QColor("#E6EDF3"))
    app.setPalette(pal)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

