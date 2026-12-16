import sqlite3
from datetime import date
from PySide6.QtCore import QObject, Property, Signal, Slot

class Controller(QObject):
    dataChanged = Signal()
    messageChanged = Signal()

    def __init__(self, service):
        super().__init__()
        self.service = service
        self._search, self._status, self._equipment_id = '', 'Все', 0
        self._message = ''
        self._error = False
        self._equipment, self._all, self._maintenance, self._stats = [], [], [], {}
        self.refresh()

    def refresh(self):
        rows = self.service.equipment(self._search, self._status)
        all_rows = self.service.equipment()
        maintenance = self.service.maintenance(self._equipment_id)
        stats = self.service.analytics()
        self._equipment = rows
        self._all = [dict(r, label=r['inventory_number'] + ' — ' + r['name']) for r in all_rows]
        self._maintenance, self._stats = maintenance, stats
        self.dataChanged.emit()

    def notify(self, message, error=False):
        self._message, self._error = message, error
        self.messageChanged.emit()

    def run(self, action, message=''):
        try:
            action()
            self.refresh()
            self.notify(message)
            return True
        except ValueError as exc:
            self.notify(str(exc), True)
        except sqlite3.Error as exc:
            self.notify('Ошибка базы данных: ' + str(exc), True)
        return False

    @Property('QVariantList', notify=dataChanged)
    def equipment(self): return self._equipment
    @Property('QVariantList', notify=dataChanged)
    def allEquipment(self): return self._all
    @Property('QVariantList', notify=dataChanged)
    def maintenance(self): return self._maintenance
    @Property('QVariantMap', notify=dataChanged)
    def stats(self): return self._stats
    @Property(str, notify=messageChanged)
    def message(self): return self._message
    @Property(bool, notify=messageChanged)
    def isError(self): return self._error
    @Property(str, constant=True)
    def today(self): return date.today().isoformat()

    @Slot(str, str)
    def filterEquipment(self, search, status):
        self._search, self._status = search, status
        self.run(lambda: None)

    @Slot(int)
    def filterMaintenance(self, equipment_id):
        self._equipment_id = equipment_id
        self.run(lambda: None)

    @Slot(int, str, str, str, result=bool)
    def saveEquipment(self, record_id, number, name, status):
        return self.run(lambda: self.service.save_equipment(record_id, number, name, status), 'Техника сохранена.')

    @Slot(int, result=bool)
    def deleteEquipment(self, record_id):
        def action():
            self.service.delete_equipment(record_id)
            if self._equipment_id == record_id:
                self._equipment_id = 0
        return self.run(action, 'Техника и её записи ТО удалены.')

    @Slot(int, int, str, str, str, result=bool)
    def saveMaintenance(self, record_id, equipment_id, day, description, cost):
        return self.run(lambda: self.service.save_maintenance(record_id, equipment_id, day, description, cost), 'Запись ТО сохранена.')

    @Slot(int, result=bool)
    def deleteMaintenance(self, record_id):
        return self.run(lambda: self.service.delete_maintenance(record_id), 'Запись ТО удалена.')
