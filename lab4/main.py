import sys
from pathlib import Path

import PyQt5
from PyQt5.QtCore import QObject, QTimer, QUrl, QMetaObject, Qt, Q_ARG, Q_RETURN_ARG, pyqtSlot
from PyQt5.QtQml import QQmlApplicationEngine
from PyQt5.QtWidgets import QApplication


class Interface(QObject):
    def __init__(self, filename):
        super().__init__()
        self.canvas = None
        self.filename = str(filename)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.save)

    def start_autosave(self, canvas):
        self.canvas = canvas
        self.timer.start(5000)

    @pyqtSlot()
    def save(self):
        if self.canvas is None or not self.canvas.property("modified"):
            return
        saved = QMetaObject.invokeMethod(
            self.canvas, "save", Qt.DirectConnection,
            Q_RETURN_ARG(bool), Q_ARG(str, self.filename)
        )
        self.canvas.setProperty("modified", not saved)
        self.canvas.setProperty("saveFailed", not saved)


if __name__ == "__main__":
    qt_dir = Path(PyQt5.__file__).resolve().parent / "Qt5"
    QApplication.addLibraryPath(str(qt_dir / "plugins"))
    app = QApplication(sys.argv)
    folder = Path(__file__).resolve().parent
    backend = Interface(folder / "canvas.png")
    engine = QQmlApplicationEngine()
    engine.addImportPath(str(qt_dir / "qml"))
    engine.rootContext().setContextProperty("_backend", backend)
    engine.load(QUrl.fromLocalFile(str(folder / "mainWindow.qml")))
    if not engine.rootObjects():
        sys.exit(1)
    canvas = engine.rootObjects()[0].findChild(QObject, "canvas")
    backend.start_autosave(canvas)
    sys.exit(app.exec_())
