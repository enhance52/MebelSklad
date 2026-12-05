from database import connect

def get_all_reports():
    db = connect()
    c = db.cursor()

    # 1. Товарные остатки
    c.execute("""
        SELECT cat.art, cat.name, cat.total, cat.reserved, st.cell_id 
        FROM catalog cat 
        LEFT JOIN storage st ON cat.art = st.art
    """)
    lines = ["=== 1. ТОВАРНЫЕ ОСТАТКИ ==="]
    for art, name, total, res, cell in c.fetchall():
        lines.append(f"[{art}] {name} | Всего: {total} | Резерв: {res} | Свободно: {total - res} | Ячейка: {cell or 'Не назначена'}")

    # 2. Обороты по складу (Приход / Расход)
    c.execute("SELECT art, SUM(quantity) FROM arrivals GROUP BY art")
    arrivals_dict = dict(c.fetchall())
    c.execute("SELECT art, SUM(quantity) FROM orders WHERE status = 'Отгружен' GROUP BY art")
    shipped_dict = dict(c.fetchall())

    lines.append("\n=== 2. ОБОРОТЫ ПО СКЛАДУ ===")
    for art in set(list(arrivals_dict.keys()) + list(shipped_dict.keys())):
        inc = arrivals_dict.get(art, 0)
        out = shipped_dict.get(art, 0)
        lines.append(f"Артикул {art}: Приход +{inc} шт. | Расход -{out} шт.")

    # 3. Выполненные поставки
    c.execute("""
        SELECT s.order_id, o.client, o.art, o.quantity, s.shipments_date 
        FROM shipments s 
        JOIN orders o ON s.order_id = o.id
    """)
    lines.append("\n=== 3. ВЫПОЛНЕННЫЕ ПОСТАВКИ ===")
    for oid, client, art, qty, dt in c.fetchall():
        lines.append(f"Заказ №{oid} ({dt}) -> Клиент: {client} | {art} ({qty} шт.)")

    db.close()
    return "\n".join(lines)
