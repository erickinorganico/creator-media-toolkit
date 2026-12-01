---
name: internet-archive-footage
description: Search and download free archive material from the Internet Archive (archive.org) for videos: old Prelinger films (period b-roll, 16/35 mm film), 78 rpm records and concert recordings. Use this when a video, reel, faceless documentary or ad needs period b-roll, a vintage/nostalgic look, old music or archival sound, or when someone asks for "archive footage", "old footage", "free stock".
---

# Internet Archive Footage

The Internet Archive has a public API with no API key. Three collections are useful for editing:

| Collection | id | What it holds | Typical use |
|---|---|---|---|
| Prelinger Archives | `prelinger` | 11k+ educational, industrial and advertising films (1903–1980s) | period b-roll, "artistic tech ad" look, documentaries |
| Great 78 Project | `georgeblood` (+ `78rpm`) | ~180k digitized 78 rpm records | music with vintage texture, crackle |
| Live Music Archive | `etree` | 300k+ live concerts | ambience, live music (only bands that allow it) |

## 1 · Search

```bash
python3 "<skill-dir>/scripts/ia_search.py" "factory workers" --collection prelinger --rows 20
python3 "<skill-dir>/scripts/ia_search.py" "tango" --collection georgeblood --mediatype audio
```
Direct equivalent:
`https://archive.org/advancedsearch.php?q=collection:prelinger AND (factory)&fl[]=identifier&fl[]=title&fl[]=year&fl[]=licenseurl&rows=20&output=json`

## 2 · List an item's files and download

```bash
python3 "<skill-dir>/scripts/ia_search.py" --files <identifier>          # lists files (format, size)
curl -L -o clip.mp4 "https://archive.org/download/<identifier>/<file>"
```
Prefer the `.mp4` (h.264) or `.ogv` derivatives for video; `.mp3`/`.flac` for audio. To cut only the useful fragment without downloading everything: `ffmpeg -ss 00:01:20 -i "https://archive.org/download/<id>/<file>.mp4" -t 8 -c copy clip.mp4`.

## 3 · Use it in the cut

- Check the frames before using them: `ffmpeg -i clip.mp4 -vf "fps=1/2,scale=320:-1,tile=5x2" -frames:v 1 hoja.png` and look at the sheet.
- Old 4:3 film → for 9:16, crop with intent (subject centered) or place it over a grainy background; never stretch.
- 78 rpm music: normalize (`loudnorm=I=-14`) and keep some crackle; it is part of the look.

## 4 · Licenses (mandatory before publishing)

- Read the `licenseurl` / `rights` of each item (`https://archive.org/metadata/<id>`). Prelinger is usually public domain or CC; many items say so explicitly.
- Great 78: recording rights vary by country and year. For client ads, use only items with a clear license or verified public domain.
- Live Music Archive: non-commercial use only in most cases; do not use in paid ads.
- Record in the video's job folder (`expediente`): identifier, URL, license, minute used.
