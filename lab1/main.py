import sys
from pathlib import Path

import PyQt5
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPixmap
from PyQt5.QtWidgets import QApplication, QGridLayout, QLabel, QPushButton, QWidget


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Пейзаж")
        self.setFixedSize(460, 300)
        folder = Path(__file__).resolve().parent
        self.oval = QPixmap(str(folder / "oval.png"))
        self.picture = QPixmap(str(folder / "landscape.png"))
        self.label = QLabel("Пейзаж")
        self.label.setAlignment(Qt.AlignCenter)
        picture = QPushButton("Показать пейзаж")
        picture.clicked.connect(self.show_picture)
        shape = QPushButton("Форма окна")
        shape.clicked.connect(self.change_shape)
        layout = QGridLayout(self)
        layout.setContentsMargins(75, 62, 75, 70)
        layout.addWidget(self.label, 0, 0, 1, 2)
        layout.addWidget(picture, 1, 0)
        layout.addWidget(shape, 1, 1)

    def show_picture(self):
        self.label.setPixmap(self.picture)

    def change_shape(self):
        if self.mask().isEmpty():
            self.setMask(self.oval.mask())
        else:
            self.clearMask()
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.mask().isEmpty():
            painter = QPainter(self)
            painter.drawPixmap(0, 0, self.oval)


if __name__ == "__main__":
    qt_dir = Path(PyQt5.__file__).resolve().parent / "Qt5"
    QApplication.addLibraryPath(str(qt_dir / "plugins"))
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
