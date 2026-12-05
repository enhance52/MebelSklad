import sqlite3
from datetime import datetime

def connect():
    db = sqlite3.connect("warehouse.db")
    db.execute("PRAGMA foreign_keys = ON;")
    return db

def create_db():
    db = connect()
    c = db.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS catalog (
            art TEXT PRIMARY KEY,                       
            name TEXT NOT NULL,                         
            price REAL NOT NULL,                        
            total INTEGER NOT NULL,                     
            reserved INTEGER DEFAULT 0                  
        ); 
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS arrivals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,        
            art TEXT NOT NULL,                           
            quantity INTEGER NOT NULL,                   
            arrival_date TEXT NOT NULL,                  
            FOREIGN KEY (art) REFERENCES catalog(art)    
        );
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS storage (            
            cell_id TEXT PRIMARY KEY,                   
            zone TEXT NOT NULL,                         
            row_num INTEGER NOT NULL,                  
            capacity INTEGER NOT NULL,          
            art TEXT,
            FOREIGN KEY (art) REFERENCES catalog(art)
        );
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client TEXT NOT NULL,
            art TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (art) REFERENCES catalog(art)
        );
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS shipments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            shipments_date TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id)
        );
    """)

    c.execute("SELECT COUNT(*) FROM storage")
    if c.fetchone()[0] == 0:
        cells = [
            ('A-1-01', 'Зона А', 1, 50, None),
            ('A-1-02', 'Зона А', 1, 50, None),
            ('B-2-01', 'Зона Б', 2, 100, None)
        ]
        c.executemany("INSERT INTO storage VALUES (?, ?, ?, ?, ?)", cells)

    c.execute("SELECT COUNT(*) FROM catalog")
    if c.fetchone()[0] == 0:
        today = datetime.now().strftime("%Y-%m-%d")
        c.execute("INSERT INTO catalog VALUES ('DIV-01', 'Диван угловой Лофт', 45000.0, 10, 0)")
        c.execute("INSERT INTO catalog VALUES ('STL-02', 'Стол обеденный Дуб', 18500.0, 15, 0)")
        c.execute("INSERT INTO arrivals (art, quantity, arrival_date) VALUES ('DIV-01', 10, ?)", (today,))
        c.execute("INSERT INTO arrivals (art, quantity, arrival_date) VALUES ('STL-02', 15, ?)", (today,))

    db.commit()
    db.close()


if __name__ == "__main__":
    create_db()
    print("База данных warehouse.db успешно создана и заполнена!")

