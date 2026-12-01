# Consistent cache and export

A real defect from a code-built history piece: a function that set the background cached an image, and the scenes then painted on top of the cached object. Asking for t = 0.4 after t = 31.27 returned a different frame, with characters and flags from earlier scenes showing through.

## Rules

1. Keep only immutable bases in the cache. The function that delivers each scene's canvas returns a **copy** (`image.copy()`). Do not clear every cache on every frame: that removes the speed benefit without fixing who owns the image.
2. A frame must be a pure function of time. Same `t` gives the same pixels whatever was drawn before (seek test).
3. Run `scripts/render_contract_qa.py` with your own times (it includes the property test, the seek test, the transition extremes and a render-time estimate). It compares RGB hashes of the same instant before and after visiting other instants. A difference blocks the render. A pass proves only those times in that process.
4. Before exporting in parallel, stop creative edits and save hashes of scenes, engine, rig, faces, timeline and mix (the QA report stores `source_sha256` of every `*.py`). If any change during the export, reconcile which segments loaded which version; never mix versions in the concat. A provisional export can stay as background while you relaunch from frozen sources.
5. Then review frames extracted from the MP4 and the ending. The test does not certify acting, aesthetics, contact or sound sync, and it adds no editorial approval.

## Zero-size inputs

Centre samples miss edge errors: a flag with negative height at the start of its animation, and a chair whose interior coordinates inverted when scaled. Test each input parameter at 0, a small positive value, 0.01, 0.1, 0.5, 1 and its overshoot, and include the first frame and the last frame of every transition. A shape with non-positive width or height is not drawn. When scaling an object that has interior details, scale the whole illustration or all its coordinates, not only the canvas. Do not hide the error by replacing the action with a static slide.

## Benchmark note

The render-time estimate is measured on transition frames (two scenes drawn at once) and therefore overestimates. In one piece the estimate was 13.7 minutes against 8.1 minutes real with 3 workers.
