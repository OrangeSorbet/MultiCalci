import math
from PySide6.QtWidgets import QGridLayout, QPushButton, QWidget
from arithmetic import ArithmeticPage

class ScientificCalculatorPage(ArithmeticPage):
    def __init__(self, main_window):
        self.is_shift = False
        self.is_deg = True
        super().__init__(main_window)
        
    def create_buttons_grid(self):
        self.buttons_widget = QWidget()
        self.buttons_layout = QGridLayout(self.buttons_widget)
        self.buttons_layout.setSpacing(5)
        
        self.button_map_normal = [("2nd", 0, 0), ("Rad", 0, 1), ("sin", 0, 2), ("cos", 0, 3), ("tan", 0, 4), ("xʸ", 1, 0), ("log", 1, 1), ("ln", 1, 2), ("(", 1, 3), (")", 1, 4), ("y√x", 2, 0), ("C", 2, 1), ("DEL", 2, 2), ("%", 2, 3), ("/", 2, 4), ("x!", 3, 0), ("7", 3, 1), ("8", 3, 2), ("9", 3, 3), ("*", 3, 4), ("1/x", 4, 0), ("4", 4, 1), ("5", 4, 2), ("6", 4, 3), ("-", 4, 4), ("π", 5, 0), ("1", 5, 1), ("2", 5, 2), ("3", 5, 3), ("+", 5, 4), ("e", 6, 0), ("+/-", 6, 1), ("0", 6, 2), (".", 6, 3), ("=", 6, 4)]
        self.button_map_shift = [("2nd", 0, 0), ("Deg", 0, 1), ("sin⁻¹", 0, 2), ("cos⁻¹", 0, 3), ("tan⁻¹", 0, 4), ("x³", 1, 0), ("10ˣ", 1, 1), ("eˣ", 1, 2), ("(", 1, 3), (")", 1, 4), ("³√x", 2, 0), ("C", 2, 1), ("DEL", 2, 2), ("%", 2, 3), ("/", 2, 4), ("x!!", 3, 0), ("7", 3, 1), ("8", 3, 2), ("9", 3, 3), ("*", 3, 4), ("x²", 4, 0), ("4", 4, 1), ("5", 4, 2), ("6", 4, 3), ("-", 4, 4), ("π", 5, 0), ("1", 5, 1), ("2", 5, 2), ("3", 5, 3), ("+", 5, 4), ("e", 6, 0), ("+/-", 6, 1), ("0", 6, 2), (".", 6, 3), ("=", 6, 4)]
        
        self.calc_buttons = []
        self.update_buttons()
        self.main_layout.addWidget(self.buttons_widget)

    def update_buttons(self):
        for i in reversed(range(self.buttons_layout.count())): self.buttons_layout.itemAt(i).widget().setParent(None)
        self.calc_buttons.clear()
        button_map = self.button_map_shift if self.is_shift else self.button_map_normal
        for text, row, col in button_map:
            button = QPushButton(text)
            button.clicked.connect(lambda checked, t=text: self.on_button_clicked(t))
            if text not in "0123456789.": button.setProperty("cssClass", "operator")
            self.buttons_layout.addWidget(button, row, col)
            self.calc_buttons.append(button)
        self.main_window.change_theme(self.main_window.current_theme_name)

    def on_button_clicked(self, text):
        if text == "2nd": self.is_shift = not self.is_shift; self.update_buttons(); return
        if text in ["Rad", "Deg"]: self.is_deg = not self.is_deg; self.update_buttons(); return
        
        unary_functions = {"sin": "s", "cos": "c", "tan": "t", "sin⁻¹": "asin", "cos⁻¹": "acos", "tan⁻¹": "atan", "log": "log10", "ln": "log", "√": "sqrt", "x²": "sq", "1/x": "inv", "x!": "fact", "x³": "cub", "³√x": "cbrt", "10ˣ": "p10", "eˣ": "exp", "x!!": "dfact"}
        if text in unary_functions:
            try:
                val = float(self.display.text()); func_name = unary_functions[text]
                if func_name in "sct" and self.is_deg: val = math.radians(val)
                res = getattr(math, func_name)(val) if hasattr(math, func_name) else {"sq": val**2, "cub": val**3, "inv": 1/val, "cbrt": val**(1/3), "p10": 10**val, "dfact": self.double_factorial(int(val))}[func_name]
                if func_name in ["asin", "acos", "atan"] and self.is_deg: res = math.degrees(res)
                self.display.setText(str(res))
            except Exception: self.display.setText("Error")
            self.new_entry = True
        elif text == "xʸ": self.display.setText(self.display.text() + "^"); self.new_entry = False
        elif text == "y√x": self.display.setText(self.display.text() + " root "); self.new_entry = False
        elif text == "π": self.display.setText(str(math.pi)); self.new_entry = True
        elif text == "e": self.display.setText(str(math.e)); self.new_entry = True
        else: super().on_button_clicked(text)

    def double_factorial(self, n):
        if n < 0: return float('nan')
        if n == 0 or n == 1: return 1
        res = 1
        for i in range(n, 1, -2): res *= i
        return res
