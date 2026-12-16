from dataclasses import dataclass
from datetime import date

STATUSES = ('Исправна', 'В эксплуатации', 'На ремонте')

@dataclass(frozen=True)
class Equipment:
    inventory_number: str
    name: str
    status: str
    id: int | None = None

    def __post_init__(self):
        if not self.inventory_number.strip() or not self.name.strip():
            raise ValueError('Укажите инвентарный номер и название.')
        if self.status not in STATUSES:
            raise ValueError('Недопустимое состояние техники.')

@dataclass(frozen=True)
class MaintenanceRecord:
    equipment_id: int
    date: str
    description: str
    cost: int
    id: int | None = None

    def __post_init__(self):
        if self.equipment_id <= 0:
            raise ValueError('Выберите технику.')
        try:
            if date.fromisoformat(self.date).isoformat() != self.date:
                raise ValueError()
        except ValueError:
            raise ValueError('Дата должна быть в формате ГГГГ-ММ-ДД.') from None
        if not self.description.strip():
            raise ValueError('Укажите вид обслуживания.')
        if not isinstance(self.cost, int) or not 0 <= self.cost <= 1_000_000_000:
            raise ValueError('Стоимость: целое число от 0 до 1 000 000 000 руб.')
