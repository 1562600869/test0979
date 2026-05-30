import json
import os
from typing import List, Optional
from models import Plant


class GardenStorage:
    def __init__(self, file_path: str = None):
        if file_path:
            self.file_path = file_path
        else:
            home = os.path.expanduser("~")
            self.file_path = os.path.join(home, ".garden_plan.json")

    def _load_data(self) -> dict:
        if not os.path.exists(self.file_path):
            return {"plants": []}
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {"plants": []}

    def _save_data(self, data: dict):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_all_plants(self) -> List[Plant]:
        data = self._load_data()
        return [Plant.from_dict(plant_data) for plant_data in data.get("plants", [])]

    def get_plant_by_id(self, plant_id: str) -> Optional[Plant]:
        plants = self.get_all_plants()
        for plant in plants:
            if plant.id == plant_id:
                return plant
        return None

    def add_plant(self, plant: Plant):
        data = self._load_data()
        data["plants"].append(plant.to_dict())
        self._save_data(data)

    def update_plant(self, plant: Plant):
        data = self._load_data()
        plants = data.get("plants", [])
        for i, p in enumerate(plants):
            if p["id"] == plant.id:
                plants[i] = plant.to_dict()
                break
        self._save_data(data)

    def delete_plant(self, plant_id: str) -> bool:
        data = self._load_data()
        plants = data.get("plants", [])
        original_len = len(plants)
        data["plants"] = [p for p in plants if p["id"] != plant_id]
        if len(data["plants"]) != original_len:
            self._save_data(data)
            return True
        return False
