import sys
import os
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget,
    QHBoxLayout, QLabel, QPushButton, QTabWidget
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
from components.raw_data_tab import RawDataTab
from components.total_omzet_tab import TotalOmzetTab
from style.theme import LIGHT_THEME, DARK_THEME

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class DashboardWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dashboard Penjualan Sasa Catering")
        self.setMinimumSize(1200, 800)

        self.is_dark_mode = False
        self.init_ui()

    def init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.main_layout = QVBoxLayout(self.central_widget)

        header_layout = QHBoxLayout()

        left_header_layout = QVBoxLayout()
        left_header_layout.setSpacing(0)
        left_header_layout.setAlignment(Qt.AlignLeft | Qt.AlignTop)

        self.title_label = QLabel("Dashboard Penjualan Sasa Catering")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold;")

        current_hour = datetime.now().hour
        if current_hour < 12:
            greeting = "Selamat Pagi"
        elif current_hour < 15:
            greeting = "Selamat Siang"
        elif current_hour < 18:
            greeting = "Selamat Sore"
        else:
            greeting = "Selamat Malam"
        self.greeting_label = QLabel(f"{greeting}, Bapak Arian")
        self.greeting_label.setStyleSheet("font-size: 14px;")

        left_header_layout.addWidget(self.title_label)
        left_header_layout.addWidget(self.greeting_label)

        header_layout.addLayout(left_header_layout)

        header_layout.addStretch()

        right_header = QVBoxLayout()
        right_header.setAlignment(Qt.AlignRight)

        self.logo_label = QLabel()
        logo_path = resource_path("assets/sasa_catering_logo.png")
        self.logo_label.setPixmap(QPixmap(logo_path).scaled(100, 100, Qt.KeepAspectRatio))
        self.logo_label.setAlignment(Qt.AlignRight)
        right_header.addWidget(self.logo_label)

        self.theme_button = QPushButton("🌙")
        self.theme_button.setFixedSize(30, 30)
        self.theme_button.clicked.connect(self.toggle_theme)
        right_header.addWidget(self.theme_button, alignment=Qt.AlignRight)

        header_layout.addLayout(right_header)
        
        self.switch_layout = QHBoxLayout()
        self.switch_layout.setAlignment(Qt.AlignLeft)

        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)

        self.raw_data_tab = RawDataTab()
        self.total_omzet_tab = TotalOmzetTab(self.raw_data_tab)

        self.raw_data_tab.data_changed.connect(self.total_omzet_tab.refresh_view)

        self.tab_widget.addTab(self.raw_data_tab, "Raw Data")
        self.tab_widget.addTab(self.total_omzet_tab, "Total Omzet")

        self.main_layout.addLayout(header_layout)
        self.main_layout.addLayout(self.switch_layout)
        self.main_layout.addWidget(self.tab_widget)

        self.footer_label = QLabel("© All right reserved Sasa Catering — Created By Kelompok E ComPro 10-01 2025")
        self.footer_label.setAlignment(Qt.AlignCenter)
        self.footer_label.setStyleSheet("font-size: 10px; opacity: 0.5;")
        self.main_layout.addWidget(self.footer_label)

        self.theme_button.setObjectName("themeButton")

        self.setStyleSheet(LIGHT_THEME)

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode

        if self.is_dark_mode:
            self.setStyleSheet(DARK_THEME)
            self.theme_button.setText("☀️")
        else:
            self.setStyleSheet(LIGHT_THEME)
            self.theme_button.setText("🌙")

        self.raw_data_tab.set_theme(self.is_dark_mode)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DashboardWindow()
    window.show()
    sys.exit(app.exec())