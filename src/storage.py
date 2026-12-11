import json
import os
import tempfile
from pathlib import Path
from typing import Any

from platformdirs import user_data_path

APP_NAME = "SRMS"
DATA_FILENAME = "students.json"


def get_data_file(base_dir: Path | None = None) -> Path:
    """Return the path to the persistent JSON data file."""
    directory = base_dir if base_dir is not None else user_data_path(APP_NAME, appauthor=False)
    directory.mkdir(parents=True, exist_ok=True)
    return directory / DATA_FILENAME


def load_records(data_file: Path | None = None) -> list[dict[str, Any]]:
    """Load student records from JSON; return an empty list if missing or invalid."""
    path = data_file or get_data_file()
    if not path.exists():
        return []

    try:
        raw = path.read_text(encoding="utf-8")
        if not raw.strip():
            return []
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Failed to read student data from {path}: {exc}") from exc

    if not isinstance(data, list):
        raise RuntimeError(f"Expected a JSON list in {path}")

    return [item for item in data if isinstance(item, dict)]


def save_records(records: list[dict[str, Any]], data_file: Path | None = None) -> None:
    """Atomically write student records to JSON."""
    path = data_file or get_data_file()
    path.parent.mkdir(parents=True, exist_ok=True)

    payload = json.dumps(records, indent=2, ensure_ascii=False)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".students_", suffix=".tmp")
    tmp_path = Path(tmp_name)

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
