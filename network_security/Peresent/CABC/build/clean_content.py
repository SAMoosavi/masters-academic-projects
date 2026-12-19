"""Apply the persian-writing editorial pass to string values only, keeping JSON valid."""
import json, sys
sys.path.insert(0, "/home/sam/.config/opencode/skills/persian-writing/scripts")
from persian_cleanup import edit_persian

def walk(o):
    if isinstance(o, str):
        return edit_persian(o)
    if isinstance(o, list):
        return [walk(v) for v in o]
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    return o

p = "build/content.json"
data = json.load(open(p, encoding="utf-8"))
json.dump(walk(data), open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("cleaned")
