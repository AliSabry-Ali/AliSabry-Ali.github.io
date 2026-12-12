"""Moves a piece in the order, and optionally makes it the featured one."""
import glob, json, os, re, sys

body = os.environ.get("BODY", "")
parts = re.split(r'^###\s+', body, flags=re.M)
data = {}
for p in parts:
    if not p.strip():
        continue
    lines = p.splitlines()
    label = lines[0].strip().lower()
    rest = "\n".join(lines[1:]).strip()
    if rest in ("_No response_", "No response"):
        rest = ""
    data[label] = rest

def get(*keys):
    for k in keys:
        for label, v in data.items():
            if label.startswith(k):
                return v
    return ""

action = get("what do you want to do").strip().lower()
want = get("piece title").strip().lower()
pos = get("new position").splitlines()[0].strip() if get("new position") else ""
feature = bool(re.search(r'\[[xX]\]', get("lead the home page")))

if not want:
    sys.exit("No title given.")

files = glob.glob("content/work/*.json")
match = None
for f in files:
    j = json.load(open(f, encoding="utf-8"))
    if j.get("title", "").strip().lower() == want:
        match = (f, j)
        break
if not match:
    for f in files:
        j = json.load(open(f, encoding="utf-8"))
        if want in j.get("title", "").strip().lower():
            match = (f, j)
            break
if not match:
    sys.exit(f'No piece titled "{want}".')

f, j = match
if "hide" in action:
    j["hidden"] = True
elif "back" in action:
    j["hidden"] = False
if pos.isdigit():
    j["order"] = int(pos)
if feature or "featured" in action:
    for g in files:
        k = json.load(open(g, encoding="utf-8"))
        if k.get("featured"):
            k["featured"] = False
            json.dump(k, open(g, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    j["featured"] = True
json.dump(j, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("updated", f, "action", action, "order", j.get("order"), "featured", j.get("featured"), "hidden", j.get("hidden"))
open("/tmp/done.txt", "w", encoding="utf-8").write(j.get("title", ""))
