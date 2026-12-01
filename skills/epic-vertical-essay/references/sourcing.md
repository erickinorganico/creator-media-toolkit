# Sourcing real material (no generated images)

## Paintings and busts: Wikimedia Commons (public domain)
Use the API (fast and not blocked). Send a generic User-Agent, never a personal email:

```bash
curl -s -A "essay-video-bot/1.0" "https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrsearch=Seneca%20bust&gsrlimit=10&prop=imageinfo&iiprop=url|size"
```
- Download the original `url` to `assets/paintings/<name>.jpg` or `assets/busts/`.
- For statues pick the photo with a **dark, plain background**: it cuts itself with `cutout_dark_bg.py`. Photos with railings or light backgrounds give dirty edges.
- Paintings that worked for "human greatness / brevity": a wanderer above a sea of clouds, a vanitas with a skull (crop out the hourglass), the creation of Adam, the school of Athens, liberty leading the people, a journey-of-life old-age scene, a desolation scene, an isle of the dead, a philosopher in meditation.

## Real video from public links
- Download with a link-based tool (yt-dlp or your app's equivalent) into `assets/real/<name>.mp4`. Many "no copyright" links fail: try 2-3 per search.
- Stock sites with anti-bot protection (Pexels, Pixabay, Videvo) block automated downloads: do not insist.
- **Always look at a contact sheet** (`ffmpeg -vf fps=0.25,scale=180:320,tile=8x4`) before using anything: hopecore compilations carry text and subtitles; many "free" clips carry a banner in the middle ("You can download this video..."): discard; small "SUBSCRIBED" marks can be avoided by framing.
- Sources that worked: NASA launch archive (with cinema black bars; detect them with `cropdetect`), 4K mountain footage, couple's hands on a beach in slow motion (licence per author: confirm), a 1080p "happy people" compilation with many moments.
- Note every source and licence for the video description.

## Music and effects
- Music generator: 30 s, bpm about 120, intensity 4. Measure the RMS envelope every 0.25 s and pick the seconds of its hits and drops for each section.
- Effects: low rumble (`cut_hit/rumble`), fast whoosh/whip, reverse swell/cymbal, sub hit, riser/tension, deep impact, big whoosh, blast impact, long sub drop. A procedural effects renderer or recorded samples both work.
