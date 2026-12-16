import sqlite3
import tempfile
import unittest
from pathlib import Path
from src.services.equipment_service import EquipmentService
from src.storage.database import Database

class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'test.sqlite3'
        self.service = EquipmentService(Database(self.path))

    def tearDown(self): self.temp.cleanup()

    def test_seed_and_statistics(self):
        stats = self.service.analytics()
        self.assertEqual(stats, dict(total=10, ready=4, active=4, repair=2, activePercent=40.0, maintenanceCount=4, maintenanceCost=46500))

    def test_equipment_crud_and_persistence(self):
        i = self.service.save_equipment(0, 'т-999', 'Тест', 'Исправна')
        self.assertEqual(self.service.equipment('Т-999')[0]['id'], i)
        self.service.save_equipment(i, 'Т-999', 'Обновлено', 'На ремонте')
        fresh = EquipmentService(Database(self.path))
        self.assertEqual(fresh.equipment('т-999', 'На ремонте')[0]['name'], 'Обновлено')
        fresh.delete_equipment(i)
        self.assertEqual(EquipmentService(Database(self.path)).equipment('Т-999'), [])

    def test_duplicate_and_invalid_equipment(self):
        for number, name, status in [('т-001','Дубль','Исправна'), ('','Имя','Исправна'), ('X','', 'Исправна'), ('X','Тест','Ошибка')]:
            with self.subTest(number=number, name=name, status=status), self.assertRaises(ValueError):
                self.service.save_equipment(0, number, name, status)
        with self.assertRaises(ValueError): self.service.save_equipment(99999, 'X', 'Тест', 'Исправна')

    def test_search_filter(self):
        rows = self.service.equipment('трактор', 'На ремонте')
        self.assertEqual([r['inventory_number'] for r in rows], ['Т-003'])
        self.assertEqual(self.service.equipment('Т-003','Исправна'), [])

    def test_maintenance_crud_and_analytics(self):
        i = self.service.equipment('Т-002')[0]['id']
        r = self.service.save_maintenance(0, i, '2026-12-16', 'ТО', '1000')
        self.assertEqual(self.service.analytics()['maintenanceCost'], 47500)
        self.service.save_maintenance(r, i, '2026-12-17', 'Замена масла', '2500')
        fresh = EquipmentService(Database(self.path))
        self.assertEqual(fresh.maintenance(i)[0]['cost'], 2500)
        self.assertEqual(fresh.analytics()['maintenanceCost'], 49000)
        fresh.delete_maintenance(r)
        self.assertEqual(fresh.maintenance(i), [])
        self.assertEqual(fresh.analytics()['maintenanceCost'], 46500)

    def test_invalid_maintenance(self):
        i = self.service.equipment('Т-002')[0]['id']
        for eid, day, desc, cost in [(i,'2026-02-30','ТО','10'), (i,'2026-12-16','','10'), (i,'2026-12-16','ТО','-5'), (99999,'2026-12-16','ТО','10'), (0,'2026-12-16','ТО','10')]:
            with self.subTest(eid=eid,day=day,desc=desc,cost=cost), self.assertRaises(ValueError):
                self.service.save_maintenance(0,eid,day,desc,cost)
        with self.assertRaises(ValueError): self.service.delete_maintenance(99999)

    def test_cascade(self):
        i = self.service.equipment('Т-001')[0]['id']
        self.assertTrue(self.service.maintenance(i))
        self.service.delete_equipment(i)
        self.assertEqual(self.service.maintenance(i), [])
        self.assertEqual(self.service.analytics()['maintenanceCount'],3)

    def test_no_reseed_after_delete_all(self):
        for row in self.service.equipment(): self.service.delete_equipment(row['id'])
        fresh = EquipmentService(Database(self.path))
        self.assertEqual(fresh.equipment(), [])
        self.assertEqual(fresh.analytics()['activePercent'], 0)

    def test_corrupted_file_not_overwritten(self):
        corrupt = self.path.with_name('bad.sqlite3')
        corrupt.write_bytes(b'not a database')
        with self.assertRaises(sqlite3.DatabaseError): Database(corrupt)
        self.assertEqual(corrupt.read_bytes(), b'not a database')

    def test_missing_delete(self):
        with self.assertRaises(ValueError): self.service.delete_equipment(99999)

if __name__ == '__main__': unittest.main()
