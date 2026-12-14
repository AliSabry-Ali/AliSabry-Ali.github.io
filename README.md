# Ali Sabry — portfolio

A small static site. No framework, no database, no subscription.

```
content/site.json       your name, contact details, about text, CV
content/work/*.json     one file per piece of work
media/                  one poster and one preview per piece
assets/                 css, js, fonts
build.py                turns the above into dist/
dist/                   the finished site (this is what gets published)
```


## Adding work from a browser (no terminal)

Open https://github.com/alisabrywch00-code/alisabrywch00-code.github.io/issues/new?template=piece.yml

Fill the form, drag in a short clip (6-8 seconds, muted, under 20 MB), press **Submit new issue**.
A workflow cuts the preview, makes the poster if you left that box empty, writes the entry and rebuilds the site.
The piece is live in about two minutes and the issue closes itself.

## Change a line of text

Open `content/site.json`, edit the value, save. Then run:

```
python3 build.py
```

That rewrites `dist/`. Upload `dist/` to the host (or push to GitHub, which rebuilds itself).

## Add a new piece of work

The easiest way is the browser form (Pages CMS). If you are editing the files directly:

1. Put two files in `media/`: `my-new-piece-poster.jpg` and `my-new-piece-preview.mp4`
   (poster: one still frame up to 1920px wide; preview: 6–8 seconds, muted, under 1.5 MB).
2. Create `content/work/my-new-piece.json`:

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
  "poster": "my-new-piece-poster.jpg",
  "preview": "my-new-piece-preview.mp4",
  "position": "50% 50%"
}
```

3. Run `python3 build.py`.

`featured: true` puts it in the big slot at the top of the home page. Only one piece should have it.
`order` is its position in the list (1 = first).
`category` is the section it appears under. Use one of the existing ones, or type a new name and a new section appears by itself.

The home page always shows the featured piece plus the next six, so it never grows into a wall no matter how many pieces you add. The full list lives on the work page, and previews only load when a card is on screen.

`aspect` is the video's real shape: 16:9 = `1.7778`, 9:16 = `0.5624`, 4:5 = `0.8`, 1:1 = `1`, 5:3 = `1.6667`.

`position` is where the still is cropped, e.g. `50% 40%` moves it up.

## Remove a piece

Delete its file from `content/work/`, run `python3 build.py`. Its poster and preview in `media/` can stay or go.

## Editing without the command line

If the site is hosted from GitHub, connect it to Pages CMS (pagescms.org, free) once. `.pages.yml` in this folder already tells it where everything is, and from then on you edit titles, text and add pieces in a browser form with no terminal.

## Making previews

With ffmpeg, from a source file:

```
ffmpeg -ss 12 -t 7 -i source.mp4 -an -vf scale=-2:720 -c:v libx264 -crf 30 -movflags +faststart media/<slug>/preview.mp4
ffmpeg -ss 12.4 -i source.mp4 -frames:v 1 -vf scale=1920:-2 -q:v 3 media/<slug>/poster.jpg
```

`-ss 12` is where the preview starts. Pick a moment where something is happening.

## The stats tool at `/al-hamza/`

`al-hamza/index.html` is a standalone broadcast stats-graphic tool (one self-contained HTML file, no external assets). `build.py` copies it into `dist/al-hamza/`, so it publishes at https://alisabry-ali.github.io/al-hamza/. It is not linked from any page.
