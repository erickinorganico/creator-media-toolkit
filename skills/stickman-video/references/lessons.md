# Lessons (from three episodes and one 5:44 episode)

## Voice and credits
- A voiceover was paid twice (about 870 credits instead of 435) because two sessions generated the same line. Since then: a manifest with the script hash and a lock file; one generation requested explicitly (the connector default produced two takes); no "retry".
- Changing 6 lines: splice, do not regenerate (about 1,100 credits instead of about 3,100).
- Provider flows expire ("flow not found", no charge): omit the old identifier and start a new flow.

## Render
- Container restarts killed long renders: blockwise, atomic, resumable.
- A raw file overwritten while fragments read it: "moov atom not found".
- A JS error halfway through is found late unless `probe` runs first, in both formats (vertical framing breaks things 16:9 does not).
- New fonts had not loaded by frame 0: wait on `document.fonts.load` before `READY`.

## Brand and look (each iteration subtracted)
- v1 "bland": small character, descriptive phrases, green on green.
- v2 "not suitable": pink with lightning bolts, confetti and outlined display type; it looked like a template.
- v3 approved: one concept (the split between what happened and what did not), emptiness, one accent, italic serif. What made it work was removing, not adding.
- A lockup overlapped because the word inherited alignment: force left alignment inside it. A date covered the punchline on thumbnails: the date goes small at the top.

## Process
- Nothing is published without approval; check for duplicates before scheduling.
- Calls to action: comment and follow; always attach the cover.
- A rejected Short pattern in the series: a repeating formula ("the AI gets it wrong and you stop it") was rejected twice as boring; each episode needs a different twist, more drama and something personal at stake. Abstract office dilemmas were rejected; what worked was someone you owe something to, a concrete fear, family at stake and a visible gesture of gratitude.

## Platform notes from publishing runs
- A browser extension from a third party blocked the automation extension on the video studio page; open the draft in another tab or disable the extension.
- Custom thumbnails and the thumbnail test need the platform's advanced-features verification.
- Scheduled posts on some platforms cannot be edited: delete and schedule again. Type captions slowly and choose each hashtag by clicking the suggestion.
