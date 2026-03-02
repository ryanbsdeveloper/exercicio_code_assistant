import json
import time
from pathlib import Path


def log_event(log_path, role, content):
    log_path = Path(log_path)

    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({
            "ts": int(time.time()),
            "role": role,
            "content": content
        }, ensure_ascii=False) + "\n")

