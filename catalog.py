from datetime import datetime
from database import connect


def add_item(art, name, price, quantity):
    if not art or not name:
        raise ValueError("Артикул и наименование не могут быть пустыми!")
    if quantity <= 0 or price <= 0:
        raise ValueError("Цена и количество должны быть больше нуля!")

    db = connect()
    c = db.cursor()
    c.execute("SELECT total FROM catalog WHERE art = ?", (art,))
    row = c.fetchone()

    if row:
        c.execute("UPDATE catalog SET total = total + ? WHERE art = ?", (quantity, art))
    else:
        c.execute(
            "INSERT INTO catalog (art, name, price, total, reserved) VALUES (?, ?, ?, ?, 0)",
            (art, name, price, quantity)
        )

    today = datetime.now().strftime("%Y-%m-%d")
    c.execute(
        "INSERT INTO arrivals (art, quantity, arrival_date) VALUES (?, ?, ?)",
        (art, quantity, today)
    )

    db.commit()
    db.close()
    return f"Партия '{name}' ({quantity} шт.) успешно принята на склад."
