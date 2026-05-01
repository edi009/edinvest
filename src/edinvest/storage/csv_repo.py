import csv
import os
from pathlib import Path


class CsvRepo:
    fieldnames: list[str] = []

    def __init__(self, path: Path) -> None:
        self.path = path

    def _ensure_file(self) -> None:
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.fieldnames)
                writer.writeheader()

    def read_all(self) -> list[dict]:
        self._ensure_file()
        with open(self.path, "r", newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def write_all(self, rows: list[dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        try:
            with open(tmp, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            os.replace(tmp, self.path)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise

    def _upsert(self, row: dict, keys: str | list[str]) -> None:
        key_list = [keys] if isinstance(keys, str) else list(keys)
        rows = self.read_all()
        for i, r in enumerate(rows):
            if all(r[k] == row[k] for k in key_list):
                rows[i] = row
                break
        else:
            rows.append(row)
        self.write_all(rows)
