import os
import json
from typing import Any, Dict

def convert_value(value: str) -> Any:
    value = value.strip()                   # Remove leading/trailing whitespace
    if (value.startswith("'") and value.endswith("'")) or (value.startswith('"') and value.endswith('"')):
        return value[1:-1]                  # Remove surrounding quotes
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    lower_val = value.lower()
    if lower_val == 'true':
        return True
    if lower_val == 'false':
        return False
    if lower_val in ('null', 'none'):
        return None
    return value

def ensure_dir(path: str) -> None:                 # Ensure a directory exists, create if it doesn't
    os.makedirs(path, exist_ok=True)

def load_json(filepath: str) -> Dict:               # Load data from JSON file
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (OSError, IOError, json.JSONDecodeError):
        return {}

def save_json(filepath: str, data: Dict) -> None:   # Save data to JSON file
    ensure_dir(os.path.dirname(filepath))
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)