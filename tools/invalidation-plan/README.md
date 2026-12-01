# invalidation-plan

Deterministic dependency table for [audiovisual-production](../../skills/audiovisual-production/SKILL.md): `python3 invalidation_plan.py music dialogue_cut` lists the layers to redo, those reusable only if their fingerprint is unchanged, and what never to do. Touches no files. `--list`, `--json`, `--self-test`.
