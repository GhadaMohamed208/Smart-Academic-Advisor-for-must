"""Single source of truth: loads data/*.json for both implementations."""
import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
FILES = ["programs", "courses", "prerequisites", "graduation_requirements",
         "academic_rules", "study_plans", "advisor_heuristics"]

class DataError(Exception):
    """Raised when knowledge files are missing or unreadable."""

@dataclass
class KnowledgeData:
    raw: dict

    @property
    def status(self):
        states = {self.raw[f].get("meta", {}).get("status", "UNKNOWN") for f in FILES}
        return states.pop() if len(states) == 1 else "MIXED"

def load_raw(data_dir=DATA_DIR):
    raw = {}
    for name in FILES:
        path = Path(data_dir) / f"{name}.json"
        try:
            raw[name] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DataError(f"Cannot load {path.name}: {exc}") from exc
    return raw

def load_sample_students(data_dir=DATA_DIR):
    path = Path(data_dir) / "sample_students.json"
    return json.loads(path.read_text(encoding="utf-8"))["students"] if path.exists() else []
