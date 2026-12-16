import sys
import sqlite3
from pathlib import Path
from PySide6.QtCore import QUrl, QTimer, QObject, Property, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from src.storage.database import Database
from src.services.equipment_service import EquipmentService
from src.controllers.controller import Controller

ROOT = Path(__file__).resolve().parent

class StartupError(QObject):
    def __init__(self, message):
        super().__init__()
        self._message = message
    @Property(str, constant=True)
    def message(self): return self._message

def main():
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()
    try:
        backend = Controller(EquipmentService(Database(ROOT / 'data' / 'agro.sqlite3')))
    except (sqlite3.Error, OSError) as exc:
        backend = StartupError('Не удалось открыть хранилище. Проверьте права и целостность data/agro.sqlite3. Данные не удалены.\n' + str(exc))
        engine.rootContext().setContextProperty('startupError', backend)
        engine.load(QUrl.fromLocalFile(str(ROOT / 'qml' / 'Error.qml')))
    else:
        engine.rootContext().setContextProperty('backend', backend)
        engine.load(QUrl.fromLocalFile(str(ROOT / 'qml' / 'Main.qml')))
    if not engine.rootObjects():
        return 1
    if '--smoke' in sys.argv:
        QTimer.singleShot(500, app.quit)
    return app.exec()

if __name__ == '__main__':
    sys.exit(main())
