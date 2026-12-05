from database import connect

class StorageCapacityError(Exception):
    pass

def assign_cell(art, cell_id):
    art = art.strip()
    cell_id = cell_id.strip()

    db = connect()
    c = db.cursor()

    # 1. Проверяем наличие товара в каталоге
    c.execute("SELECT total FROM catalog WHERE art = ?", (art,))
    item = c.fetchone()
    if not item:
        db.close()
        raise KeyError(f"Артикул '{art}' не найден в каталоге!")
    total_qty = item[0]

    # 2. Проверяем существование целевой ячейки
    c.execute("SELECT capacity, art FROM storage WHERE cell_id = ?", (cell_id,))
    cell = c.fetchone()
    if not cell:
        db.close()
        raise KeyError(f"Ячейка '{cell_id}' не существует!")
    cell_capacity, current_cell_art = cell

    # 3. Запрещаем перезаписывать ячейку, занятую другим товаром
    if current_cell_art is not None and current_cell_art != art:
        db.close()
        raise StorageCapacityError(f"Ячейка {cell_id} уже занята товаром {current_cell_art}!")

    # 4. Проверяем, не лежит ли этот товар уже в другой ячейке
    c.execute("SELECT cell_id FROM storage WHERE art = ?", (art,))
    old_cell = c.fetchone()

    if old_cell:
        old_cell_id = old_cell[0]
        if old_cell_id == cell_id:
            db.close()
            return f"Товар {art} уже размещён в ячейке {cell_id}."
        # Если переносим в новую ячейку — проверяем её вместимость и освобождаем старую
        if total_qty > cell_capacity:
            db.close()
            raise StorageCapacityError(f"В ячейке {cell_id} недостаточно места (свободно: {cell_capacity}).")
        c.execute("UPDATE storage SET art = NULL, capacity = capacity + ? WHERE cell_id = ?", (total_qty, old_cell_id))
    else:
        if total_qty > cell_capacity:
            db.close()
            raise StorageCapacityError(f"В ячейке {cell_id} недостаточно места (свободно: {cell_capacity}).")

    # 5. Записываем товар в новую ячейку
    c.execute("UPDATE storage SET art = ?, capacity = capacity - ? WHERE cell_id = ?", (art, total_qty, cell_id))
    db.commit()
    db.close()
    return f"Товар {art} успешно размещён в ячейке {cell_id}."