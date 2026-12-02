import sys
from pathlib import Path

import PyQt5
from PyQt5.QtSql import QSqlDatabase, QSqlQueryModel
from PyQt5.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QGridLayout, QInputDialog, QMainWindow,
    QMessageBox, QPushButton, QTableView, QTabWidget, QWidget,
)


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Просмотр базы SQLite")
        self.resize(760, 450)
        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setConnectOptions("QSQLITE_OPEN_READONLY")
        menu = self.menuBar().addMenu("Соединение")
        menu.addAction("Set connection", self.open_database)
        self.disconnect_action = menu.addAction("Close connection", self.disconnect)
        self.query_action = self.menuBar().addAction("SQL-запрос", self.custom_query)
        body = QWidget()
        self.setCentralWidget(body)
        layout = QGridLayout(body)
        self.controls = QWidget()
        buttons = QGridLayout(self.controls)
        self.columns = QComboBox()
        self.columns.addItems(["type", "name", "tbl_name", "rootpage", "sql"])
        self.columns.activated[str].connect(self.show_column)
        buttons.addWidget(self.columns, 0, 1)
        queries = [
            ("Имена объектов", "SELECT name FROM sqlite_master", 1, 0, 0),
            ("Таблицы", "SELECT name, sql FROM sqlite_master WHERE type='table'", 3, 1, 0),
            ("Индексы", "SELECT name, tbl_name FROM sqlite_master WHERE type='index'", 4, 1, 1),
        ]
        for title, sql, tab, row, col in queries:
            button = QPushButton(title)
            button.clicked.connect(lambda checked, t=tab, q=sql: self.run_query(t, q))
            buttons.addWidget(button, row, col)
        layout.addWidget(self.controls, 0, 0)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1, 0)
        self.models = []
        for title in ["Структура", "Имена", "Столбец", "Таблицы", "Индексы"]:
            view = QTableView()
            model = QSqlQueryModel(view)
            view.setModel(model)
            view.horizontalHeader().setStretchLastSection(True)
            self.models.append(model)
            self.tabs.addTab(view, title)
        self.disconnect()

    def open_database(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Открыть базу", str(Path(__file__).resolve().parent),
            "SQLite (*.sqlite *.sqlite3 *.db);;Все файлы (*)"
        )
        if path:
            self.connect_file(path)

    def connect_file(self, path):
        self.disconnect()
        self.db.setDatabaseName(path)
        if not self.db.open():
            QMessageBox.warning(self, "Ошибка подключения", self.db.lastError().text())
            return
        if self.run_query(0, "SELECT * FROM sqlite_master"):
            self.enable_queries(True)
            self.statusBar().showMessage(path)
        else:
            self.disconnect()

    def custom_query(self):
        sql, accepted = QInputDialog.getMultiLineText(
            self, "SQL-запрос", "Запрос на выборку:", "SELECT name FROM sqlite_master"
        )
        if accepted and sql.strip():
            if sql.lstrip().split(None, 1)[0].upper() != "SELECT":
                QMessageBox.warning(self, "SQL-запрос", "Введите запрос SELECT.")
                return
            self.run_query(1, sql)

    def show_column(self, column):
        if self.columns.findText(column) >= 0:
            self.run_query(2, f'SELECT "{column}" FROM sqlite_master')

    def run_query(self, tab, sql):
        model = self.models[tab]
        model.setQuery(sql, self.db)
        if model.lastError().isValid():
            QMessageBox.warning(self, "Ошибка запроса", model.lastError().text())
            return False
        self.tabs.setCurrentIndex(tab)
        return True

    def enable_queries(self, enabled):
        self.query_action.setEnabled(enabled)
        self.controls.setEnabled(enabled)
        self.disconnect_action.setEnabled(enabled)

    def disconnect(self):
        for model in self.models:
            model.clear()
        self.db.close()
        self.columns.setCurrentIndex(-1)
        self.tabs.setCurrentIndex(0)
        self.enable_queries(False)
        self.statusBar().showMessage("База не подключена")


if __name__ == "__main__":
    qt_dir = Path(PyQt5.__file__).resolve().parent / "Qt5"
    QApplication.addLibraryPath(str(qt_dir / "plugins"))
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
