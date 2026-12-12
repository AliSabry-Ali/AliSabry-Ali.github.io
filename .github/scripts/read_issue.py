"""Turns an issue-form body into fields the workflow can use."""
import os, re, sys, json, unicodedata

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

def first_url(text):
    m = re.search(r'https?://[^\s\)\]<>"]+', text or "")
    return m.group(0) if m else ""

title = get("title").splitlines()[0].strip() if get("title") else ""
section = get("section").strip()
preview = get("preview video", "preview")
poster = get("poster image", "poster")
preview_url = first_url(preview)
poster_url = first_url(poster)

if not title or not preview_url:
    sys.exit("The form is missing a title or a preview video.")

slug = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
slug = re.sub(r'[^a-zA-Z0-9]+', '-', slug).strip('-').lower() or "piece"

ext = ".mp4"
m = re.search(r'\.(mp4|mov|m4v|webm)(\?|$)', preview_url, re.I)
if m:
    ext = "." + m.group(1).lower()

out = {
    "title": title,
    "slug": slug,
    "section": section or "Promos & matchday",
    "position": get("position").splitlines()[0].strip() if get("position") else "",
    "duration": get("length").splitlines()[0].strip() if get("length") else "",
    "summary": get("one line about it").splitlines()[0].strip() if get("one line about it") else "",
    "body": get("longer description").strip(),
    "link": first_url(get("link to the full video")),
    "featured": "true" if re.search(r'\[[xX]\]', get("featured")) else "false",
    "preview_url": preview_url,
    "poster_url": poster_url,
    "preview_ext": ext,
}
json.dump(out, open("/tmp/piece.json", "w", encoding="utf-8"), ensure_ascii=False)
with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
    for k, v in out.items():
        f.write(f"{k}<<EOF\n{v}\nEOF\n")
print(json.dumps({k: v for k, v in out.items() if k not in ("body",)}, indent=2))
