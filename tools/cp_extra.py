"""Add the choice of board to the control panel page (after meta.py)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
page = json.loads((ROOT / "controlpanel.json").read_text(encoding="utf-8"))
form = next(b for b in page["blocks"] if b["type"] == "form")
form["fields"] = [f for f in form["fields"] if f["name"] != "board"]
form["fields"].append({"name": "board", "label": "snakesandladders.board_label", "type": "select", "default": "screen",
                       "options": [{"value": v, "label": f"snakesandladders.board_{v}"} for v in ("screen", "own")]})
(ROOT / "controlpanel.json").write_text(json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
for folder in (ROOT / "locale").iterdir():
    f = folder / "snakes_and_ladders.json"
    if not f.exists():
        continue
    w = json.loads(f.read_text(encoding="utf-8"))
    texts = json.loads((folder / "controlpanel.json").read_text(encoding="utf-8"))
    texts["snakesandladders.board_label"] = w["cp_board"]["label"]
    for v in ("screen", "own"):
        texts[f"snakesandladders.board_{v}"] = w["cp_board"][v]
    (folder / "controlpanel.json").write_text(json.dumps(texts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("board field added")
