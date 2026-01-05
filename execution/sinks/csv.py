import csv
import os
from typing import Dict, Any


CSV_FIELDS = [
    "ts",
    "symbol",
    "action",
    "confidence",
    "threshold",
    "passed_gate",
    "regime",
    "news",
]


def write_csv(out_dir: str, record: Dict[str, Any]) -> None:
    path = os.path.join(out_dir, "signals.csv")
    exists = os.path.exists(path)

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        if not exists:
            writer.writeheader()

        row = {k: record.get(k) for k in CSV_FIELDS}
        writer.writerow(row)
