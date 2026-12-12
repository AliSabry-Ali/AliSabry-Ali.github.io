# Ali Sabry — portfolio

A small static site. No framework, no database, no subscription.

```
content/site.json       your name, contact details, about text, CV
content/projects.json   the work: one block per piece
media/<slug>/           poster.jpg + preview.mp4 for that piece
assets/                 css, js, fonts
build.py                turns the above into dist/
dist/                   the finished site (this is what gets published)
```

## Change a line of text

Open `content/site.json`, edit the value, save. Then run:

```
python3 build.py
```

That rewrites `dist/`. Upload `dist/` to the host (or push to GitHub, which rebuilds itself).

## Add a new piece of work

1. Make a folder `media/my-new-piece/`.
2. Put two files in it:
   - `poster.jpg` — one still frame, landscape or portrait, up to 1920px wide.
   - `preview.mp4` — 6–8 seconds, muted, under 1.5 MB. This is what plays on hover.
3. Open `content/projects.json` and add a block at the top:

```json
{
  "slug": "my-new-piece",
  "title": "My New Piece",
  "client": "",
  "category": "Promos & matchday",
  "duration": "0:45",
  "format": "16:9 · 1080p",
  "aspect": "1.7778",
  "summary": "One line under the title.",
  "body": "A short paragraph. Two or three sentences is plenty.",
  "poster": "poster.jpg",
  "preview": "preview.mp4",
  "position": "50% 50%"
}
```

4. Run `python3 build.py`.

`category` is the section it appears under. Use one of the existing ones, or type a new name and a new section appears by itself.

`aspect` is the video's real shape: 16:9 = `1.7778`, 9:16 = `0.5624`, 4:5 = `0.8`, 1:1 = `1`, 5:3 = `1.6667`.

`position` is where the still is cropped, e.g. `50% 40%` moves it up.

## Remove a piece

Delete its block from `content/projects.json`, run `python3 build.py`. The folder in `media/` can stay or go.

## Editing without the command line

If the site is hosted from GitHub, connect it to Pages CMS (pagescms.org, free) once. `.pages.yml` in this folder already tells it where everything is, and from then on you edit titles, text and add pieces in a browser form with no terminal.

## Making previews

With ffmpeg, from a source file:

```
ffmpeg -ss 12 -t 7 -i source.mp4 -an -vf scale=-2:720 -c:v libx264 -crf 30 -movflags +faststart media/<slug>/preview.mp4
ffmpeg -ss 12.4 -i source.mp4 -frames:v 1 -vf scale=1920:-2 -q:v 3 media/<slug>/poster.jpg
```

`-ss 12` is where the preview starts. Pick a moment where something is happening.
