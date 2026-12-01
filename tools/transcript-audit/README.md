# transcript-audit

Stdlib-only helpers for [auditable-local-transcription](../../skills/auditable-local-transcription/SKILL.md): `record` (hash, duration, engine and settings of a run), `chunks` (overlapping chunk plan with offsets) and `audit` (word differences and encoding damage against a reference). Run `python3 transcript_audit.py --help` and `--self-test`. The audit never certifies pronunciation or human review.
