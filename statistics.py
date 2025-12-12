from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt
from base_page import Page

class StatisticsPage(Page):
    def __init__(self, main_window):
        super().__init__(main_window)
        label = QLabel("Statistics Calculator\n(Coming Soon)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 24px;")
        self.main_layout.addWidget(label)
