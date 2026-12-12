"""Writes content/work/<slug>.json from the issue form plus the generated media."""
import os, json, glob, subprocess, sys

def out(key):
    return os.environ.get(key.upper().replace("-", "_"), "")

fields = json.load(open("/tmp/piece.json", encoding="utf-8"))
slug = fields["slug"]
preview = f"{slug}-preview.mp4"
poster = f"{slug}-poster.jpg"

probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height", "-of", "csv=p=0",
                        f"media/{preview}"], capture_output=True, text=True).stdout.strip()
try:
    w, h = [int(x) for x in probe.split(",")[:2]]
    aspect = round(w / h, 4)
except Exception:
    aspect = 1.7778

order = 10
for f in glob.glob("content/work/*.json"):
    try:
        order = max(order, int(json.load(open(f, encoding="utf-8")).get("order", 0)) + 1)
    except Exception:
        pass
wanted = str(fields.get("position") or "").strip()
if wanted.isdigit():
    order = int(wanted)

piece = {
    "slug": slug,
    "title": fields["title"],
    "client": "",
    "category": fields["section"],
    "featured": fields["featured"] == "true",
    "order": order,
    "duration": fields["duration"],
    "format": ("16:9" if aspect > 1.2 else "9:16" if aspect < 0.9 else "1:1"),
    "aspect": str(aspect),
    "summary": fields["summary"],
    "body": fields["body"] or fields["summary"],
    "video": fields["link"],
    "poster": poster,
    "preview": preview,
    "position": "50% 50%",
}
if not piece["featured"]:
    pass
os.makedirs("content/work", exist_ok=True)
path = f"content/work/{slug}.json"
json.dump(piece, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("wrote", path)
print(json.dumps(piece, indent=2, ensure_ascii=False))
