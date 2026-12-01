# Farm checklists and bridge notes

## Before releasing a batch

- [ ] Look-dev frames of every new or changed scene viewed (exposure, framing, focus, pieces resting, arms).
- [ ] New file name for every corrected scene.
- [ ] Frame list computed from the EDL (odd frames, plus two of handle).
- [ ] Hash receipt says all files match; renders submitted AFTER the receipt.
- [ ] Priority prefixes set; fillers use `w_`.
- [ ] Output folder is new for this version.

## Heartbeat

`farm_status.json` changes every few seconds. If its timestamp is older than a minute the watcher is off: start it. Create an empty `STOP_FARM` file to stop it.

## Moving files between a cloud agent and the render machine

- A commit tool may leave old content in place for a file of the same size when the same staged path is reused. Upload from a fresh folder, read back, compare SHA-256, and let the composer abort if a control file's hash does not match its expected value.
- Limits seen: about 30 MB per file and 50 files per call in one setup; about 100 MB per commit call in another. Use a large-file path for anything bigger.
- A recursive directory listing stops at 2,000 entries: count frames folder by folder.
- `sleep` in a cloud sandbox sometimes returns at once: use `python3 -c "import time; time.sleep(n)"`, at most about 110 s per call; long processes in the background with `nohup`.
- Do not stage a preview while the farm is still writing it (`moov atom not found`): wait for the DONE line in the log.

## Defects and fixes

| Defect | Cause | Fix |
|---|---|---|
| Pink or washed-out image | too many watts at real scale | area lights of 0.1-3 W |
| Everything foggy | volume too dense | density 0.2 or lower |
| Hand clip crosses the arm | hand assembled by hand | use one assembly function for every figure |
| A prop blocks the shot | set not designed per shot | move it back or aside |
| Close-up too high | camera aims too high | aim at face height |
| Macro hard to understand | lens too long or too close | 60 mm and farther away |
| Black frames in the cut | source frame never rendered | pick the nearest rendered frame by number; run `check_frames.py` |

## Optional: a Blender MCP

With a local Blender MCP no farm is needed for short work, but long renders should still run in the background; MCP sessions each have their own scene, so always save.
