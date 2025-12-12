from PySide6.QtWidgets import QGridLayout, QPushButton, QLineEdit, QWidget
from PySide6.QtCore import Qt
from base_page import Page

class ArithmeticPage(Page):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.new_entry = True
        self.open_parentheses = 0
        self.display = QLineEdit("0")
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignRight)
        self.main_layout.addWidget(self.display)
        self.create_buttons_grid()

    def create_buttons_grid(self):
        self.buttons_widget = QWidget()
        buttons_layout = QGridLayout(self.buttons_widget)
        buttons_layout.setSpacing(5)
        button_map = [
            ("C", 0, 0), ("()", 0, 1), ("DEL", 0, 2), ("/", 0, 3),
            ("7", 1, 0), ("8", 1, 1), ("9", 1, 2), ("*", 1, 3),
            ("4", 2, 0), ("5", 2, 1), ("6", 2, 2), ("-", 2, 3),
            ("1", 3, 0), ("2", 3, 1), ("3", 3, 2), ("+", 3, 3),
            ("+/-", 4, 0), ("0", 4, 1), (".", 4, 2), ("=", 4, 3),
        ]
        self.calc_buttons = []
        for text, row, col in button_map:
            button = QPushButton(text)
            button.clicked.connect(lambda checked, t=text: self.on_button_clicked(t))
            if text in "C()DEL/*-+=()":
                button.setProperty("cssClass", "operator")
            buttons_layout.addWidget(button, row, col)
            self.calc_buttons.append(button)
        self.main_layout.addWidget(self.buttons_widget)

    def on_button_clicked(self, text):
        current_text = self.display.text()
        if text.isdigit():
            if self.new_entry or current_text == "0": self.display.setText(text); self.new_entry = False
            else: self.display.setText(current_text + text)
        elif text == ".":
            parts = current_text.replace("(", " ").replace(")", " ").replace("+", " ").replace("-", " ").replace("*", " ").replace("/", " ").split()
            if "." not in parts[-1]: self.display.setText(current_text + ".")
        elif text == "C": self.display.setText("0"); self.new_entry = True; self.open_parentheses = 0
        elif text == "DEL":
            if (self.new_entry and current_text == "0") or current_text == "Error": self.display.setText("0"); return
            if current_text and current_text[-1] == '(': self.open_parentheses -= 1
            if current_text and current_text[-1] == ')': self.open_parentheses += 1
            new_text = current_text[:-1]; self.display.setText(new_text if new_text else "0")
            if not new_text: self.new_entry = True
        elif text == "=":
            try:
                original_expression = self.display.text()
                expression = original_expression.replace('^', '**')
                if " root " in expression:
                    parts = expression.split(" root ")
                    base = parts[1]; root_val = parts[0]
                    expression = f"({base})**(1/({root_val}))"
                result = str(eval(expression))
                self.display.setText(result); self.main_window.add_to_history(original_expression, result)
            except Exception: self.display.setText("Error")
            self.new_entry = True; self.open_parentheses = 0
        elif text == "+/-":
            if current_text != "0" and not self.new_entry:
                if current_text.startswith('-'): self.display.setText(current_text[1:])
                else: self.display.setText('-' + current_text)
        elif text == "()":
            last_char = current_text[-1] if current_text else ""
            if self.new_entry: self.display.setText("("); self.open_parentheses = 1; self.new_entry = False
            elif self.open_parentheses > 0 and last_char not in "+-*/(": self.display.setText(current_text + ")"); self.open_parentheses -= 1
            elif last_char in "0123456789)": self.display.setText(current_text + "*("); self.open_parentheses +=1
            else: self.display.setText(current_text + "("); self.open_parentheses += 1
        else:
            if current_text == "Error": current_text = ""
            if current_text and current_text[-1] in "+-*/": self.display.setText(current_text[:-1] + text)
            else: self.display.setText(current_text + text)
            self.new_entry = False
