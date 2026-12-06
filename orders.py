from database import connect


class InsufficientStockError(Exception):
    pass


def create_order(client, art, quantity):
    if not client or quantity <= 0:
        raise ValueError("Укажите клиента и корректное количество!")

    db = connect()
    c = db.cursor()
    c.execute("SELECT total, reserved FROM catalog WHERE art = ?", (art,))
    item = c.fetchone()

    if not item:
        db.close()
        raise KeyError(f"Товар '{art}' отсутствует в каталоге!")

    free_qty = item[0] - item[1]
    if quantity > free_qty:
        db.close()
        raise InsufficientStockError(f"Недостаточно свободного остатка! Доступно: {free_qty} шт.")

    c.execute("UPDATE catalog SET reserved = reserved + ? WHERE art = ?", (quantity, art))
    c.execute(
        "INSERT INTO orders (client, art, quantity, status) VALUES (?, ?, ?, 'Зарезервирован')",
        (client, art, quantity)
    )
    order_id = c.lastrowid

    db.commit()
    db.close()
    return f"Заказ №{order_id} для '{client}' создан. Зарезервировано {quantity} шт."
