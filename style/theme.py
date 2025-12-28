LIGHT_THEME = """
QMainWindow {
    background: #ffffff;
}

QLabel {
    color: #000000;
}

QGroupBox {
    background: #ffffff;
    border: 1px solid #dddddd;
    border-radius: 14px;
}

QGroupBox QLabel {
    color: #000000;
}

QLineEdit, QDateEdit {
    background: #ffffff;
    color: #000000;
    border: 1px solid #cccccc;
    padding: 6px;
    border-radius: 6px;
}

QPushButton {
    background: #eaeaea;
    color: #000000;
    border-radius: 6px;
    padding: 6px;
}

QPushButton:hover {
    background: #dcdcdc;
}

QPushButton#themeButton {
    background: #ffffff;
    border: 1px solid #cccccc;
}

QTabWidget::pane {
    border: 1px solid #e0e0e0;
    background: #f5f5f5;
    border-radius: 8px;
}

QTabBar::tab {
    background: #cfcfcf;
    color: #000;
    padding: 8px 18px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 3px;
}

QTabBar::tab:selected {
    background: #f5f5f5;
    font-weight: bold;
}

QTabBar::tab:hover {
    background: #eaeaea;
}

QTableWidget {
    background: #ffffff;
    color: #000000;
    gridline-color: #d0d0d0;
    border-radius: 8px;
}

QTableWidget::item {
    background: #ffffff;
}

QTableWidget::item:selected {
    background: #dbeafe;
}

QHeaderView::section {
    background: #eaeaea;
    color: #000;
    font-weight: bold;
    padding: 6px;
}

QTableCornerButton::section {
    background: #eaeaea;
}

QComboBox {
    background: #ffffff;
    color: #000000;
    border: 1px solid #cccccc;
    border-radius: 6px;
    padding: 6px 10px;
}

QComboBox:hover {
    border: 1px solid #999999;
}

QComboBox:focus {
    border: 1px solid #3791eb;
}

QComboBox QAbstractItemView {
    background: #ffffff;
    color: #000000;
    selection-background-color: #ececec;
    selection-color: #000000;
    border: 1px solid #cccccc;
}

QDialog {
    background: #ffffff;
    border-radius: 10px;
}

QDialog QLabel {
    color: #000000;
    font-size: 12px;
}

QSpinBox {
    background: #ffffff;
    color: #000;
}

QDialog QLineEdit {
    background: #ffffff;
    color: #000000;
    border: 1px solid #cccccc;
    border-radius: 6px;
    padding: 6px;
}

QDialog QPushButton {
    padding: 6px 14px;
    border-radius: 6px;
}

QDialog QPushButton:hover {
    background: #f0f0f0;
}

QMessageBox {
    background: #ffffff;
}

QMessageBox QLabel {
    color: #000000;
}
"""

DARK_THEME = """
QMainWindow {
    background: #000000;
}

QLabel {
    color: #ffffff;
}

QGroupBox {
    background: #121212;
    border: 1px solid #333333;
    border-radius: 14px;
}

QGroupBox QLabel {
    color: #ffffff;
}

QLineEdit, QDateEdit {
    background: #000000;
    color: #ffffff;
    border: 1px solid #555555;
    padding: 6px;
    border-radius: 6px;
}

QPushButton {
    background: #2b2b2b;
    color: #ffffff;
    border-radius: 6px;
    padding: 6px;
}

QPushButton:hover {
    background: #3a3a3a;
}

QPushButton#themeButton {
    background: #2e2e2e;
    border: 1px solid #444;
}

QTabWidget::pane {
    border: 1px solid #1e1e1e;
    background: #1e1e1e;
    border-radius: 8px;
}

QTabBar::tab {
    background: #171717;
    color: #ffffff;
    padding: 8px 18px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 3px;
}

QTabBar::tab:selected {
    background: #1e1e1e;
    font-weight: bold;
}

QTabBar::tab:hover {
    background: #2e2e2e;
}

QTableWidget {
    background: #000000;
    color: #ffffff;
    gridline-color: #444444;
    border-radius: 8px;
}

QTableWidget::item {
    background: #000000;
}

QTableWidget::item:selected {
    background: #333333;
}

QHeaderView::section {
    background: #2b2b2b;
    color: #ffffff;
    font-weight: bold;
    padding: 6px;
}

QTableCornerButton::section {
    background: #2b2b2b;
}

QComboBox {
    background: #1e1e1e;
    color: #ffffff;
    border: 1px solid #444444;
    border-radius: 6px;
    padding: 6px 10px;
}

QComboBox:hover {
    border: 1px solid #666666;
}

QComboBox:focus {
    border: 1px solid #3791eb;
}

QComboBox QAbstractItemView {
    background: #1e1e1e;
    color: #ffffff;
    selection-background-color: #3791eb;
    selection-color: #ffffff;
    border: 1px solid #444444;
}

QDialog {
    background: #1e1e1e;
    border-radius: 10px;
}

QDialog QLabel {
    color: #ffffff;
    font-size: 12px;
}

QSpinBox {
    background: #2a2a2a;
    color: #ffffff;
}

QDialog QLineEdit {
    background: #2a2a2a;
    color: #ffffff;
    border: 1px solid #555;
    border-radius: 6px;
    padding: 6px;
}

QDialog QPushButton {
    padding: 6px 14px;
    border-radius: 6px;
}

QDialog QPushButton:hover {
    background: #3a3a3a;
}

QMessageBox {
    background: #1e1e1e;
}

QMessageBox QLabel {
    color: #ffffff;
}
"""