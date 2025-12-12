import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLineEdit, QFrame, QGraphicsDropShadowEffect, QLabel, QStackedWidget,
    QScrollArea, QComboBox
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, QEvent
from PySide6.QtGui import QColor, QResizeEvent

# --- Alag files se pages import karein ---
from base_page import Page
from arithmetic import ArithmeticPage
from scientific import ScientificCalculatorPage
from calculus import CalculusPage
from m_logic import MLogicPage
from graphical import GraphicalPage
from statistics import StatisticsPage

# --- Theme Management ---
THEMES = {
    "Basic Orange": {
        "background": "#1e1e1e", "text": "#ffffff", "display_bg": "#333333",
        "display_border": "#555555", "button_bg": "#4a4a4a", "button_pressed_bg": "#666666",
        "operator_bg": "#ff9500", "operator_text": "#1e1e1e", "sidebar_bg": "#2c2c2c",
        "sidebar_text": "#ffffff", "history_item_bg": "#2c2c2c"
    },
    "Typewriter": {
        "background": "#5d4037", "text": "#efebe9", "display_bg": "#4e342e",
        "display_border": "#3e2723", "sidebar_bg": "#4e342e", "sidebar_text": "#efebe9",
        "button_grad_start": "#a1887f", "button_grad_end": "#795548",
        "button_pressed_grad_start": "#6d4c41", "button_pressed_grad_end": "#8d6e63",
        "operator_grad_start": "#d32f2f", "operator_grad_end": "#b71c1c",
        "operator_pressed_grad_start": "#b71c1c", "operator_pressed_grad_end": "#d32f2f",
        "operator_text": "#ffffff", "button_border": "#3e2723", "history_item_bg": "#6d4c41"
    },
    "Bubble": {
        "background": "#e0f7fa", "text": "#004d40", "display_bg": "#b2ebf2",
        "display_border": "#80deea", "button_bg": "#ffffff", "button_pressed_bg": "#e0f7fa",
        "operator_bg": "#00acc1", "operator_text": "#ffffff", "sidebar_bg": "#ffffff",
        "sidebar_text": "#004d40", "history_item_bg": "#ffffff"
    },
    "Cotton Candy": {
        "background": "#fce4ec", "text": "#880e4f", "display_bg": "#f8bbd0",
        "display_border": "#f48fb1", "button_bg": "#ffffff", "button_pressed_bg": "#fce4ec",
        "operator_bg": "#90caf9", "operator_text": "#1a237e", "sidebar_bg": "#e3f2fd",
        "sidebar_text": "#880e4f", "history_item_bg": "#f8bbd0"
    }
}

def get_stylesheet(theme_name="Basic Orange"):
    theme = THEMES.get(theme_name, THEMES["Basic Orange"])
    stylesheet = f"""
        QMainWindow, QWidget {{ background-color: {theme['background']}; color: {theme['text']}; font-family: Calibri; }}
        QLineEdit, QComboBox {{ 
            background-color: {theme['display_bg']}; border: 2px solid {theme['display_border']}; 
            border-radius: 5px; padding: 10px; font-size: 24px; font-weight: bold; 
        }}
        QComboBox::drop-down {{ border: none; }}
        QComboBox::down-arrow {{ image: none; }}

        QPushButton {{ background-color: {theme.get('button_bg', '#4a4a4a')}; color: {theme['text']}; border: none; border-radius: 5px; min-height: 50px; font-size: 16px; }}
        QPushButton:pressed {{ background-color: {theme.get('button_pressed_bg', '#666666')}; }}
        QPushButton[cssClass="operator"] {{ background-color: {theme.get('operator_bg', '#ff9500')}; color: {theme.get('operator_text', '#ffffff')}; font-weight: bold; }}
        
        #Sidebar, #ModeSidebar, #SettingsSidebar, #AboutSidebar {{ background-color: {theme['sidebar_bg']}; border-right: 1px solid {theme['display_border']}; }}
        #Sidebar QPushButton, #ModeSidebar QPushButton, #SettingsSidebar QPushButton, #AboutSidebar QPushButton {{ color: {theme['sidebar_text']}; background-color: transparent; text-align: left; padding: 12px 15px; border-radius: 5px; min-height: 40px; }}
        #Sidebar QPushButton:hover, #ModeSidebar QPushButton:hover, #SettingsSidebar QPushButton:hover, #AboutSidebar QPushButton:hover {{ background-color: {theme.get('button_bg', '#4a4a4a')}; }}
        #SidebarTitle, #SettingsTitle, #PageTitle {{ font-size: 18px; font-weight: bold; background-color: transparent; padding: 10px; }}
        #BackButton {{ font-size: 24px; font-weight: bold; border-radius: 20px; max-width: 40px; text-align: center; }}
        #HistoryItem {{ background-color: {theme['history_item_bg']}; border-radius: 5px; padding: 10px; }}
    """
    if theme_name == "Typewriter":
        stylesheet += f"""
            QPushButton[themeStyle="typewriter"] {{
                font-family: "Calibri", sans-serif; font-size: 18px; font-weight: bold; color: {theme['text']};
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {theme['button_grad_start']}, stop:1 {theme['button_grad_end']});
                border: 1px solid {theme['button_border']}; border-radius: 30px; min-width: 60px; max-width: 60px;
            }}
            QPushButton[themeStyle="typewriter"]:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {theme['button_pressed_grad_start']}, stop:1 {theme['button_pressed_grad_end']}); padding-top: 2px;
            }}
            QPushButton[themeStyle="typewriter"][cssClass="operator"] {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {theme['operator_grad_start']}, stop:1 {theme['operator_grad_end']}); color: {theme['operator_text']};
            }}
        """
    return stylesheet

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Multi-Mode Calculator")
        # Removed fixed size, set a default and minimum size
        self.resize(850, 600)
        self.setMinimumSize(400, 550)
        self.history = []
        self.current_theme_name = "Basic Orange"

        self.container = QWidget()
        self.setCentralWidget(self.container)
        
        # Use a layout to make the stacked widget resizable
        container_layout = QHBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 0)

        self.stacked_widget = QStackedWidget()
        container_layout.addWidget(self.stacked_widget)

        self.create_pages()
        self.create_sidebars()

    def create_pages(self):
        self.calculator_page = ArithmeticPage(self)
        self.scientific_page = ScientificCalculatorPage(self)
        self.graphical_page = GraphicalPage(self)
        self.calculus_page = CalculusPage(self)
        self.statistics_page = StatisticsPage(self)
        self.mlogic_page = MLogicPage(self)
        self.history_page = HistoryPage(self)
        self.unit_converter_page = UnitConverterPage(self)
        
        self.stacked_widget.addWidget(self.calculator_page) # 0
        self.stacked_widget.addWidget(self.scientific_page) # 1
        self.stacked_widget.addWidget(self.graphical_page) # 2
        self.stacked_widget.addWidget(self.calculus_page) # 3
        self.stacked_widget.addWidget(self.statistics_page) # 4
        self.stacked_widget.addWidget(self.mlogic_page) # 5
        self.stacked_widget.addWidget(self.history_page) # 6
        self.stacked_widget.addWidget(self.unit_converter_page) # 7
        self.stacked_widget.addWidget(self.create_placeholder_page("Software Information")) # 8
        self.stacked_widget.addWidget(self.create_placeholder_page("Keyboard Shortcuts")) # 9
        self.stacked_widget.addWidget(self.create_placeholder_page("Credits")) # 10

    def create_placeholder_page(self, name):
        page = QWidget(); layout = QVBoxLayout(page)
        label = QLabel(f"{name} Page\n(Coming Soon)"); label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 24px;"); layout.addWidget(label)
        return page

    def create_sidebars(self):
        self.sidebar = self.create_sidebar_frame("Sidebar")
        self.mode_sidebar = self.create_sidebar_frame("ModeSidebar")
        self.settings_sidebar = self.create_sidebar_frame("SettingsSidebar")
        self.about_sidebar = self.create_sidebar_frame("AboutSidebar")

        self.populate_main_sidebar()
        self.populate_mode_sidebar()
        self.populate_settings_sidebar()
        self.populate_about_sidebar()

    def create_sidebar_frame(self, name):
        sidebar = QFrame(self.container); sidebar.setObjectName(name)
        # Use geometry instead of fixed size to allow height resizing
        sidebar.setFixedWidth(250)
        sidebar.setGeometry(-250, 0, 250, self.height())
        sidebar.animation = self.create_animation(sidebar)
        sidebar.setGraphicsEffect(self.create_shadow())
        return sidebar

    def populate_main_sidebar(self):
        layout = QVBoxLayout(self.sidebar); layout.setContentsMargins(5, 5, 5, 10); layout.setSpacing(5); layout.setAlignment(Qt.AlignTop)
        header = QHBoxLayout(); title = QLabel("Menu"); title.setObjectName("SidebarTitle"); header.addWidget(title); header.addStretch(); layout.addLayout(header)
        
        mode_button = QPushButton("Mode"); mode_button.clicked.connect(self.open_mode_sidebar)
        history_button = QPushButton("History"); history_button.clicked.connect(lambda: self.navigate_to(6))
        uc_button = QPushButton("Unit Converter"); uc_button.clicked.connect(lambda: self.navigate_to(7))
        settings_button = QPushButton("Settings"); settings_button.clicked.connect(self.open_settings_sidebar)
        about_button = QPushButton("About"); about_button.clicked.connect(self.open_about_sidebar)
        
        layout.addWidget(mode_button); layout.addWidget(history_button); layout.addWidget(uc_button); layout.addWidget(settings_button)
        layout.addStretch(); layout.addWidget(about_button)

    def populate_mode_sidebar(self):
        layout = QVBoxLayout(self.mode_sidebar); layout.setContentsMargins(5, 5, 5, 10); layout.setSpacing(5); layout.setAlignment(Qt.AlignTop)
        back_button = self.create_back_button(self.close_mode_sidebar); title = QLabel("Mode"); title.setObjectName("SidebarTitle")
        header = QHBoxLayout(); header.addWidget(back_button); header.addWidget(title); header.addStretch(); layout.addLayout(header)
        items = { "Arithmetic": 0, "Scientific": 1, "Graphical": 2, "Calculus": 3, "Statistics": 4, "M Logic": 5 }
        for name, index in items.items():
            button = QPushButton(name); button.clicked.connect(lambda chk, i=index: self.navigate_to(i, self.mode_sidebar)); layout.addWidget(button)

    def populate_settings_sidebar(self):
        layout = QVBoxLayout(self.settings_sidebar); layout.setContentsMargins(5, 5, 5, 10); layout.setSpacing(5); layout.setAlignment(Qt.AlignTop)
        back_button = self.create_back_button(self.close_settings_sidebar); title = QLabel("Settings"); title.setObjectName("SidebarTitle")
        header = QHBoxLayout(); header.addWidget(back_button); header.addWidget(title); header.addStretch(); layout.addLayout(header)
        themes_title = QLabel("Themes"); themes_title.setStyleSheet("padding-left: 15px; font-weight: bold;"); layout.addWidget(themes_title)
        for theme_name in THEMES.keys():
            theme_button = QPushButton(theme_name); theme_button.clicked.connect(lambda chk, n=theme_name: self.change_theme(n)); layout.addWidget(theme_button)
        fonts_title = QLabel("Fonts"); fonts_title.setStyleSheet("padding-left: 15px; font-weight: bold; margin-top: 10px;"); layout.addWidget(fonts_title)
        layout.addWidget(QPushButton("Default (Calibri)"))

    def populate_about_sidebar(self):
        layout = QVBoxLayout(self.about_sidebar); layout.setContentsMargins(5, 5, 5, 10); layout.setSpacing(5); layout.setAlignment(Qt.AlignTop)
        back_button = self.create_back_button(self.close_about_sidebar); title = QLabel("About"); title.setObjectName("SidebarTitle")
        header = QHBoxLayout(); header.addWidget(back_button); header.addWidget(title); header.addStretch(); layout.addLayout(header)
        items = { "Software Information": 8, "Keyboard Shortcuts": 9, "Credits": 10 }
        for name, index in items.items():
            button = QPushButton(name); button.clicked.connect(lambda chk, i=index: self.navigate_to(i, self.about_sidebar)); layout.addWidget(button)

    def create_back_button(self, on_click):
        button = QPushButton("←"); button.setObjectName("BackButton"); button.clicked.connect(on_click); return button

    def open_mode_sidebar(self): self.toggle_main_sidebar(); self.toggle_sidebar(self.mode_sidebar)
    def close_mode_sidebar(self): self.toggle_sidebar(self.mode_sidebar); self.toggle_main_sidebar()
    def open_settings_sidebar(self): self.toggle_main_sidebar(); self.toggle_sidebar(self.settings_sidebar)
    def close_settings_sidebar(self): self.toggle_sidebar(self.settings_sidebar); self.toggle_main_sidebar()
    def open_about_sidebar(self): self.toggle_main_sidebar(); self.toggle_sidebar(self.about_sidebar)
    def close_about_sidebar(self): self.toggle_sidebar(self.about_sidebar); self.toggle_main_sidebar()
    
    def create_animation(self, widget):
        animation = QPropertyAnimation(widget, b"geometry"); animation.setDuration(300); animation.setEasingCurve(QEasingCurve.InOutCubic); return animation
    def create_shadow(self): return QGraphicsDropShadowEffect(blurRadius=25, xOffset=5, yOffset=0, color=QColor(0,0,0,150))
    def toggle_main_sidebar(self): self.toggle_sidebar(self.sidebar)
    def toggle_sidebar(self, sidebar):
        is_hidden = sidebar.pos().x() < 0
        sidebar.animation.setStartValue(sidebar.geometry()); sidebar.animation.setEndValue(QRect(0 if is_hidden else -sidebar.width(), 0, sidebar.width(), sidebar.height())); sidebar.animation.start()
    
    def navigate_to(self, index, sidebar_to_close=None):
        self.stacked_widget.setCurrentIndex(index)
        if sidebar_to_close: self.toggle_sidebar(sidebar_to_close)
        elif self.sidebar.pos().x() == 0: self.toggle_main_sidebar()

    def change_theme(self, theme_name):
        self.current_theme_name = theme_name
        QApplication.instance().setStyleSheet(get_stylesheet(theme_name))
        for i in range(self.stacked_widget.count()):
            page = self.stacked_widget.widget(i)
            theme_style = "typewriter" if theme_name == "Typewriter" else "default"
            if hasattr(page, 'calc_buttons'):
                for button in page.calc_buttons: button.setProperty("themeStyle", theme_style); button.style().unpolish(button); button.style().polish(button)

    def add_to_history(self, expression, result): self.history.append((expression, result)); self.history_page.update_display()
    
    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.MouseButtonPress:
            active_sidebar = None
            for sidebar in [self.sidebar, self.mode_sidebar, self.settings_sidebar, self.about_sidebar]:
                if sidebar.pos().x() == 0: active_sidebar = sidebar; break
            
            if active_sidebar and not active_sidebar.geometry().contains(event.globalPosition().toPoint()):
                self.toggle_sidebar(active_sidebar)
                return True
        return super().eventFilter(watched, event)

    def resizeEvent(self, event: QResizeEvent):
        # Override resize event to update sidebar heights
        super().resizeEvent(event)
        for sidebar in [self.sidebar, self.mode_sidebar, self.settings_sidebar, self.about_sidebar]:
            sidebar.setFixedHeight(self.height())


# --- Other Pages (History, Unit Converter) ---
class HistoryPage(Page):
    def __init__(self, main_window):
        super().__init__(main_window)
        title = QLabel("History"); title.setObjectName("PageTitle"); self.main_layout.addWidget(title)
        self.scroll_area = QScrollArea(); self.scroll_area.setWidgetResizable(True); self.scroll_area.setStyleSheet("background-color: transparent; border: none;")
        self.history_widget = QWidget(); self.history_layout = QVBoxLayout(self.history_widget); self.history_layout.setAlignment(Qt.AlignTop)
        self.scroll_area.setWidget(self.history_widget); self.main_layout.addWidget(self.scroll_area)
        clear_button = QPushButton("Clear History"); clear_button.clicked.connect(self.clear_history); self.main_layout.addWidget(clear_button)
    def update_display(self):
        for i in reversed(range(self.history_layout.count())): self.history_layout.itemAt(i).widget().setParent(None)
        for expression, result in reversed(self.main_window.history):
            item = QFrame(); item.setObjectName("HistoryItem"); item_layout = QVBoxLayout(item)
            expr_label = QLabel(expression); expr_label.setAlignment(Qt.AlignRight); expr_label.setStyleSheet("font-size: 16px;")
            result_label = QLabel(f"= {result}"); result_label.setAlignment(Qt.AlignRight); result_label.setStyleSheet("font-size: 24px; font-weight: bold;")
            item_layout.addWidget(expr_label); item_layout.addWidget(result_label); self.history_layout.addWidget(item)
    def clear_history(self): self.main_window.history.clear(); self.update_display()

class UnitConverterPage(Page):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.units = {"Area": {"Square Metre": 1, "Acre": 4046.86, "Hectare": 10000}, "Length": {"Metre": 1, "Kilometre": 1000, "Mile": 1609.34}, "Temperature": {"Celsius": "c", "Fahrenheit": "f", "Kelvin": "k"}, "Mass": {"Kilogram": 1, "Gram": 0.001, "Pound": 0.453592}, "Data": {"Byte": 1, "Kilobyte": 1024, "Megabyte": 1024**2}, "Speed": {"m/s": 1, "km/h": 0.277778, "mph": 0.44704}, "Time": {"Second": 1, "Minute": 60, "Hour": 3600}}
        self.create_ui()
    def create_ui(self):
        self.category_combo = QComboBox(); self.category_combo.addItems(self.units.keys()); self.category_combo.currentIndexChanged.connect(self.update_unit_combos)
        self.from_unit_combo = QComboBox(); self.to_unit_combo = QComboBox()
        self.input_line = QLineEdit("1"); self.output_line = QLineEdit(); self.output_line.setReadOnly(True)
        self.input_line.textChanged.connect(self.convert); self.from_unit_combo.currentIndexChanged.connect(self.convert); self.to_unit_combo.currentIndexChanged.connect(self.convert)
        self.main_layout.addWidget(self.category_combo)
        h_layout = QHBoxLayout(); h_layout.addWidget(self.from_unit_combo); h_layout.addWidget(self.to_unit_combo); self.main_layout.addLayout(h_layout)
        h_layout2 = QHBoxLayout(); h_layout2.addWidget(self.input_line); h_layout2.addWidget(self.output_line); self.main_layout.addLayout(h_layout2)
        self.update_unit_combos()
    def update_unit_combos(self):
        self.from_unit_combo.clear(); self.to_unit_combo.clear(); category = self.category_combo.currentText()
        self.from_unit_combo.addItems(self.units[category].keys()); self.to_unit_combo.addItems(self.units[category].keys())
    def convert(self):
        try:
            val = float(self.input_line.text()); category = self.category_combo.currentText(); from_unit = self.from_unit_combo.currentText(); to_unit = self.to_unit_combo.currentText()
            if not from_unit or not to_unit: return
            if category == "Temperature":
                if from_unit == to_unit: res = val
                elif from_unit == "Celsius": res = (val * 9/5) + 32 if to_unit == "Fahrenheit" else val + 273.15
                elif from_unit == "Fahrenheit": res = (val - 32) * 5/9 if to_unit == "Celsius" else (val - 32) * 5/9 + 273.15
                else: res = val - 273.15 if to_unit == "Celsius" else (val - 273.15) * 9/5 + 32
            else: res = (val * self.units[category][from_unit]) / self.units[category][to_unit]
            self.output_line.setText(f"{res:.4f}")
        except (ValueError, ZeroDivisionError): self.output_line.setText("")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.change_theme("Basic Orange")
    window.show()
    sys.exit(app.exec())
