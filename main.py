import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTabWidget,
    QLineEdit, QPushButton, QLabel, QTextEdit, QMessageBox
)
from database import create_db
from catalog import add_item
from storage import assign_cell, StorageCapacityError
from orders import create_order, InsufficientStockError
from shipments import process_shipment, get_active_orders
from reports import get_all_reports


class MebelSkladApp(QWidget):
    def __init__(self):
        super().__init__()
        create_db()
        self.setWindowTitle("ИС «МебельСклад» — Учёт мебели на складе")
        self.resize(560, 440)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_catalog_tab(), "1. Приход")
        self.tabs.addTab(self.create_storage_tab(), "2. Ячейки")
        self.tabs.addTab(self.create_orders_tab(), "3. Заказы (Резерв)")
        self.tabs.addTab(self.create_shipments_tab(), "4. Отгрузки")
        self.tabs.addTab(self.create_reports_tab(), "5. Отчётность")

        # Автообновление списка активных заказов при переключении вкладок
        self.tabs.currentChanged.connect(self.on_tab_changed)

        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def on_tab_changed(self, index):
        if index == 3:  # Вкладка "4. Отгрузки"
            self.refresh_active_orders()

    def create_catalog_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.cat_art = QLineEdit(placeholderText="Артикул (например, DIV-01)")
        self.cat_name = QLineEdit(placeholderText="Наименование мебели")
        self.cat_price = QLineEdit(placeholderText="Цена (руб.)")
        self.cat_qty = QLineEdit(placeholderText="Количество (шт.)")
        btn = QPushButton("Оприходовать партию")
        btn.clicked.connect(self.handle_add_item)
        for w in [QLabel("Регистрация новой партии:"), self.cat_art, self.cat_name, self.cat_price, self.cat_qty, btn]:
            layout.addWidget(w)
        tab.setLayout(layout)
        return tab

    def create_storage_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.stor_art = QLineEdit(placeholderText="Артикул товара")
        self.stor_cell = QLineEdit(placeholderText="Код ячейки (A-1-01, A-1-02, B-2-01)")
        btn = QPushButton("Разместить в ячейку")
        btn.clicked.connect(self.handle_assign_cell)
        for w in [QLabel("Адресное размещение:"), self.stor_art, self.stor_cell, btn]:
            layout.addWidget(w)
        tab.setLayout(layout)
        return tab

    def create_orders_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.ord_client = QLineEdit(placeholderText="ФИО покупателя")
        self.ord_art = QLineEdit(placeholderText="Артикул товара")
        self.ord_qty = QLineEdit(placeholderText="Количество для резерва")
        btn = QPushButton("Оформить заказ и зарезервировать")
        btn.clicked.connect(self.handle_create_order)
        for w in [QLabel("Новый заказ покупателя:"), self.ord_client, self.ord_art, self.ord_qty, btn]:
            layout.addWidget(w)
        tab.setLayout(layout)
        return tab

    def create_shipments_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.active_orders_area = QTextEdit()
        self.active_orders_area.setReadOnly(True)
        self.ship_id = QLineEdit(placeholderText="Введите номер заказа (ID) из списка выше")
        btn = QPushButton("Провести отгрузку со склада")
        btn.clicked.connect(self.handle_shipment)

        layout.addWidget(QLabel("Активные заказы, ожидающие отгрузки:"))
        layout.addWidget(self.active_orders_area)
        layout.addWidget(self.ship_id)
        layout.addWidget(btn)
        tab.setLayout(layout)
        self.refresh_active_orders()
        return tab

    def refresh_active_orders(self):
        orders = get_active_orders()
        if not orders:
            self.active_orders_area.setText("Нет активных заказов для отгрузки.")
        else:
            lines = [f"Заказ №{oid} | Клиент: {client} | Товар: {art} ({qty} шт.)" for oid, client, art, qty in orders]
            self.active_orders_area.setText("\n".join(lines))

    def create_reports_tab(self):
        tab = QWidget()
        layout = QVBoxLayout()
        self.report_area = QTextEdit()
        self.report_area.setReadOnly(True)
        btn = QPushButton("Сформировать сводные отчёты")
        btn.clicked.connect(lambda: self.report_area.setText(get_all_reports()))
        layout.addWidget(btn)
        layout.addWidget(self.report_area)
        tab.setLayout(layout)
        return tab

    def handle_add_item(self):
        try:
            msg = add_item(
                self.cat_art.text().strip(),
                self.cat_name.text().strip(),
                float(self.cat_price.text().strip()),
                int(self.cat_qty.text().strip())
            )
            QMessageBox.information(self, "Успех", msg)
            for field in (self.cat_art, self.cat_name, self.cat_price, self.cat_qty):
                field.clear()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка ввода", str(e))

    def handle_assign_cell(self):
        try:
            msg = assign_cell(self.stor_art.text().strip(), self.stor_cell.text().strip())
            QMessageBox.information(self, "Успех", msg)
            self.stor_art.clear()
            self.stor_cell.clear()
        except (KeyError, StorageCapacityError) as e:
            QMessageBox.warning(self, "Ошибка склада", str(e))

    def handle_create_order(self):
        try:
            msg = create_order(
                self.ord_client.text().strip(),
                self.ord_art.text().strip(),
                int(self.ord_qty.text().strip())
            )
            QMessageBox.information(self, "Заказ оформлен", msg)
            for field in (self.ord_client, self.ord_art, self.ord_qty):
                field.clear()
        except (ValueError, KeyError, InsufficientStockError) as e:
            QMessageBox.warning(self, "Ошибка резервирования", str(e))

    def handle_shipment(self):
        try:
            msg = process_shipment(int(self.ship_id.text().strip()))
            QMessageBox.information(self, "Отгружено", msg)
            self.ship_id.clear()
            self.refresh_active_orders()
        except (ValueError, KeyError) as e:
            QMessageBox.critical(self, "Ошибка отгрузки", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MebelSkladApp()
    window.show()
    sys.exit(app.exec_())
