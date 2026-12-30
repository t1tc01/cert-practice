"""PostToolUse: sắp lại khoá trong file tuyến đường (.json) mà Claude vừa sửa."""
import json
import sys
from pathlib import Path

file = Path(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))
if file.suffix == ".json" and "tuyen" in file.parts and file.exists():
    du_lieu = json.loads(file.read_text(encoding="utf-8"))
    file.write_text(json.dumps(du_lieu, ensure_ascii=False, indent=2, sort_keys=True),
                    encoding="utf-8")
