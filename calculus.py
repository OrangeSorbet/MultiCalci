from PySide6.QtWidgets import QGridLayout, QPushButton, QLineEdit
from arithmetic import ArithmeticPage
from PySide6.QtWidgets import QGridLayout, QPushButton, QLineEdit, QWidget

class CalculusPage(ArithmeticPage):
    def __init__(self, main_window):
        self.is_shift = False
        self.is_deg = True
        super().__init__(main_window)
        
    def create_buttons_grid(self):
        self.buttons_widget = QWidget()
        self.buttons_layout = QGridLayout(self.buttons_widget)
        self.buttons_layout.setSpacing(5)

        self.button_map_normal = [("2nd", 0, 0), ("Rad", 0, 1), ("sin", 0, 2), ("cos", 0, 3), ("tan", 0, 4), ("log", 1, 0), ("ln", 1, 1), ("(", 1, 2), (")", 1, 3), ("C", 1, 4), ("d/dx", 2, 0), ("∫", 2, 1), ("∑", 2, 2), ("DEL", 2, 3), ("/", 2, 4), ("M 2x2", 3, 0), ("7", 3, 1), ("8", 3, 2), ("9", 3, 3), ("*", 3, 4), ("M 3x3", 4, 0), ("4", 4, 1), ("5", 4, 2), ("6", 4, 3), ("-", 4, 4), ("π", 5, 0), ("1", 5, 1), ("2", 5, 2), ("3", 5, 3), ("+", 5, 4), ("e", 6, 0), ("+/-", 6, 1), ("0", 6, 2), (".", 6, 3), ("=", 6, 4)]
        self.button_map_shift = [("2nd", 0, 0), ("Deg", 0, 1), ("sin⁻¹", 0, 2), ("cos⁻¹", 0, 3), ("tan⁻¹", 0, 4), ("10ˣ", 1, 0), ("eˣ", 1, 1), ("(", 1, 2), (")", 1, 3), ("C", 1, 4), ("d/dx", 2, 0), ("∫(a,b)", 2, 1), ("∑", 2, 2), ("DEL", 2, 3), ("/", 2, 4), ("M 2x2", 3, 0), ("7", 3, 1), ("8", 3, 2), ("9", 3, 3), ("*", 3, 4), ("M 3x3", 4, 0), ("4", 4, 1), ("5", 4, 2), ("6", 4, 3), ("-", 4, 4), ("π", 5, 0), ("1", 5, 1), ("2", 5, 2), ("3", 5, 3), ("+", 5, 4), ("e", 6, 0), ("+/-", 6, 1), ("0", 6, 2), (".", 6, 3), ("=", 6, 4)]
        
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
        if text in ["d/dx", "∫", "∫(a,b)", "∑", "M 2x2", "M 3x3"]:
            self.display.setText(f"{text} (not implemented)")
            self.new_entry = True
            return
        super().on_button_clicked(text)
