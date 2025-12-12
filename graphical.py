import numpy as np
import re
import json
import os
from PySide6.QtWidgets import (
    QGridLayout, QPushButton, QLineEdit, QWidget, QVBoxLayout, QStackedWidget,
    QDialog, QLabel, QScrollArea, QHBoxLayout, QFrame
)
from PySide6.QtCore import Qt, QPoint, Signal, QEvent
from PySide6.QtGui import QFont, QIcon, QKeyEvent, QPixmap, QPainter, QColor
import matplotlib
matplotlib.use('Agg') # Use a non-interactive backend for rendering
from matplotlib.figure import Figure as MplFig
from io import BytesIO

# Matplotlib imports for embedding the graph
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar


# It's assumed 'base_page' is in the project structure.
# If not, you can replace 'Page' with 'QWidget'.
try:
    from base_page import Page
except ImportError:
    class Page(QWidget):
        def __init__(self, main_window=None):
            super().__init__()
            self.main_window = main_window
            self.main_layout = QVBoxLayout(self)
            self.setLayout(self.main_layout)

# --- Equation Input Widget with LaTeX Rendering ---
class EquationInput(QWidget):
    textChanged = Signal()
    deleted = Signal(object)
    gotFocus = Signal(object)

    def __init__(self, color, parent=None):
        super().__init__(parent)
        self.color = color
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        self.color_swatch = QFrame()
        self.color_swatch.setFixedSize(10, 30)
        self.color_swatch.setStyleSheet(f"background-color: {self.color}; border-radius: 5px;")
        layout.addWidget(self.color_swatch)

        self.stack = QStackedWidget()
        self.editor = QLineEdit("y = x")
        self.rendered_label = QLabel()
        self.rendered_label.setAlignment(Qt.AlignCenter)
        self.stack.addWidget(self.editor)
        self.stack.addWidget(self.rendered_label)
        layout.addWidget(self.stack)

        self.delete_btn = QPushButton("X")
        self.delete_btn.setFixedSize(30, 30)
        self.delete_btn.clicked.connect(lambda: self.deleted.emit(self))
        layout.addWidget(self.delete_btn)

        self.editor.textChanged.connect(self.update_rendered_text)
        self.editor.returnPressed.connect(self.show_label)
        
        self.setFocusProxy(self.editor)
        self.update_rendered_text(final_render=True)
        self.show_label()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.gotFocus.emit(self)

    def mouseDoubleClickEvent(self, event):
        self.show_editor()

    def show_editor(self):
        self.stack.setCurrentWidget(self.editor)
        self.editor.setFocus()

    def show_label(self):
        self.update_rendered_text(final_render=True)
        self.stack.setCurrentWidget(self.rendered_label)

    def text(self):
        return self.editor.text()

    def update_rendered_text(self, final_render=False):
        expression = self.editor.text()
        if not expression:
            self.rendered_label.setText("")
            if final_render: self.textChanged.emit()
            return
            
        latex_expr = expression.replace('**', '^').replace('*', ' \\cdot ')
        latex_expr = re.sub(r'sqrt\((.*?)\)', r'\\sqrt{\1}', latex_expr)
        for f in ['sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'sinh', 'cosh', 'tanh']:
            latex_expr = latex_expr.replace(f+'(', f'\\{f}(')
        
        try:
            pixmap = self.render_latex(f"${latex_expr}$")
            self.rendered_label.setPixmap(pixmap)
        except Exception as e:
            self.rendered_label.setText(expression)
        
        if final_render:
            self.textChanged.emit()

    def render_latex(self, latex_string):
        fig = MplFig(figsize=(4, 0.5), dpi=150, facecolor='#333333')
        fig.text(0.5, 0.5, latex_string, ha='center', va='center', color='white', fontsize=12)
        
        buf = BytesIO()
        fig.savefig(buf, format='png', transparent=True)
        buf.seek(0)
        
        pixmap = QPixmap()
        pixmap.loadFromData(buf.getvalue(), 'PNG')
        return pixmap

class GraphicalPage(Page):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.is_shifted = False
        self.func_buttons = {}
        self.equations = {}; self.new_entry = True
        self.CONSTANTS = {}
        self.equation_inputs = []
        self.active_editor = None
        self.plot_colors = ['#00FFFF', '#FF00FF', '#FFFF00', '#00FF00', '#FF8C00', '#FFFFFF', '#FF69B4', '#7B68EE']
        self.load_constants()

        self.view_stack = QStackedWidget(); self.main_layout.addWidget(self.view_stack)
        self.create_plotter_view(); self.create_poly_solver_view()
        self.view_stack.addWidget(self.plotter_view); self.view_stack.addWidget(self.poly_solver_view)
        self.plot_graph()

    def load_constants(self):
        try:
            script_dir = os.path.dirname(__file__)
            file_path = os.path.join(script_dir, 'constants.json')
            with open(file_path, 'r', encoding='utf-8') as f:
                self.CONSTANTS = json.load(f)
        except Exception as e:
            print(f"Error loading constants.json: {e}")
            self.CONSTANTS = {}

    def create_plotter_view(self):
        self.plotter_view = QWidget()
        main_hbox = QHBoxLayout(self.plotter_view)

        left_panel = QWidget()
        left_vbox = QVBoxLayout(left_panel)
        
        self.equation_scroll_area = QScrollArea()
        self.equation_scroll_area.setWidgetResizable(True)
        self.equation_widget = QWidget()
        self.equation_layout = QVBoxLayout(self.equation_widget)
        self.equation_layout.setAlignment(Qt.AlignTop)
        self.equation_scroll_area.setWidget(self.equation_widget)
        
        add_equation_btn = QPushButton("+ Add Equation")
        add_equation_btn.clicked.connect(self.add_equation_input)

        left_vbox.addWidget(self.equation_scroll_area, 1)
        left_vbox.addWidget(add_equation_btn)

        self.canvas_container = QWidget()
        self.canvas_container.installEventFilter(self)
        canvas_layout = QVBoxLayout(self.canvas_container)
        canvas_layout.setContentsMargins(0,0,0,0); self.canvas = MplCanvas(self, width=5, height=4, dpi=100, square=False)
        self.pop_out_button = QPushButton("↗"); self.pop_out_button.setFixedSize(25, 25)
        self.pop_out_button.setStyleSheet("font-size: 18px; border-radius: 12px; background-color: rgba(100,100,100,150); color: white;")
        self.pop_out_button.clicked.connect(self.pop_out_graph)
        self.pop_out_button.hide()
        graph_layout = QHBoxLayout(); graph_layout.setContentsMargins(5,5,5,5)
        graph_layout.addWidget(self.pop_out_button, alignment=Qt.AlignTop | Qt.AlignLeft); graph_layout.addStretch()
        self.canvas.setLayout(graph_layout); canvas_layout.addWidget(self.canvas)
        left_vbox.addWidget(self.canvas_container, 1)
        
        self.keyboard_stack = QStackedWidget()
        self.create_keyboards()

        main_hbox.addWidget(left_panel, 1)
        main_hbox.addWidget(self.keyboard_stack, 1)

        self.add_equation_input()

    def add_equation_input(self):
        color = self.plot_colors[len(self.equation_inputs) % len(self.plot_colors)]
        new_input = EquationInput(color)
        new_input.deleted.connect(self.remove_equation_input)
        new_input.textChanged.connect(self.plot_graph)
        new_input.gotFocus.connect(self.set_active_editor)
        self.equation_inputs.append(new_input)
        self.equation_layout.addWidget(new_input)
        self.set_active_editor(new_input)
        new_input.show_editor()
        return new_input
    
    def set_active_editor(self, eq_input):
        self.active_editor = eq_input.editor

    def remove_equation_input(self, input_widget):
        if len(self.equation_inputs) > 1:
            self.equation_inputs.remove(input_widget)
            input_widget.deleteLater()
            self.plot_graph()
            if self.active_editor is input_widget.editor:
                self.set_active_editor(self.equation_inputs[-1])

    def create_poly_solver_view(self):
        self.poly_solver_view = QWidget(); solver_layout = QVBoxLayout(self.poly_solver_view)
        self.poly_stack = QStackedWidget(); solver_layout.addWidget(self.poly_stack)
        self.p2_widget,_,_ = self.create_poly_degree_widget(2)
        self.p3_widget,_,_ = self.create_poly_degree_widget(3)
        self.p4_widget,_,_ = self.create_poly_degree_widget(4)
        self.poly_stack.addWidget(self.p2_widget); self.poly_stack.addWidget(self.p3_widget); self.poly_stack.addWidget(self.p4_widget)
        solver_nav = QHBoxLayout()
        for i, deg in enumerate(["2nd", "3rd", "4th"]):
            btn = QPushButton(f"{deg} Degree"); btn.clicked.connect(lambda chk, idx=i: self.poly_stack.setCurrentIndex(idx))
            solver_nav.addWidget(btn)
        solver_layout.addLayout(solver_nav)
        back_button = QPushButton("Back to Plotter"); back_button.clicked.connect(lambda: self.view_stack.setCurrentIndex(0))
        solver_layout.addWidget(back_button)

    def create_poly_degree_widget(self, degree):
        widget = QWidget(); layout = QVBoxLayout(widget)
        coeffs = ['a','b','c','d','e'][:degree+1]
        equation = " + ".join([f"{c}x^{degree-i}" if degree-i>1 else f"{c}x" if degree-i==1 else c for i,c in enumerate(coeffs)])+" = 0"
        layout.addWidget(QLabel(equation))
        inputs = [QLineEdit() for _ in coeffs]
        for i, c in enumerate(coeffs): inputs[i].setPlaceholderText(c)
        for inp in inputs: layout.addWidget(inp)
        result_label = QLabel("Roots:")
        solve_button = QPushButton("Solve"); solve_button.clicked.connect(lambda: self.solve_poly(degree, inputs, result_label))
        layout.addWidget(solve_button); layout.addWidget(result_label); layout.addStretch()
        return widget, inputs, result_label

    def create_keyboards(self):
        self.main_keyboard = self.create_main_keyboard()
        self.abc_keyboard = self.create_abc_keyboard()
        self.greek_keyboard = self.create_greek_keyboard()
        self.trig_keyboard = self.create_trig_keyboard()
        self.func_keyboard = self.create_func_keyboard()
        self.comp_keyboard = self.create_comp_keyboard()
        self.exp_keyboard = self.create_exp_keyboard()
        self.constants_keyboard_widget = self.create_constants_keyboard_widget()
        self.help_view = self.create_help_view_widget()
        
        self.keyboard_stack.addWidget(self.main_keyboard) # 0
        self.keyboard_stack.addWidget(self.abc_keyboard) # 1
        self.keyboard_stack.addWidget(self.greek_keyboard) # 2
        self.keyboard_stack.addWidget(self.trig_keyboard) # 3
        self.keyboard_stack.addWidget(self.func_keyboard) # 4
        self.keyboard_stack.addWidget(self.comp_keyboard) # 5
        self.keyboard_stack.addWidget(self.exp_keyboard) # 6
        self.keyboard_stack.addWidget(self.constants_keyboard_widget) # 7
        self.keyboard_stack.addWidget(self.help_view) # 8
        
    def create_main_keyboard(self):
        widget = QWidget(); layout = QGridLayout(widget)
        button_map = [
            ("trig", 0, 0), ("func", 0, 1), ("comp", 0, 2), ("exp", 0, 3), ("C", 0, 4),
            ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("/", 1, 3), ("DEL", 1, 4),
            ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("*", 2, 3), ("Poly", 2, 4),
            ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("-", 3, 3), ("const", 3, 4),
            ("(-)", 4, 0), ("0", 4, 1), (".", 4, 2), ("+", 4, 3), ("αβγ", 4, 4),
            ("(", 5, 0), (")", 5, 1), ("=", 5, 2), ("Plot", 5, 3), ("abc", 5, 4),
        ]
        self.add_buttons_to_layout(layout, button_map)
        return widget

    def create_menu_keyboard(self, buttons, back_text="Back"):
        widget = QWidget()
        main_layout = QVBoxLayout(widget)
        grid_layout = QGridLayout()
        
        row, col = 0, 0
        for text in buttons:
            grid_layout.addWidget(QPushButton(text), row, col)
            col += 1
            if col > 3: # 4 columns
                col = 0; row += 1
        
        main_layout.addLayout(grid_layout)
        back_button = QPushButton(back_text)
        back_button.clicked.connect(lambda: self.on_button_clicked("Back"))
        main_layout.addWidget(back_button)
        self.add_buttons_to_layout(main_layout, [])
        return widget

    def create_abc_keyboard(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        keys = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
        for row_keys in keys:
            h_layout = QHBoxLayout()
            for key in row_keys:
                btn = QPushButton(key)
                btn.clicked.connect(lambda chk, t=key.lower(): self.on_button_clicked(t))
                h_layout.addWidget(btn)
            layout.addLayout(h_layout)
        back_button = QPushButton("Back"); back_button.clicked.connect(lambda: self.on_button_clicked("Back"))
        layout.addWidget(back_button)
        return widget

    def create_greek_keyboard(self):
        greek_letters = ['α','β','γ','δ','ε','ζ','η','θ','ι','κ','λ','μ','ν','ξ','ο','π','ρ','σ','τ','υ','φ','χ','ψ','ω','Α','Β','Γ','Δ','Ε','Ζ','Η','Θ','Ι','Κ','Λ','Μ','Ν','Ξ','Ο','Π','Ρ','Σ','Τ','Υ','Φ','Χ','Ψ','Ω']
        return self.create_menu_keyboard(greek_letters)

    def create_trig_keyboard(self):
        buttons = ["sin()", "cos()", "tan()", "asin()", "acos()", "atan()", "sinh()", "cosh()", "tanh()", "asinh()", "acosh()", "atanh()"]
        return self.create_menu_keyboard(buttons)

    def create_func_keyboard(self):
        buttons = ["abs()", "ceil()", "floor()", "f(x)", "g(x)"]
        return self.create_menu_keyboard(buttons)

    def create_comp_keyboard(self):
        buttons = [">", "<", "==", "!=", ">=", "<="]
        return self.create_menu_keyboard(buttons)

    def create_exp_keyboard(self):
        buttons = ["^", "sqrt()", "log()", "ln()", "10^()", "e^()", "e", "i", "π"]
        return self.create_menu_keyboard(buttons)

    def create_constants_keyboard_widget(self):
        widget = QWidget()
        main_layout = QVBoxLayout(widget)
        main_layout.setContentsMargins(0, 5, 0, 5)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True); scroll_area.setStyleSheet("border: none;")
        scroll_content = QWidget(); grid_layout = QGridLayout(scroll_content)
        row, col = 0, 0
        for category, consts in self.CONSTANTS.items():
            for const_symbol in consts.keys():
                button = QPushButton(const_symbol)
                button.clicked.connect(lambda chk, t=const_symbol: self.on_button_clicked(t))
                grid_layout.addWidget(button, row, col)
                col += 1
                if col > 3: col = 0; row += 1
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
        
        nav_layout = QHBoxLayout()
        back_button = QPushButton("Back"); back_button.clicked.connect(lambda: self.on_button_clicked("Back"))
        help_button = QPushButton("Help"); help_button.clicked.connect(lambda: self.on_button_clicked("Help"))
        nav_layout.addWidget(back_button); nav_layout.addWidget(help_button)
        main_layout.addLayout(nav_layout)
        return widget

    def create_help_view_widget(self):
        widget = QWidget(); layout = QVBoxLayout(widget)
        scroll_area = QScrollArea(); scroll_area.setWidgetResizable(True)
        help_text = ""
        for category, consts in self.CONSTANTS.items():
            help_text += f"<b>{category}</b><br>"
            for symbol, data in consts.items():
                value = data[1]
                name = data[2]
                help_text += f"&nbsp;&nbsp;<b>{symbol}</b> = {name} ({value})<br>"
            help_text += "<br>"
        label = QLabel(help_text); label.setWordWrap(True)
        scroll_area.setWidget(label)
        back_button = QPushButton("Back to Constants"); back_button.clicked.connect(lambda: self.keyboard_stack.setCurrentIndex(7))
        layout.addWidget(scroll_area); layout.addWidget(back_button)
        return widget

    def add_buttons_to_layout(self, layout, button_map):
        if button_map:
             for item in button_map:
                widget, row, col = item[0], item[1], item[2]
                row_span=item[3] if len(item)>3 else 1; col_span=item[4] if len(item)>4 else 1
                if isinstance(widget, str):
                    button = QPushButton(widget); button.setObjectName(widget)
                    button.clicked.connect(lambda chk, t=widget: self.on_button_clicked(t))
                    if widget not in "0123456789.()": button.setProperty("cssClass", "operator")
                    layout.addWidget(button, row, col, row_span, col_span)
        else:
            for i in range(layout.count()):
                item = layout.itemAt(i)
                if item.widget() and isinstance(item.widget(), QPushButton):
                    btn = item.widget()
                    btn.clicked.connect(lambda chk, t=btn.text(): self.on_button_clicked(t))
                elif item.layout():
                    self.add_buttons_to_layout(item.layout(), [])

    def on_button_clicked(self, text):
        if text == "Back": self.keyboard_stack.setCurrentIndex(0); return
        if text == "abc": self.keyboard_stack.setCurrentIndex(1); return
        if text == "αβγ": self.keyboard_stack.setCurrentIndex(2); return
        if text == "trig": self.keyboard_stack.setCurrentIndex(3); return
        if text == "func": self.keyboard_stack.setCurrentIndex(4); return
        if text == "comp": self.keyboard_stack.setCurrentIndex(5); return
        if text == "exp": self.keyboard_stack.setCurrentIndex(6); return
        if text == "const": self.keyboard_stack.setCurrentIndex(7); return
        if text == "Help": self.keyboard_stack.setCurrentIndex(8); return
        if text == "Plot": self.plot_graph(); return
        if text == "Poly": self.view_stack.setCurrentIndex(1); return
        
        if not self.active_editor:
            self.set_active_editor(self.equation_inputs[-1])
            self.equation_inputs[-1].show_editor()

        current_text = self.active_editor.text()
        
        if text == "C": self.active_editor.setText(""); return
        if text == "DEL": self.active_editor.setText(current_text[:-1]); return
        
        text_to_insert = text
        if "()" in text_to_insert:
            self.active_editor.setText(current_text + text_to_insert)
            self.active_editor.setCursorPosition(self.active_editor.cursorPosition() - 1)
        else:
            self.active_editor.setText(current_text + text)

    def _prepare_expression(self, expression):
        if not isinstance(expression, str): return ""
        
        all_constants = []
        for category in self.CONSTANTS.values():
            for symbol, data in category.items():
                value = data[1]
                all_constants.append((symbol, str(value)))
        all_constants.sort(key=lambda x: len(x[0]), reverse=True)

        for symbol, value in all_constants:
            expression = re.sub(r'\b' + re.escape(symbol) + r'\b', f"({value})", expression)

        expression = expression.replace('^', '**').replace('π', 'np.pi')
        for f in ['sin', 'cos', 'tan', 'log10', 'log', 'sqrt', 'exp', 'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh', 'asinh', 'acosh', 'atanh', 'abs', 'ceil', 'floor']:
            expression = expression.replace(f+'(', f'np.{f}(')
        
        expression = re.sub(r'(?<=[0-9.)])(?=[a-zA-Z(])', '*', expression)
        expression = re.sub(r'(?<=[a-zA-Z)])(?=\()', '*', expression)
        expression = re.sub(r'(?<=\))(?=[0-9a-zA-Z])', '*', expression)

        for func in ['sin', 'cos', 'tan', 'log', 'ln', 'sqrt', 'exp', 'arcsin', 'arccos', 'arctan']:
            expression = expression.replace(f'np.{func}*', f'np.{func}')
        return expression

    def plot_graph(self):
        self.canvas.axes.cla(); self.canvas.axes.grid(True, linestyle='--', color='#444444')
        self.canvas.axes.axhline(0, color='#666666', linewidth=0.7); self.canvas.axes.axvline(0, color='#666666', linewidth=0.7)
        
        has_plotted = False
        legend_handles = []
        for i, eq_input in enumerate(self.equation_inputs):
            raw_expression = eq_input.text()
            if not raw_expression: continue

            expression = self._prepare_expression(raw_expression)
            color = self.plot_colors[i % len(self.plot_colors)]
            
            safe_dict = { 'np': np }
            try:
                x = np.linspace(-10, 10, 1000)
                if 'y' in expression and '=' in expression:
                    parts = expression.split('='); lhs = parts[0].strip(); rhs = parts[1].strip() if len(parts)>1 else "0"
                    y = np.linspace(-10, 10, 1000); X, Y = np.meshgrid(x, y)
                    safe_dict.update({'x': X, 'y': Y})
                    Z = eval(lhs, {"__builtins__":{}}, safe_dict) - eval(rhs, {"__builtins__":{}}, safe_dict)
                    contour = self.canvas.axes.contour(X, Y, Z, [0], colors=color)
                    # Create a proxy artist for the legend
                    proxy = matplotlib.lines.Line2D([], [], color=color, label=raw_expression)
                    legend_handles.append(proxy)
                else:
                    safe_dict['x'] = x
                    y_data = eval(expression, {"__builtins__":{}}, safe_dict)
                    line, = self.canvas.axes.plot(x, y_data, label=raw_expression, color=color)
                    legend_handles.append(line)
                has_plotted = True
            except Exception as e:
                print(f"Error plotting graph: {e} (Expression: '{expression}')")
        
        if not has_plotted:
            self.canvas.axes.set_xlim(-10, 10)
            self.canvas.axes.set_ylim(-10, 10)
        
        if legend_handles:
            self.canvas.axes.legend(handles=legend_handles, facecolor='#333', edgecolor='#555', labelcolor='white')

        self.canvas.draw()

    def solve_poly(self, degree, inputs, result_label):
        try:
            coeffs = [float(inp.text()) for inp in inputs]
            roots = np.roots(coeffs)
            result_text = "Roots: " + ", ".join([f"{r.real if r.imag == 0 else r:.2f}" for r in roots])
            result_label.setText(result_text)
        except Exception: result_label.setText("Roots: Invalid input")

    def pop_out_graph(self):
        equations = [eq.text() for eq in self.equation_inputs]
        self.graph_window = GraphWindow(equations, self)
        self.graph_window.show()

    def eventFilter(self, watched, event):
        if watched is self.canvas_container:
            if event.type() == QEvent.Enter: self.pop_out_button.show()
            elif event.type() == QEvent.Leave: self.pop_out_button.hide()
        return super().eventFilter(watched, event)

# Matplotlib Canvas Widget
class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100, square=True):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='black')
        self.axes = self.fig.add_subplot(111); self.axes.set_facecolor('black')
        if square:
            self.axes.set_aspect('equal', adjustable='box')
        self.axes.tick_params(axis='x', colors='white'); self.axes.tick_params(axis='y', colors='white')
        for spine in self.axes.spines.values(): spine.set_edgecolor('white')
        super(MplCanvas, self).__init__(self.fig)
        self.fig.tight_layout()
        
# New Window for Popped-out Graph with Advanced Features
class GraphWindow(QDialog):
    def __init__(self, expressions, parent_page):
        super().__init__()
        self.parent_page = parent_page
        self.expressions = expressions
        self.lines = []
        self.tangent_line = None
        self.show_tangent = False
        self.setWindowTitle("Graph Analysis"); self.setMinimumSize(800, 600)
        
        main_layout = QVBoxLayout(self)
        
        top_bar = QHBoxLayout()
        self.analyze_button = QPushButton("Analyze Functions")
        self.analyze_button.clicked.connect(self.show_analysis)
        top_bar.addWidget(self.analyze_button)
        top_bar.addStretch()
        main_layout.addLayout(top_bar)

        self.canvas = MplCanvas(self, width=8, height=6, dpi=100, square=True)
        self.toolbar = NavigationToolbar(self.canvas, self)
        main_layout.addWidget(self.toolbar); main_layout.addWidget(self.canvas)
        
        self.info_label = QLabel("Scroll to Zoom | Press 't' to toggle tangent line on first function")
        main_layout.addWidget(self.info_label)
        
        self.canvas.axes.set_xlim(-10, 10)
        self.canvas.axes.set_ylim(-10, 10)
        self.plot()
        
        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_move)
        self.canvas.mpl_connect('scroll_event', self.on_scroll)
        self.canvas.setFocusPolicy(Qt.ClickFocus)
        self.canvas.setFocus()

    def show_analysis(self):
        if not self.lines:
            msg_box = QDialog(self)
            msg_box.setWindowTitle("Analysis")
            layout = QVBoxLayout(msg_box)
            layout.addWidget(QLabel("Function analysis is only available for explicit functions (y = ...)."))
            msg_box.exec()
            return
        
        all_results = []
        for line in self.lines:
            x_data, y_data = line.get_data()
            analysis_results = self.analyze_function(x_data, y_data)
            all_results.append((line.get_label(), analysis_results))
        
        self.analysis_window = AnalysisWindow(all_results, self)
        self.analysis_window.show()

    def analyze_function(self, x_data, y_data):
        results = {}
        results["Domain"] = f"x ∈ [{x_data.min():.2f}, {x_data.max():.2f}] (visible)"
        results["Range"] = f"y ∈ [{y_data.min():.2f}, {y_data.max():.2f}] (visible)"
        y_intercepts = self.find_intercepts(x_data, y_data, find_y=True)
        results["Y-Intercept"] = ", ".join([f"(0, {y:.2f})" for x, y in y_intercepts]) or "None in view"
        x_intercepts = self.find_intercepts(x_data, y_data, find_y=False)
        results["X-Intercepts"] = ", ".join([f"({x:.2f}, 0)" for x, y in x_intercepts]) or "None in view"
        minima = [(x_data[i], y_data[i]) for i in range(1, len(y_data)-1) if y_data[i] < y_data[i-1] and y_data[i] < y_data[i+1]]
        maxima = [(x_data[i], y_data[i]) for i in range(1, len(y_data)-1) if y_data[i] > y_data[i-1] and y_data[i] > y_data[i+1]]
        results["Local Minima"] = ", ".join([f"({x:.2f}, {y:.2f})" for x, y in minima]) or "None detected"
        results["Local Maxima"] = ", ".join([f"({x:.2f}, {y:.2f})" for x, y in maxima]) or "None detected"
        increasing = "Yes" if np.all(np.diff(y_data) > 0) else "No"
        decreasing = "Yes" if np.all(np.diff(y_data) < 0) else "No"
        results["Monotonicity"] = f"Increasing: {increasing}, Decreasing: {decreasing}"
        return results

    def find_intercepts(self, x_data, y_data, find_y=False):
        intercepts = []
        if find_y:
            if x_data.min() <= 0 <= x_data.max():
                y_val = np.interp(0, x_data, y_data)
                intercepts.append((0, y_val))
        else:
            for i in range(len(y_data) - 1):
                if np.sign(y_data[i]) != np.sign(y_data[i+1]):
                    x_intercept = np.interp(0, [y_data[i], y_data[i+1]], [x_data[i], x_data[i+1]])
                    intercepts.append((x_intercept, 0))
        return intercepts

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_T:
            self.show_tangent = not self.show_tangent
            self.info_label.setText(f"Tangent mode {'ON' if self.show_tangent else 'OFF'}. Hover over graph.")
            if not self.show_tangent and self.tangent_line:
                self.tangent_line.remove()
                self.tangent_line = None
                self.canvas.draw()
        else:
            super().keyPressEvent(event)

    def plot(self):
        xlim = self.canvas.axes.get_xlim()
        ylim = self.canvas.axes.get_ylim()
        self.canvas.axes.cla(); self.canvas.axes.grid(True, linestyle='--', color='#444444')
        self.canvas.axes.set_aspect('equal', adjustable='box')
        self.lines = []
        legend_handles = []
        
        for i, raw_expression in enumerate(self.expressions):
            if not raw_expression: continue
            expression = self.parent_page._prepare_expression(raw_expression)
            color = self.parent_page.plot_colors[i % len(self.parent_page.plot_colors)]
            safe_dict = {'np': np}
            try:
                x_range = np.linspace(xlim[0], xlim[1], 2000)
                if 'y' in expression and '=' in expression:
                    y_range = np.linspace(ylim[0], ylim[1], 2000)
                    X, Y = np.meshgrid(x_range, y_range)
                    safe_dict.update({'x': X, 'y': Y})
                    parts = expression.split('='); lhs = parts[0].strip(); rhs = parts[1].strip() if len(parts)>1 else "0"
                    Z = eval(lhs, {"__builtins__":{}}, safe_dict) - eval(rhs, {"__builtins__":{}}, safe_dict)
                    contour = self.canvas.axes.contour(X, Y, Z, [0], colors=color)
                    proxy = matplotlib.lines.Line2D([], [], color=color, label=raw_expression)
                    legend_handles.append(proxy)
                else:
                    safe_dict['x'] = x_range
                    y_data = eval(expression, {"__builtins__":{}}, safe_dict)
                    line, = self.canvas.axes.plot(x_range, y_data, label=raw_expression, color=color)
                    self.lines.append(line)
                    legend_handles.append(line)
            except Exception as e:
                print(f"Error in pop-out plot: {e}")
        
        if legend_handles:
            self.canvas.axes.legend(handles=legend_handles, facecolor='#333', edgecolor='#555', labelcolor='white')
        self.canvas.axes.set_xlim(xlim); self.canvas.axes.set_ylim(ylim)
        self.canvas.draw()

    def on_mouse_move(self, event):
        if not self.lines or not event.inaxes or not self.show_tangent:
            if self.tangent_line:
                self.tangent_line.remove()
                self.tangent_line = None
                self.canvas.draw()
            return

        x, y = event.xdata, event.ydata
        x_data, y_data = self.lines[0].get_data()
        index = np.argmin(np.abs(x_data - x))
        px, py = x_data[index], y_data[index]

        if 0 < index < len(x_data) - 1:
            dx = x_data[index+1] - x_data[index-1]
            dy = y_data[index+1] - y_data[index-1]
            slope = dy / dx if dx != 0 else np.inf
        else: slope = np.nan
        
        angle = np.degrees(np.arctan(slope))
        self.info_label.setText(f"Point: ({px:.2f}, {py:.2f}) | Slope: {slope:.3f} | Angle: {angle:.2f}°")

        if self.tangent_line: self.tangent_line.remove()
        tangent_x_range = np.linspace(px - (px-self.canvas.axes.get_xlim()[0])*0.1, px + (self.canvas.axes.get_xlim()[1]-px)*0.1, 2)
        tangent_y_range = slope * (tangent_x_range - px) + py
        self.tangent_line, = self.canvas.axes.plot(tangent_x_range, tangent_y_range, 'r--', linewidth=1)
        self.canvas.draw()

    def on_scroll(self, event):
        ax = self.canvas.axes
        cur_xlim = ax.get_xlim(); cur_ylim = ax.get_ylim()
        
        zoom_factor = 0.2
        x_range = cur_xlim[1] - cur_xlim[0]
        y_range = cur_ylim[1] - cur_ylim[0]

        if event.button == 'up': # Zoom in
            zoom_amount_x = x_range * zoom_factor / 2
            zoom_amount_y = y_range * zoom_factor / 2
            new_xlim = (cur_xlim[0] + zoom_amount_x, cur_xlim[1] - zoom_amount_x)
            new_ylim = (cur_ylim[0] + zoom_amount_y, cur_ylim[1] - zoom_amount_y)
        else: # Zoom out
            zoom_amount_x = x_range * zoom_factor / 2
            zoom_amount_y = y_range * zoom_factor / 2
            new_xlim = (cur_xlim[0] - zoom_amount_x, cur_xlim[1] + zoom_amount_x)
            new_ylim = (cur_ylim[0] - zoom_amount_y, cur_ylim[1] + zoom_amount_y)

        if new_xlim[1] > new_xlim[0] and new_ylim[1] > new_ylim[0]:
            ax.set_xlim(new_xlim)
            ax.set_ylim(new_ylim)
        
        self.plot()

# New Window for displaying function analysis
class AnalysisWindow(QDialog):
    def __init__(self, all_results, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Function Analysis")
        self.setMinimumWidth(450)

        main_layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        
        for i, (label, results) in enumerate(all_results):
            if i > 0:
                line = QFrame()
                line.setFrameShape(QFrame.HLine)
                line.setFrameShadow(QFrame.Sunken)
                scroll_layout.addWidget(line)

            title = QLabel(f"<b>Analysis for: {label}</b>")
            title.setStyleSheet("font-size: 14px; margin-top: 10px;")
            scroll_layout.addWidget(title)

            for key, value in results.items():
                h_layout = QHBoxLayout()
                key_label = QLabel(f"<b>{key}:</b>")
                value_label = QLabel(str(value))
                value_label.setWordWrap(True)
                h_layout.addWidget(key_label)
                h_layout.addWidget(value_label, 1)
                scroll_layout.addLayout(h_layout)
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        main_layout.addWidget(close_button, alignment=Qt.AlignRight)
