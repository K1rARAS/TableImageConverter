import sys
import os
from filetools import ftools

# --- БЛОК ПЕРЕХВАТА ОШИБОК ---
f = ftools()
if sys.stdout is None or sys.stderr is None:
    if getattr(sys, "frozen", False):
        base_dir = str(f.logs)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    log_file = open(
        os.path.join(base_dir, "error_log.txt"),
        "w",
        encoding="utf-8"
    )

    if sys.stdout is None:
        sys.stdout = log_file
    if sys.stderr is None:
        sys.stderr = log_file

# --- Импорты Qt ---
import ctypes
import traceback
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QSplashScreen
from PyQt6.QtGui import (
    QIcon,
    QPixmap,
    QPainter,
    QColor,
    QFont,
    QLinearGradient,
)
from PyQt6.QtCore import Qt, QRect, QTimer


def _assets_dir() -> Path:
    """Возвращает путь к папке assets для обычного запуска и собранного exe."""
    if getattr(sys, "frozen", False):
        return Path(
            getattr(sys, "_MEIPASS", Path(sys.executable).parent)
        ) / "assets"

    return Path(__file__).resolve().parent / "assets"


def _create_splash_pixmap() -> QPixmap:
    """Создаёт изображение для заставки без внешних файлов."""
    pixmap = QPixmap(480, 260)

    gradient = QLinearGradient(0, 0, 480, 260)
    gradient.setColorAt(0.0, QColor("#FF7A00"))
    gradient.setColorAt(1.0, QColor("#00002F"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.fillRect(pixmap.rect(), gradient)

    painter.setPen(QColor("#FFFFFF"))
    painter.setFont(QFont("Arial", 23, QFont.Weight.Bold))
    painter.drawText(
        QRect(20, 65, 440, 50),
        Qt.AlignmentFlag.AlignCenter,
        "Table Image Converter",
    )

    painter.setPen(QColor("#E0E0FF"))
    painter.setFont(QFont("Arial", 12))
    painter.drawText(
        QRect(30, 120, 420, 35),
        Qt.AlignmentFlag.AlignCenter,
        "Распознавание таблиц и сохранение в Excel",
    )

    painter.setPen(QColor("#FFB36B"))
    painter.drawText(
        QRect(30, 185, 420, 25),
        Qt.AlignmentFlag.AlignCenter,
        "Подготовка приложения...",
    )

    painter.end()
    return pixmap


if __name__ == "__main__":
    app = None
    splash = None

    try:
        if sys.platform == "win32":
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "TableImageConverter.App.Final.v3"
            )

        app = QApplication(sys.argv)

        icon_path = _assets_dir() / "app.ico"
        app.setWindowIcon(QIcon(str(icon_path)))

        # Показываем заставку до импорта и создания основного окна.
        splash = QSplashScreen(_create_splash_pixmap())
        splash.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint,
            True
        )
        splash.setWindowIcon(QIcon(str(icon_path)))
        splash.setFont(QFont("Arial", 10))
        splash.showMessage(
            "Загрузка компонентов...",
            Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
            QColor("#E0E0FF"),
        )
        splash.show()

        # Даём Qt обработать события, чтобы заставка отрисовалась до загрузки.
        app.processEvents()

        # Импорт отложен намеренно: заставка уже показана, пока загружаются модули.
        try:
            from MainWindow import MainWindow
        except Exception:
            splash.close()
            traceback.print_exc()
            sys.exit(1)

        # Создание окна может занять время — всё это время заставка остаётся на экране.
        win = MainWindow()
        win.show()

        # Обрабатываем отрисовку основного окна и только затем закрываем заставку.
        app.processEvents()
        splash.finish(win)

        if sys.platform == "win32":
            def force_icon():
                try:
                    hwnd = int(win.winId())

                    hicon_small = ctypes.windll.user32.LoadImageW(
                        0, str(icon_path), 1, 16, 16, 0x10
                    )
                    hicon_big = ctypes.windll.user32.LoadImageW(
                        0, str(icon_path), 1, 32, 32, 0x10
                    )

                    ctypes.windll.user32.SendMessageW(
                        hwnd, 0x0080, 1, hicon_small
                    )
                    ctypes.windll.user32.SendMessageW(
                        hwnd, 0x0080, 0, hicon_big
                    )
                except Exception as e:
                    print("❌ Ошибка установки иконки:", e)

            QTimer.singleShot(200, force_icon)

        sys.exit(app.exec())

    except Exception:
        if splash is not None:
            splash.close()

        # Если программа упала во время работы, записываем ошибку в лог.
        traceback.print_exc()
        sys.exit(1)