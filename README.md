# Creator Media Toolkit

A practical toolkit for planning, scripting, editing, and reviewing videos. Use it for short-form clips, tutorials, explainers, and motion graphics. The guides work with any editor. The templates also work as handoff files for a collaborator or an AI coding assistant.

## Start with one video

1. Copy the [production brief](templates/brief.md) and [shot list](templates/shot-list.csv) into a project folder.
2. Use [writing and packaging](workflows/writing-and-packaging.md) to write the opening, script, title, and cover concept.
3. Use [production and editing](workflows/production-and-editing.md) to build a rough cut and record asset sources.
4. Run the [delivery checklist](workflows/delivery-qa.md) on the exported file.

See the [worked example](examples/desk-lamp.md) for a 30-second tutorial with a shot plan, cover, and review criteria.

## Choose a workflow

| Goal | Start here |
| --- | --- |
| Turn an idea into a script and shot plan | [Writing and packaging](workflows/writing-and-packaging.md) |
| Translate a reference into a new visual direction | [Reference analysis](workflows/reference-analysis.md) |
| Edit footage or produce motion graphics | [Production and editing](workflows/production-and-editing.md) |
| Review captions, audio, and exports | [Delivery QA](workflows/delivery-qa.md) |
| Learn which ideas to repeat | [Review and iterate](workflows/review-and-iterate.md) |
| Compare optional tools by job | [Tool catalog](docs/tools.md) |

The guides and templates require no setup. The optional short-form research script uses Python 3.10+ and the standard library. See [its instructions](tools/shortform-research/README.md).

## Skills and upstream tools

Browse the [skill catalog](catalog/SKILLS.md) or start with the [media kit router](skills/media-kit-router/SKILL.md). The `skills/` directory contains creator-facing instructions for writing, editing, animation, audio, and review.

The catalog covers 126 skills, including editorial and educational formats, research and publishing, animation pipelines, voice production, and visual quality checks. Follow the links in a skill for any tools or supporting material it uses.

For editing recorded footage, start with [professional video editing](skills/professional-video-editing/SKILL.md). For high-energy shorts and retention edits, use [fast-paced retention editing](skills/fast-paced-retention-editing/SKILL.md), the [cut selection guide](skills/intent-driven-cuts/SKILL.md), and the [worked edit](examples/retention-edit.md). The upstream [video editor skills](vendor/video-editor-skills), [editing kit](vendor/herk-edit-kit), and [FFmpeg skill](vendor/ffmpeg-skill) provide additional tool-specific instructions.

Clone the repo and link the bundled skills plus the core and recommended upstream skills with Git and Python 3.10+:

```sh
git clone https://github.com/erickinorganico/creator-media-toolkit.git
cd creator-media-toolkit
python scripts/sync_upstream.py
```

The sync script creates project-local links in `.agents/skills/` and `.claude/skills/`. Use `--only hyperframes tesseract` to select particular tools, `--no-fetch` to link available skills offline, or `--all` to fetch optional sources and additional references.

The 44 submodules under `vendor/` are pinned to the exact upstream commits recorded in Git. To download all pinned submodules at clone time, use `git clone --recurse-submodules --shallow-submodules` with the repo URL. See [the source manifest](manifest/sources.yaml) for groups and licensing notes and [the motion workflow](workflows/hyperframes-tesseract.md) for a practical combination.
