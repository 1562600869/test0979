import uuid
from datetime import datetime, date
from typing import List, Optional

VALID_CATEGORIES = ["蔬菜", "水果", "香草", "花卉", "球根"]
WATERING_CYCLES = {
    "蔬菜": 2,
    "水果": 3,
    "香草": 4,
    "花卉": 3,
    "球根": 5
}


class WaterRecord:
    def __init__(self, date_str: str, amount: int):
        self.date = date_str
        self.amount = amount

    def to_dict(self):
        return {"date": self.date, "amount": self.amount}

    @classmethod
    def from_dict(cls, data):
        return cls(date_str=data["date"], amount=data["amount"])


class HarvestRecord:
    def __init__(self, date_str: str, weight: int, notes: str = ""):
        self.date = date_str
        self.weight = weight
        self.notes = notes

    def to_dict(self):
        return {"date": self.date, "weight": self.weight, "notes": self.notes}

    @classmethod
    def from_dict(cls, data):
        return cls(
            date_str=data["date"],
            weight=data["weight"],
            notes=data.get("notes", "")
        )


class Plant:
    def __init__(
        self,
        name: str,
        category: str,
        plot: str,
        sow_date: str,
        expected_harvest: str,
        plant_id: str = None,
        water_records: List[WaterRecord] = None,
        harvest_records: List[HarvestRecord] = None,
        status: str = "播种",
        failed: bool = False
    ):
        self.id = plant_id or str(uuid.uuid4())[:8]
        self.name = name
        self.category = category
        self.plot = plot
        self.sow_date = sow_date
        self.expected_harvest = expected_harvest
        self.water_records = water_records or []
        self.harvest_records = harvest_records or []
        self.status = status
        self.failed = failed

    def get_watering_cycle(self) -> int:
        return WATERING_CYCLES.get(self.category, 3)

    def get_last_water_date(self) -> Optional[date]:
        if not self.water_records:
            return None
        last_date = max(wr.date for wr in self.water_records)
        return datetime.strptime(last_date, "%Y-%m-%d").date()

    def calculate_status(self) -> str:
        if self.failed:
            return "失败"
        if self.harvest_records:
            return "已收获"
        today = date.today()
        sow_date = datetime.strptime(self.sow_date, "%Y-%m-%d").date()
        expected_harvest = datetime.strptime(self.expected_harvest, "%Y-%m-%d").date()
        if today < sow_date:
            return "待播种"
        if self.water_records:
            return "生长中"
        return "播种"

    def update_status(self):
        self.status = self.calculate_status()

    def needs_watering(self, target_date: date) -> bool:
        last_water = self.get_last_water_date()
        if last_water is None:
            last_water = datetime.strptime(self.sow_date, "%Y-%m-%d").date()
        cycle = self.get_watering_cycle()
        days_since = (target_date - last_water).days
        return days_since >= cycle

    def add_water_record(self, date_str: str, amount: int):
        self.water_records.append(WaterRecord(date_str, amount))
        self.update_status()

    def add_harvest_record(self, date_str: str, weight: int, notes: str = ""):
        self.harvest_records.append(HarvestRecord(date_str, weight, notes))
        self.update_status()

    def mark_failed(self):
        self.failed = True
        self.update_status()

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "plot": self.plot,
            "sow_date": self.sow_date,
            "expected_harvest": self.expected_harvest,
            "water_records": [wr.to_dict() for wr in self.water_records],
            "harvest_records": [hr.to_dict() for hr in self.harvest_records],
            "status": self.status,
            "failed": self.failed
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            category=data["category"],
            plot=data["plot"],
            sow_date=data["sow_date"],
            expected_harvest=data["expected_harvest"],
            plant_id=data["id"],
            water_records=[WaterRecord.from_dict(wr) for wr in data.get("water_records", [])],
            harvest_records=[HarvestRecord.from_dict(hr) for hr in data.get("harvest_records", [])],
            status=data.get("status", "播种"),
            failed=data.get("failed", False)
        )


def validate_category(category: str) -> bool:
    return category in VALID_CATEGORIES


def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False
