# Engine hooks and lessons from three produced episodes

Names below are descriptive. Map them to your engine.

## Camera anchoring

In camera keys, `px,py` is the world point that ends at screen `sx,sy`. By default `sx = px`. To center a different point, give `sx` explicitly (for example `sx: 540` to center horizontally on a 1080 canvas) and `sy` for vertical placement. Detail shots use `sx: 540, sy: 1000` with zoom 1.5-2.

## Set state functions (`episode` file)

- Light on/off, a click time, the time a bank/prop appears, where a plush slides: functions of time.
- To **continue a previous episode's table**, set the light to "on from 0" (value 0) and the bank/prop to "always present" (-1).
- A light that goes out and on several times: write your own `lampOn(t)` and pass it to the table shot (`lit: lampOn(t)`); "light on = 0" keeps it on from the start.

## Hooks that avoid touching the engine

| Hook | Use |
| --- | --- |
| `propsHook(t, on)` | draw episode-specific objects on the table (a jar, another plush) |
| `hideProp(t)` | remove the usual prop |
| `extraCaptions` | captions with no audio (italic), for a silent shout |
| `music_silence` (several spans) and `music_gain` per span | music ducking by span, the ellipsis |
| `resolve_at` | the moment of success |
| `crayon_spans` | when the crayon scenes are active |

## Scenes with no visible characters

- Darkness with eyes, or a different environment (forest) drawn **once** on a cached canvas, with per-frame details (leaves) and busts under a tint filter (sepia).

## Lessons from episode 2 (apply from the first attempt)

1. Use the calculator's values as given, including the base y: it already subtracts the maximum lean. The most leaning character needs y about 1994.
2. A shot that starts on an object and passes to a character may not show a bodyless figure: detail + character shot.
3. For the know-it-all in close-up, nudge x by 5-25 px per shot if a finger/arms move the head box.
4. Crayon must fill the frame: big drawings (beads r about 30 px, products scale 1.6-1.8) and fade outlines that are done.
5. Real cycle: 4 audit passes (332 -> 60 -> 3 -> 0 failures), about 4 min in total.

## Lessons from episode 3

1. Use camera anchoring explicitly (see above).
2. Props hooks for episode-specific objects; extra captions; multi-span music silence.
3. A light that switches repeatedly: custom `lampOn(t)`.
4. Characterless scenes: darkness with eyes; cached environment.
5. Real cycle: 5 audit passes (140 -> 0 -> 76 -> 2 -> 0), about 3 min.
6. Human correction after review: the opening must be **about the topic** and readable muted, with format-meta jokes in the middle or end.
