# Operations and delivery

## Inputs and ownership

- Read the continuity notes and what is authorized. Identify the master, its owner, its version and the last receipt.
- Check your own running processes, outputs and real progress before executing anything; an old process ID proves nothing. If another operator works the same layer, keep their ownership and coordinate the handoff.
- Record in the existing manifest: paths, SHA-256 and duration of the approved script, the voice take, the alignment, music, sources, references and the master; resolution, fps and tool versions. A change updates the current entry and its dependents first.
- Do not generate a voice before the script is settled when the brief requires prior review. Do not keep a timeline with the old voice as if it were the current version.
- Before exporting check the format and duration of the real project root. If a stale export is active, reconcile its ID, owner and state; stop only a job that is yours or authorized, by the permitted mechanism. Do not export on top of it or cancel someone else's task.

## Pilot and timing

For an untested technique or a high-risk change, use a short pilot that includes the hard case: a mask, an internal cut, a silence, an effect and its mix. Review entry, middle and exit and consecutive frames. The length depends on the case; no fixed number of rounds.

Reuse proofs whose inputs and recipe are identical. An audio-only adjustment does not require another visual pilot. When a needed human decision is missing, show the concrete result; a valid authorization already received is not requested again.

Give an ETA only from a recent measurement on this machine and recipe. Separate composition, process and pending QA. Report a significant blocker with the last evidence and the next concrete action; never claim progress from a process ID.

## Dependencies and incremental work

| Change | Redo | Keep if still valid |
| --- | --- | --- |
| Music or SFX | Mix and audio remux | Picture by stream copy and the visual QA |
| Voice or retiming | Alignment, captions, anchored cuts, silences and mix; affected picture sections | Sources and scenes that do not depend on the changed clock |
| Format | Composition and layout and render of the new format | Script, voice, music and source selection |
| Localized effect | Affected windows or GOPs or segments, from a base without the defect | The rest and the approved audio |
| Shot or color of a source | That source's sections | Other shots and layers |

An output's fingerprint includes transitive inputs, recipe and tool version/options. The same frame count does not prove a current output. If changes combine, a layer invalidated by one cannot be reusable by another. `tools/invalidation-plan/invalidation_plan.py` calculates it; the contract and real dependencies decide.

Verify what is affected **and the joins**. Cite earlier QA of identical layers. A replaced source needs its framing and color re-examined; do not inherit the treatment of the shot it replaced.

## Delivery

Store in the project record: file, hash, duration and frame count, the editable project, dependencies, sources and credits, changes, and checks with their real coverage. Distinguish **implemented**, **verified** and **approved by the person**. Publishing requires its own authorization and the identity of the destination; an installed skill grants neither.

Export checklist: a real MP4, an editable project with dependencies, version and hash, sources and credits, coverage of review. Check text, faces, cuts, black frames, sync and the final mix, plus metadata and decode. Do not promise emotional quality or fixed deadlines because technical checks passed.
