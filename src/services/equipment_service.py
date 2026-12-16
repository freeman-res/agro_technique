import sqlite3
from src.models.entities import Equipment, MaintenanceRecord, STATUSES

class EquipmentService:
    def __init__(self, db):
        self.db = db

    def equipment(self, search='', status='Все'):
        search = search.strip().casefold()
        return [r for r in self.db.query('SELECT * FROM equipment ORDER BY inventory_number')
                if (status == 'Все' or r['status'] == status)
                and (search in r['inventory_number'].casefold() or search in r['name'].casefold())]

    def save_equipment(self, record_id, number, name, status):
        item = Equipment(number.strip().upper(), name.strip(), status)
        args = (item.inventory_number, item.name, item.status)
        try:
            if record_id:
                _, n = self.db.execute('UPDATE equipment SET inventory_number=?,name=?,status=? WHERE id=?', (*args, record_id))
                if not n:
                    raise ValueError('Техника не найдена.')
                return record_id
            return self.db.execute('INSERT INTO equipment(inventory_number,name,status) VALUES(?,?,?)', args)[0]
        except sqlite3.IntegrityError:
            raise ValueError('Такой инвентарный номер уже существует.') from None

    def delete_equipment(self, record_id):
        if not self.db.execute('DELETE FROM equipment WHERE id=?', (record_id,))[1]:
            raise ValueError('Техника не найдена.')

    def maintenance(self, equipment_id=0):
        sql = '''SELECT m.*, e.name AS equipment_name, e.inventory_number
                 FROM maintenance m JOIN equipment e ON m.equipment_id=e.id'''
        return self.db.query(sql + (' WHERE m.equipment_id=?' if equipment_id else '') + ' ORDER BY m.date DESC,m.id DESC', (equipment_id,) if equipment_id else ())

    def save_maintenance(self, record_id, equipment_id, day, description, cost):
        if not cost.strip().isascii() or not cost.strip().isdecimal() or len(cost.strip()) > 10:
            raise ValueError('Стоимость должна быть целым неотрицательным числом.')
        item = MaintenanceRecord(equipment_id, day.strip(), description.strip(), int(cost))
        args = (item.equipment_id, item.date, item.description, item.cost)
        try:
            if record_id:
                if not self.db.execute('UPDATE maintenance SET equipment_id=?,date=?,description=?,cost=? WHERE id=?', (*args, record_id))[1]:
                    raise ValueError('Запись ТО не найдена.')
                return record_id
            return self.db.execute('INSERT INTO maintenance(equipment_id,date,description,cost) VALUES(?,?,?,?)', args)[0]
        except sqlite3.IntegrityError:
            raise ValueError('Выбранная техника не найдена.') from None

    def delete_maintenance(self, record_id):
        if not self.db.execute('DELETE FROM maintenance WHERE id=?', (record_id,))[1]:
            raise ValueError('Запись ТО не найдена.')

    def analytics(self):
        rows = self.equipment()
        stats = {s: sum(r['status'] == s for r in rows) for s in STATUSES}
        m = self.db.query('SELECT COUNT(*) AS count, COALESCE(SUM(cost),0) AS cost FROM maintenance')[0]
        return {'total': len(rows), 'ready': stats[STATUSES[0]], 'active': stats[STATUSES[1]],
                'repair': stats[STATUSES[2]], 'activePercent': round(100 * stats[STATUSES[1]] / len(rows), 1) if rows else 0,
                'maintenanceCount': m['count'], 'maintenanceCost': m['cost']}
