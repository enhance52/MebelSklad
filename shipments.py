from datetime import datetime
from database import connect

def get_active_orders():
    """Возвращает список всех заказов со статусом 'Зарезервирован'."""
    db = connect()
    c = db.cursor()
    c.execute("SELECT id, client, art, quantity FROM orders WHERE status = 'Зарезервирован'")
    rows = c.fetchall()
    db.close()
    return rows

def process_shipment(order_id):
    db = connect()
    c = db.cursor()

    c.execute("SELECT art, quantity, status FROM orders WHERE id = ?", (order_id,))
    order = c.fetchone()
    if not order:
        db.close()
        raise KeyError(f"Заказ №{order_id} не найден!")
    if order[2] != "Зарезервирован":
        db.close()
        raise ValueError(f"Заказ №{order_id} уже имеет статус '{order[2]}'!")

    art, quantity, _ = order
    c.execute("UPDATE catalog SET total = total - ?, reserved = reserved - ? WHERE art = ?", (quantity, quantity, art))
    c.execute("UPDATE storage SET capacity = capacity + ? WHERE art = ?", (quantity, art))
    c.execute("UPDATE orders SET status = 'Отгружен' WHERE id = ?", (order_id,))

    today = datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute("INSERT INTO shipments (order_id, shipments_date) VALUES (?, ?)", (order_id, today))

    db.commit()
    db.close()
    return f"Заказ №{order_id} успешно отгружен ({today}). Остатки списаны."