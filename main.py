import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from ui.main_window import MainWindow
from ui import theme


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("CutFlow")

    # 시스템 테마와 무관하게 다크 팔레트 고정
    palette = app.palette()
    palette.setColor(QPalette.ColorRole.WindowText,   QColor(theme.TEXT))
    palette.setColor(QPalette.ColorRole.Text,          QColor(theme.TEXT))
    palette.setColor(QPalette.ColorRole.ButtonText,    QColor(theme.TEXT))
    palette.setColor(QPalette.ColorRole.BrightText,    QColor(theme.TEXT_STRONG))
    palette.setColor(QPalette.ColorRole.ToolTipText,   QColor(theme.TEXT_STRONG))
    palette.setColor(QPalette.ColorRole.Window,        QColor(theme.BG))
    palette.setColor(QPalette.ColorRole.Base,          QColor(theme.PANEL_DEEP))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(theme.PANEL))
    palette.setColor(QPalette.ColorRole.Button,          QColor(theme.FIELD))
    palette.setColor(QPalette.ColorRole.Highlight,       QColor(theme.ACCENT))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(theme.ACCENT_TEXT))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(theme.TEXT_DIM))
    palette.setColor(QPalette.ColorRole.ToolTipBase,     QColor(theme.FIELD))
    app.setPalette(palette)

    app.setStyleSheet(theme.GLOBAL_QSS)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
