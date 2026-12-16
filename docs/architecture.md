# Архитектура и функциональные требования

## Распределение ответственности (предлагаемое)

Участник 1 — интеграция, Python-модели, сервис и контроллер; участник 2 — интерфейс QML; участник 3 — хранилище, тесты и аналитические запросы. Укажите реальные ФИО в README перед сдачей.

| ID | Функциональное требование | Ответственный за логику / интерфейс | Связанные данные |
|---|---|---|---|
| FR-01 | Добавить технику с уникальным номером | 1 / 2 | Нет |
| FR-02 | Просмотреть каталог | 1 / 2 | Нет |
| FR-03 | Изменить технику | 1 / 2 | Нет |
| FR-04 | Удалить технику и связанную историю ТО | 1, 3 / 2 | Да |
| FR-05 | Найти машину по номеру или названию | 1 / 2 | Нет |
| FR-06 | Отфильтровать машины по состоянию | 1 / 2 | Нет |
| FR-07 | Зарегистрировать ТО выбранной машины | 1, 3 / 2 | Да |
| FR-08 | Просмотреть историю ТО с именем машины, фильтровать по машине | 1, 3 / 2 | Да |
| FR-09 | Изменить или удалить запись ТО | 1, 3 / 2 | Да |
| FR-10 | Рассчитать сводные показатели техники и ТО | 3, 1 / 2 | Да |
| FR-11 | Сохранить изменения между запусками | 3 | Да |
| FR-12 | Сообщить об ошибке ввода или хранилища | 1, 3 / 2 | Нет |

## Слои

```mermaid
flowchart TD
  Q[QML: страницы и формы] -->|Slot| C[Controller: QObject]
  C --> S[EquipmentService]
  S --> M[Equipment / MaintenanceRecord]
  S --> D[Database]
  D --> B[(SQLite)]
  C -->|dataChanged / Property| Q
```

`main.py` создаёт QGuiApplication, QQmlApplicationEngine, Database, EquipmentService и Controller. Контроллер передаётся контексту QML под именем `backend`. QML не обращается к SQLite напрямую. `@Slot` экспортирует методы, `@Property` предоставляет данные, `Signal` сообщает об изменениях.

Пример: форма вызывает `backend.saveEquipment(...)`; контроллер обращается к сервису, модель проверяет поля, SQLite сохраняет данные. Контроллер читает обновлённые списки, вызывает `dataChanged`, QML обновляет ListView и показатели. При ошибке `messageChanged` обновляет сообщение внизу окна.

## Модель данных

```mermaid
erDiagram
    EQUIPMENT ||--o{ MAINTENANCE : has
    EQUIPMENT {
        int id PK
        string inventory_number UK
        string name
        string status
    }
    MAINTENANCE {
        int id PK
        int equipment_id FK
        string date
        string description
        int cost
    }
```

У каждой машины может быть несколько записей ТО. `equipment_id` — внешний ключ. Включено `ON DELETE CASCADE`. Дата в формате ISO (ГГГГ-ММ-ДД), стоимость — целое неотрицательное число, номер уникальный, состояние из фиксированного списка.

## Контракт интерфейса

| Python/QML свойство | Тип | Значение |
|---|---|---|
| `backend.equipment` | QVariantList | Отфильтрованный каталог |
| `backend.allEquipment` | QVariantList | Все машины с label для ComboBox |
| `backend.maintenance` | QVariantList | История ТО, включая имя и номер машины |
| `backend.stats` | QVariantMap | Сводные показатели |
| `backend.message` | str | Результат действия |
| `backend.isError` | bool | Признак ошибки |

Методы: `saveEquipment(id, number, name, status)`, `deleteEquipment(id)`, `filterEquipment(search, status)`, `saveMaintenance(id, equipment_id, date, description, cost)`, `deleteMaintenance(id)`, `filterMaintenance(equipment_id)`. ID 0 означает создание новой записи или отсутствие фильтра (в соответствующем методе).
