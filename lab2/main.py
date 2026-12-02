import sys
from functools import partial
from pathlib import Path

import PyQt5
from PyQt5.QtCore import QObject, QSignalBlocker, pyqtSignal, pyqtSlot
from PyQt5.QtWidgets import QApplication, QDoubleSpinBox, QFormLayout, QLabel, QWidget


class Converter(QObject):
    converted = pyqtSignal(str, float)
    rates = {"RUB": 1, "USD": 30, "EUR": 32}

    @pyqtSlot(str, float)
    def convert(self, currency, amount):
        rubles = amount * self.rates[currency]
        for code, rate in self.rates.items():
            if code != currency:
                self.converted.emit(code, rubles / rate)


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Конвертер валют")
        self.converter = Converter(self)
        self.converter.converted.connect(self.update_field)
        layout = QFormLayout(self)
        layout.addRow(QLabel("Курс: 1 USD = 30 RUB, 1 EUR = 32 RUB"))
        self.fields = {}
        for code, rate in self.converter.rates.items():
            field = QDoubleSpinBox()
            field.setRange(0, 900000000 / rate)
            field.setDecimals(2)
            field.setKeyboardTracking(False)
            field.valueChanged.connect(partial(self.converter.convert, code))
            self.fields[code] = field
            layout.addRow(code, field)
        self.fields["USD"].setValue(1)

    @pyqtSlot(str, float)
    def update_field(self, code, value):
        field = self.fields[code]
        with QSignalBlocker(field):
            field.setValue(value)


if __name__ == "__main__":
    qt_dir = Path(PyQt5.__file__).resolve().parent / "Qt5"
    QApplication.addLibraryPath(str(qt_dir / "plugins"))
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
