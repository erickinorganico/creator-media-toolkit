# Creator Media Toolkit

**A production playbook for video creators, editors, and small teams.** Combine 126 skills with production templates and optional tools to make cinematic video essays, 3D brickfilms, speculative stories, educational animation, and polished edits from recorded footage.

Build a new format or adapt an existing one to your own topics, characters, assets, visual identity, and editor. Each route below connects creative direction to a shot plan, rough cut, sound pass, and reviewable delivery.

[Choose a production route](#choose-a-production-route) · [Browse the skills](catalog/SKILLS.md) · [Set up tools](#install-only-what-you-need) · [License](#license)

## Render a complete example

Watch the [four animated previews and MP4s](examples/production/README.md), then open the example you want to make. Each includes an English script, timed storyboard, editable source, captions, rendering instructions, and a step-by-step adaptation.

| Format | Runnable project |
| --- | --- |
| Visual essay | [The Empty Curb](examples/production/vertical-essay/README.md) |
| 3D brickfilm | [The Missing Bridge](examples/production/brickfilm/README.md) |
| What-if story | [What If Clocks Stopped?](examples/production/what-if/README.md) |
| Educational cartoon | [A Ramp for the Rover](examples/production/educational-cartoon/README.md) |

## Choose a production route

| Make this | What you can build | Start with these skills |
| --- | --- | --- |
| **Cinematic video essay** | Argue a point in voiceover while archival footage, animated cutouts, and timed typography provide evidence or contrast. Assemble a master with captions, asset credits, and a voice-led mix. | [Vertical documentary essay](skills/vertical-documentary-essay/SKILL.md) → [Cinematic collage](skills/cinema-collage-style/SKILL.md) → [Fast-cut essay editing](skills/reading-edit-fast-cut-style/SKILL.md) |
| **3D brickfilm** | Stage an original comedy, story, or explainer with brick-built characters and sets. Block poses in Blender, cut between cameras, and finish the animation with dialogue, foley, and graphics. | [3D brick animation](skills/lego-3d-animation/SKILL.md) → [Camera](skills/lego-cinematic-camera/SKILL.md) → [Multicamera edit](skills/lego-dynamic-edit/SKILL.md) → [Finishing](skills/lego-cinematic-finishing/SKILL.md) |
| **What-if story in several styles** | Start with one changed condition and follow its consequences. Treat the same premise as a stick-figure comedy, an archival collage, or a 2.5D cartoon while keeping the story beats intact. | [Speculative script](skills/what-if-script/SKILL.md) → [Stick-figure production](skills/stickman-video/SKILL.md), [Historical collage](skills/history-collage-motion/SKILL.md), or [Layered cartoon production](skills/cartoon-studio/SKILL.md) |
| **Character-led educational series** | Make a concept visible through a character's goal, mistake, and discovery. Carry original character rigs, sets, and shot conventions across episodes. | [Science story](skills/character-led-science-script/SKILL.md) → [Episode preparation](skills/edu-episode-prepare/SKILL.md) → [Direction](skills/edu-episode-direct/SKILL.md) → [Production](skills/edu-episode-produce/SKILL.md) |
| **Professional edit or high-energy short** | Turn interviews, demos, or raw footage into a dialogue-led edit. Use reactions, proof inserts, J/L cuts, and changes in visual rhythm to sustain attention and make the payoff clear. | [Professional editing](skills/professional-video-editing/SKILL.md) → [Cut selection](skills/intent-driven-cuts/SKILL.md) → [Retention editing](skills/fast-paced-retention-editing/SKILL.md) → [Audio mix](skills/audio-workflow/SKILL.md) |

### Adapt a route to your own idea

Suppose the premise is **“What if a city lost its streetlights for one night?”**

- **Stick-figure comedy.** Follow two characters with conflicting plans, stage the decisions as readable silhouettes, and use reaction holds to land the jokes.
- **Archival collage.** Use cleared night photography, layered maps, and a voice-led argument about how different people would experience the blackout. Mark any speculative scenes in the script.
- **Educational cartoon.** Give a recurring character a problem to solve in the dark. Use the attempt and its visible consequence to teach a concept such as dark adaptation. Verify the explanation before recording.
- **Brickfilm.** Build a miniature street with individually controlled lights. Block the blackout, reaction, and workaround as separate shots and use the same action across camera angles to keep the cut continuous.

These are production prompts. For a worked example with actual shot timings, see the [30-second tutorial brief](examples/desk-lamp.md) and its [retention edit](examples/retention-edit.md).

## From brief to export

1. **Define the video.** Copy the [production brief](templates/brief.md) and [shot list](templates/shot-list.csv). Specify audience, format, story promise, and the proof or payoff the viewer will see.
2. **Choose the production route.** Follow the table above or use the [media kit router](skills/media-kit-router/SKILL.md). When adapting a reference, use the [reference analysis workflow](workflows/reference-analysis.md) to record what happens on screen and in the mix, then make a storyboard with your own material.
3. **Build a test before the full cut.** Make a few representative frames and a short sequence that includes the hardest action, transition, or layered effect. For code-driven motion, see [HyperFrames, Tesseract, and FFmpeg](workflows/hyperframes-tesseract.md).
4. **Finish and hand off.** Lock picture before final captions and mix, record sources in the [asset credits sheet](templates/asset-credits.csv), and inspect the actual export with the [delivery checklist](workflows/delivery-qa.md). Use the [review and iteration workflow](workflows/review-and-iterate.md) to carry production and performance findings into the next video.

If you work with a coding assistant, open this repo and point it to [AGENTS.md](AGENTS.md), your brief, and the skill for your route. The guides also work directly in a browser. The [local short-form research tool](tools/shortform-research/README.md) analyzes a CSV of dated observations without an API account.

## Install only what you need

Use Git and Python 3.10+ to link skills for your project. This command adds the bundled skills to `.agents/skills/` and `.claude/skills/` and pulls the two selected upstream sources:

```sh
git clone https://github.com/erickinorganico/creator-media-toolkit.git
cd creator-media-toolkit
python scripts/sync_upstream.py --only hyperframes tesseract
```

Use `--no-fetch` to link locally available skills only, omit `--only` for the core and recommended set, or use `--all` for optional dependencies and additional references. The [source manifest](manifest/sources.yaml) lists 44 Git submodules pinned to specific commits, plus reference sources. Install the selected renderer or editor runtime using its upstream documentation. See the [tool catalog](docs/tools.md) for where each tool fits.

## License

The skills, templates, examples, and scripts authored for Creator Media Toolkit are available under the [MIT License](LICENSE). You can use, adapt, and share them, including in commercial projects, subject to the license terms.

Each Git submodule in `vendor/` retains its own upstream license and terms. Check the license in each upstream repository before using or redistributing its code or assets. The license notes in the [source manifest](manifest/sources.yaml) help you find the relevant terms. Media you bring into a project follows its own rights and attribution requirements.

The files named `production-excerpt.mp4` and `production-frames.jpg` are showcase media. The MIT grant for the toolkit does not extend to those files. The runnable examples and their original generated media remain covered by the toolkit license.
