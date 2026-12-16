import sqlite3
from contextlib import contextmanager
from pathlib import Path

SEED = [
    ('Т-001', 'Трактор МТЗ-82', 'В эксплуатации'),
    ('Т-002', 'Трактор Кировец К-742', 'Исправна'),
    ('Т-003', 'Трактор МТЗ-1221', 'На ремонте'),
    ('К-001', 'Комбайн Акрос 585', 'В эксплуатации'),
    ('К-002', 'Комбайн Вектор 410', 'Исправна'),
    ('С-001', 'Сеялка СЗ-3,6', 'Исправна'),
    ('П-001', 'Плуг ПЛН-5-35', 'В эксплуатации'),
    ('О-001', 'Опрыскиватель ОП-2000', 'На ремонте'),
    ('Б-001', 'Борона БДМ-4', 'Исправна'),
    ('Г-001', 'Грузовик КамАЗ', 'В эксплуатации'),
]

class Database:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connection(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        try:
            con.execute('PRAGMA foreign_keys = ON')
            with con:
                yield con
        finally:
            con.close()

    def initialize(self):
        with self.connection() as con:
            con.execute('BEGIN IMMEDIATE')
            con.execute('''CREATE TABLE IF NOT EXISTS equipment (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inventory_number TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Исправна','В эксплуатации','На ремонте'))
            )''')
            con.execute('''CREATE TABLE IF NOT EXISTS maintenance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                equipment_id INTEGER NOT NULL REFERENCES equipment(id) ON DELETE CASCADE,
                date TEXT NOT NULL, description TEXT NOT NULL,
                cost INTEGER NOT NULL CHECK(cost >= 0)
            )''')
            if con.execute('PRAGMA user_version').fetchone()[0] == 0:
                if con.execute('SELECT COUNT(*) FROM equipment').fetchone()[0] == 0:
                    con.executemany('INSERT INTO equipment(inventory_number,name,status) VALUES(?,?,?)', SEED)
                    con.executemany('''INSERT INTO maintenance(equipment_id,date,description,cost)
                        SELECT id, ?, ?, ? FROM equipment WHERE inventory_number = ?''', [
                        ('2026-09-10','Замена масла', 7500,'Т-001'),
                        ('2026-10-12','Диагностика двигателя', 12000,'Т-003'),
                        ('2026-10-20','Плановое ТО', 18000,'К-001'),
                        ('2026-11-08','Замена форсунок', 9000,'О-001')])
                con.execute('PRAGMA user_version = 1')

    def query(self, sql, params=()):
        with self.connection() as con:
            return [dict(row) for row in con.execute(sql, params)]

    def execute(self, sql, params=()):
        with self.connection() as con:
            cursor = con.execute(sql, params)
            return cursor.lastrowid, cursor.rowcount
