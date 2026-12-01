---
name: public-domain-footage-sourcing
description: "Use to find, verify, download and credit public-domain video clips and images by script (Moving Image Archive, NASA, archive.org, The Met Open Access) for coded videos, and to turn clips into frame sequences."
---

# Public-domain footage and image sourcing, by script

Start with a shot list and verify usage rights for each candidate before editing.

Send a descriptive User-Agent with a contact address on every request. Few requests, slowly. Cache everything on disk.

## Sources that work from a cloud sandbox
### Moving Image Archive (single shots, searchable by description)
- `POST https://www.movingimagearchive.com/api/search` with JSON `{"query": "<shot description in English>"}` → up to 24 clips: `videoUrl` (direct MP4), `thumbnailUrl`, `sourceTitle`, `sourceYear`, `durationSeconds`, `aspectRatio`, `sourceSlug`, `id`. Clip page: `/sources/{sourceSlug}?clip={id}`.
- Describe the **shot**, not the idea: «candle flame burning in the dark», «pendulum clock close up», «crowd walking on a city street 1930s», «seed sprouting time lapse», «ocean wave crashing on rocks».
- Clips are single shots of 2–12 s, mostly 320×240.
- The site states the footage is public-domain archival film but gives no per-clip licence. Write down title and year of the source film for each clip and say in the credits that rights were not independently verified. Prefer films from before 1930 or US-government productions when there is a choice.

### NASA
- Search: `https://images-api.nasa.gov/search?media_type=image|video&q=…`; files of an item: `https://images-api.nasa.gov/asset/{nasa_id}` (pick `~orig.mp4` or `~large.jpg`).
- NASA-authored media is not copyrighted, but **the library also hosts pictures by contractors and partners** (a launch photo by a private company once slipped in). Read `photographer`, `secondary_creator`, `center` and the description; keep only NASA-authored items. No NASA logos, no identifiable astronauts used as endorsement.

### Internet Archive
- Search: `https://archive.org/advancedsearch.php?q=…&fl[]=identifier&fl[]=title&fl[]=year&rows=20&output=json`; files: `https://archive.org/metadata/{id}`; download: `https://archive.org/download/{id}/{file}`.
- Good collections: Prelinger Archives, pre-1930 actualities (e.g. *A Trip Down Market Street*, 1906), US-government films. Check the item's rights statement; «uploaded to archive.org» is not a licence.
- Download the smallest derivative that is big enough (the 512 kb MP4 or the MPEG-2), not the 2 GB original.

### The Met Open Access (paintings, objects; CC0)
- Search: `https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&isPublicDomain=true&limit=N[&medium=Paintings]&q=…` (the old `/v1/search` is retired). Record: `/public/collection/v1/objects/{id}` → check `isPublicDomain` again, use `primaryImageSmall` to review and `primaryImage` for the final.
- Search by what must be **seen** («storm at sea», «man sleeping», «pocket watch»), then filter by title and by looking at the thumbnails.

Avoid by script: Art Institute of Chicago (blocks automated download), Wikimedia Commons API in bulk (HTTP 429). No commercial film clips, no stock with unclear licence, no generated footage.

## Choosing
1. Search two or three phrasings per shot; collect twice what you need.
2. Build one contact sheet of thumbnails with labels and **look at it**. Reject: watermarks, burned-in titles, museum labels or rulers in frame, shots that do not read in three frames, anything that is not literally the thing the words name.
3. For video, also reject clips that open on a fade, that are shorter than the slot at normal speed (unless slow motion suits), or with strong camera shake if they will sit in a strip.
4. Never use the same painting or clip twice in one video.

## From clip to frames
- Extract exactly the frames you need, already cropped and scaled: `ffmpeg -ss T -i clip -frames:v N -vf "fps=30,crop=…,scale=W:H:flags=lanczos" -f rawvideo -pix_fmt rgb24 -`.
- Some files decode garbage when seeking before `-i` (old 15 fps derivatives): put `-ss` after `-i`.
- Start 0.3–0.5 s into the clip; many open with a fade from black. Check the first frames' brightness.
- To stretch a short clip: `setpts=PTS/0.5` style slow-down before `fps=30`, or repeat each source frame twice. To compress a time-lapse: `setpts=PTS/4`.
- 320×240 holds up as a strip (1080×336), a 4:3 band (1080×810), a TV screen or a tile of a grid. Full-bleed only under a pixel grid, old-film or 1-bit treatment (see `video-damage-and-print-textures`).
- Autocontrast (cutoff 1 %) every archive frame before any tint; raise NASA night footage ×1.35 brightness.

## Credits and record keeping
For every asset keep: source, id, title, author, year, page URL, licence basis (CC0 / US-government work / stated public domain), and a rights note if not independently verified. Write them to a credits file delivered with the video, and put a one-line credit on screen at the end («Pinturas: The Met · Video: Prelinger, NASA»). List, in the delivery notes, the clips whose rights rest only on the archive's statement so the owner can decide.