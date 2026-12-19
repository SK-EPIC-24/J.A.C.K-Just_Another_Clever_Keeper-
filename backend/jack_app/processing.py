import json
import time
from pathlib import Path
import pandas as pd
from PIL import Image

def process_file(path: Path, file_type: str) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        frame = pd.read_csv(path)
        numeric = frame.select_dtypes(include="number")
        return {"kind": "CSV", "rows": int(len(frame)), "columns": int(len(frame.columns)), "missing_values": int(frame.isna().sum().sum()), "numeric_summary": {column: {"mean": float(values.mean()), "min": float(values.min()), "max": float(values.max())} for column, values in numeric.items()}}
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else [data]
        keys = sorted({key for item in items if isinstance(item, dict) for key in item})
        return {"kind": "JSON", "object_count": len(items), "keys": keys, "nested": any(isinstance(value, (dict, list)) for item in items if isinstance(item, dict) for value in item.values())}
    if suffix in (".txt", ".md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        return {"kind": "TEXT", "characters": len(text), "words": len(text.split()), "lines": len(text.splitlines())}
    if suffix in (".jpg", ".jpeg", ".png"):
        with Image.open(path) as image:
            return {"kind": "IMAGE", "width": image.width, "height": image.height, "format": image.format}
    return {"kind": file_type, "bytes": path.stat().st_size}

def timed_process(path: Path, file_type: str) -> tuple[dict, float]:
    start = time.perf_counter()
    result = process_file(path, file_type)
    return result, round((time.perf_counter() - start) * 1000, 3)
