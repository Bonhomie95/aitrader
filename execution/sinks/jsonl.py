import json
import os
from typing import Dict, Any


def write_jsonl(out_dir: str, record: Dict[str, Any]) -> None:
    path = os.path.join(out_dir, "signals.jsonl")
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
