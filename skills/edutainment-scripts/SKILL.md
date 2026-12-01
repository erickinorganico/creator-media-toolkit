---
name: edutainment-scripts
description: "Write or rewrite spoken-word educational scripts with personality: choose the voice that has a reason to explain (an opinionated narrator or a scene with characters), register translation from abstract to someone doing something, the data to everyday translation to comic decompression to return cycle, truncated rule of three, asides with a point of view, punchline at the end of the sentence, and an oral-reading pass. Use for narrated or dialogued explainers where rhetoric and rhythm are the problem. For a recurring-cast cartoon use character-led-science-script; for sourced satire use documented-satire-edutainment; for ego-versus-ego scenes use sketch-comedy-scripts."
---

# Edutainment scripts: rhetoric and spoken rhythm

Turn an explanation into a conversation with a point of view: understand a fact and enjoy how it is told. This skill owns **wording, rhetoric and spoken rhythm**. Canon, duration, channel and production belong to the project that calls it. Examples and the operations table: [references/rhetoric-and-examples.md](references/rhetoric-and-examples.md).

## When to use / when not

| Situation | Skill |
| --- | --- |
| One narrator or a pair explaining a topic with jokes, prose that sounds written | this skill |
| Recurring cast, want -> decision -> consequence cartoon | [character-led-science-script](../character-led-science-script/SKILL.md) |
| Satire from verifiable facts (history, institutions) | [documented-satire-edutainment](../documented-satire-edutainment/SKILL.md) |
| Egos and authority in conflict | [sketch-comedy-scripts](../sketch-comedy-scripts/SKILL.md) |
| Hook of any video | [video-hook](../video-hook/SKILL.md) |

## Inputs and tools

The brief (audience, language, length), verified sources for every factual claim, the voice or voices that will say it. No tool is required; if you want a time estimate use `python tools/edu-episode/build_timeline.py dialogue.json --estimate` (labelled estimates, not measurements). Pronunciation and read-aloud QA: [voiceover-pronunciation-qa](../voiceover-pronunciation-qa/SKILL.md).

## Choose who tells it

- **Narrator-explainer:** has judgement, is surprised, takes sides in a contradiction, makes the audience an accomplice. Can translate a historical process into an everyday negotiation, interleave a dramatization or leave an ironic remark. Not a neutral teacher adding jokes at the end of class.
- **Scene with characters:** knowledge passes through their beliefs, interests and arguments. Split the explanation among observation, reply and action; do not add a narrator to impose the old mode. For ensemble comedy add [sketch-comedy-scripts](../sketch-comedy-scripts/SKILL.md).

Keep the register the user chose. Colloquial regional speech, sarcasm, pop references or an adult register can serve a voice and audience; do not make them mandatory and do not strip them for "neutrality". Do not impose childish language on all explainers either.

## Procedure

1. **Fact and contradiction.** State the fact to be understood and find its everyday contradiction: who wins, who loses, what seems obvious and fails, which object makes the strange visible.
2. **Open with that situation** or contradiction. The viewer must know early what is being discussed and what is odd. A new name, a sign or a reference that needs another explanation cannot hold the hook alone.
3. **Translate the register.** Replace nominalizations with someone doing something, and vague terms with objects, quantities or actions. Keep the technical term when useful and make it understandable in the same scene.
4. **The cycle**: **precise fact -> everyday or sensory translation -> comic decompression -> return to the argument**. It can take several lines or one image and one sentence; do not repeat it for every datum.
5. **Put the surprise in the final word or information.** After the punchline: let it react, or cut. Remove the sentence that explains why it was funny.
6. **Close** with a consequence, a callback or an ironic look that cashes something presented earlier. The mirror with the present suits history; do not impose bitterness, chaos, a moral or a CTA on every topic.
7. **Oral pass.** Read aloud or do an orality pass: written connectors, pronouns with no referent, buried punchlines, manufactured questions, explanations nobody asked for. Alternate an explanation that lets you understand with a short reply that changes its reading; a page of equally short sentences also sounds mechanical.
8. **Truth.** An analogy preserves the relevant mechanism; personification and invented historical dialogue must be recognizable as dramatization. Do not invent a fact to complete a joke. Verify science/history in pertinent sources.

An aside can just reveal a point of view, give complicity or relieve density; it need not change the plot. It must connect to what just happened: if it can be pasted into any explanation unchanged, find a more specific one.

Parentheticals are for interpretation ("without hesitation", "to the audience, claiming the term", "says it like good news"). Do not stack voice adjectives or dictate a smile after every line. Absurdity wins when the speaker is completely serious.

## Montage / rhythm and sound design

Structure scales with the assignment: ten-minute blocks, an opening minute and 150-word exposition alarms from long-format manuals are proposals for that format, not universal clocks. In a short, go directly into the situation and check there is time left to understand it. For narration mark pauses by what the viewer expects to see, give a punchline a beat before any music or effect, and do not duplicate the same info in voice, caption, sign and effect.

## Review criteria

| Check | Pass when |
| --- | --- |
| Hook | Says what is discussed and what is odd without prior knowledge |
| Register | Abstractions became people/objects/actions; technical term stays where it helps |
| Punchline position | The surprise is the last word; no explanation follows |
| Asides | Each reveals a point of view tied to the line before |
| Oral | Passes a read-aloud: no pronouns without referent, no buried punchlines |
| Truth | Every fact has a source; analogies and dramatizations are marked |
| Local fix | When asked to correct a passage, show the corrected passage and name the operation that improved it; changing only the outline does not test the writing |

## Proven vs experimental

- **Proven in production:** the data -> translation -> decompression -> return cycle and the oral pass as a review habit in series scripts; evidence-based review (show the corrected passage).
- **Experimental:** every rhetorical operation as a quality guarantee; the numbers of long-format manuals. Comedy quality remains a proposal until read or performed and judged by a human; no count of jokes certifies it.
- **Not verified:** the manual's attributions to specific shows were not checked against the shows.

## Worked example (invented)

Flat: "A week is a conventional unit of seven days that facilitates coordination of activities."
Rewritten: "A week bundles seven days. We give them names so we can agree: 'see you Friday.' Because 'see you when I say' works great for whoever says it. Less so for whoever waits." (Operation: keep definition and function, dramatize the asymmetry of an appointment, close with a short sentence.)
