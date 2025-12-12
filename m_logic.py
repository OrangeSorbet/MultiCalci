from PySide6.QtWidgets import QGridLayout, QPushButton
from arithmetic import ArithmeticPage
from PySide6.QtWidgets import QGridLayout, QPushButton, QLineEdit, QWidget

class MLogicPage(ArithmeticPage):
    def create_buttons_grid(self):
        self.buttons_widget = QWidget()
        buttons_layout = QGridLayout(self.buttons_widget)
        buttons_layout.setSpacing(5)
        button_map = [("p", 0, 0), ("q", 0, 1), ("r", 0, 2), ("s", 0, 3), ("t", 0, 4), ("T", 1, 0), ("F", 1, 1), ("¬", 1, 2), ("(", 1, 3), (")", 1, 4), ("∧", 2, 0), ("∨", 2, 1), ("→", 2, 2), ("↔", 2, 3), ("C", 2, 4), ("DEL", 3, 0, 1, 2), ("=", 3, 2, 1, 3)]
        self.calc_buttons = []
        for item in button_map:
            text, row, col = item[0], item[1], item[2]
            row_span = item[3] if len(item) > 3 else 1
            col_span = item[4] if len(item) > 4 else 1
            button = QPushButton(text)
            button.clicked.connect(lambda checked, t=text: self.on_button_clicked(t))
            button.setProperty("cssClass", "operator")
            buttons_layout.addWidget(button, row, col, row_span, col_span)
            self.calc_buttons.append(button)
        self.main_layout.addWidget(self.buttons_widget)

    def on_button_clicked(self, text):
        if text == "=": self.display.setText("Evaluation coming soon!"); self.new_entry = True; return
        if text == "C": self.display.setText("0"); self.new_entry = True; return
        if text == "DEL":
            if self.display.text() == "0" or self.new_entry: return
            self.display.setText(self.display.text()[:-1] or "0")
            return
        current_text = self.display.text()
        if self.new_entry or current_text == "0": self.display.setText(text)
        else: self.display.setText(current_text + " " + text)
        self.new_entry = False
