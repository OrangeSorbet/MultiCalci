import sys
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton
)

# --- Base Page Class ---
class Page(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.installEventFilter(main_window)
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 5, 10, 10)
        self.main_layout.setSpacing(5)
        
        top_bar = QHBoxLayout()
        hamburger_button = QPushButton("☰")
        hamburger_button.setObjectName("HamburgerMenu")
        hamburger_button.setFixedSize(40, 40)
        hamburger_button.clicked.connect(main_window.toggle_main_sidebar)
        
        top_bar.addWidget(hamburger_button)
        top_bar.addStretch()
        self.main_layout.addLayout(top_bar)
