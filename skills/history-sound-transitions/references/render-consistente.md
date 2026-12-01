# Consistent cache and export

Technical control added by Codex from a real defect in Madero R1: `set_bg` cached an image and the scenes painted on top of it. Requesting t=0.4 after t=31.27 returned a different frame; characters and flags from earlier scenes appeared.

Keep only immutable bases in the cache. The function that delivers each scene's canvas returns a copy. Do not clear all caches on every frame: that removes the performance advantage without fixing the image's ownership.

Run `scripts/qa_render_contrato.py` (it includes this test) or the old `scripts/qa_seek.py --obra <pieza>/obra --times 0.4,51.3,130.5 --out <pieza>/evidence/QA-SEEK.json` with the piece's own times. It compares RGB pixels of the same instant before/after visiting another one. A difference blocks that render; a PASS only proves those times in that process.

Before exporting in parallel, close creative writing and save hashes of scenes, engine, rig, faces, timeline, and mix. If they change during the export, reconcile which segments loaded which version; do not mix versions in the concat. In Madero the provisional export was kept as background and relaunched from frozen sources.

Then review frames extracted from the MP4 and the ending; this test does not certify acting, aesthetics, contact, or sound sync. It adds no editorial approval or publication permission.

## Zero-size inputs
Madero's central samples did not catch two edge errors: negative height at the start of the flag, and inverted interior coordinates when scaling the chair. Test the input parameter at 0, a small positive value, 0.01, 0.1, 0.5, 1, and its overshoot; include the start, first frame, and end of each transition. A shape with non-positive height/width is not drawn. When scaling an object with interior details, scale the whole illustration or all its coordinates, not only the canvas. Do not hide the error by replacing the action with a slide. Madero evidence: QA-BANDERA-LIMITES.json and QA-SILLA-ESCALAS.json.
