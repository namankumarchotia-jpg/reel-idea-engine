# reel-idea-engine

Rule-based reel ideas from trend mechanics. It takes the *mechanic*
of each trend — the shape, not the subject — and makes exactly 5
unique ideas. No LLM, no API key: the mechanics and presentations
come from verified trend research, and every twist changes the
meaning, the ending, or the presentation — never just "the same
trend, but in India". Pure Python, no dependencies, no network.

## Install

```bash
pip install reel-idea-engine
```

## Example (10 lines)

```python
from reel_idea_engine import make_ideas, pick_best
trends = {"fresh_rising": [
    {"name": "I Feel Like I Haven't Done Much This Year", "stage": "Rising"},
    {"name": "5 Stages of Being", "stage": "Rising"},
    {"name": "While they're out partying btw", "stage": "Fresh"},
]}

ideas = make_ideas(trends)
print(len(ideas["ideas"]))  # 5
best = pick_best(ideas)
print(best["hook"])         # I haven't done much this year.
print(best["mechanic"])     # Opening line proved wrong by clips
print(best["twist"])        # The recap proves the opening line wrong...
```

Or from the command line, with a trends JSON file
(see `examples/trends.json`):

```bash
reel-idea-engine examples/trends.json
reel-idea-engine examples/trends.json --best
reel-idea-engine examples/trends.json --pick 4
reel-idea-engine examples/trends.json --out out/   # writes out/ideas/<date>.json
reel-idea-engine examples/trends.json --shuffle --seed 42
```

Use `--shuffle` to reorder the same five templates before pairing them
with trends and numbering the ideas. It uses seed 0 by default. Change
`--seed` for another order, or reuse it with `--pick`, `--json` or `--out`
to refer to the same numbered ideas. The Python equivalent is
`make_ideas(trends, shuffle_seed=42)`. Without shuffling, the original
order is unchanged.

## Try it on the example data

Run the CLI on the included `examples/trends.json` and ask for the single best idea:

```bash
reel-idea-engine examples/trends.json --best
```

Output:

```text
#2 — I haven't done much this year.
  trend: I Feel Like I Haven't Done Much This Year (Rising)
  mechanic: Opening line proved wrong by clips
  twist: The recap proves the opening line wrong — but the clips are all failures, not wins. The joke is that 'not much' was still a lot.
  presentation: A random day in...
  send: Send it to a friend who thinks their year was wasted.
  footage: everyday moments, desk, street, morning light
```

To print all 5 ideas and also save them as JSON:

```bash
reel-idea-engine examples/trends.json --out out/
```

This prints the ideas and writes them to `out/ideas/<date>.json`, for example `out/ideas/2026-12-07.json`.

## What a twist has to do

Each idea carries a `twist` that changes the meaning, the ending,
or the presentation. The engine also fixes a real mismatch bug from
the original pipeline: a template's rotation could attach the wrong
trend to a hook (the year-end trend once landed on a "kal se" hook),
so `make_ideas` re-pairs hooks with their real trends before
returning.

## Who this is for

If you post short-form content regularly — Instagram Reels, TikToks,
YouTube Shorts — the hard part is rarely the edit. It is the blank
page at the start: what do I make today, and will anyone send it to
a friend? This package is a hook generator and idea engine for that
moment. Give it the trends you are seeing this week and it turns
each one into five reel ideas, each with a hook, a twist, a
presentation, and a reason someone would send it on.

Content creators use it to brainstorm a week's worth of video ideas
in one run, then pick the strongest and build the reel around it. It
is also useful when a trend is everywhere and you do not want to copy
it: the engine works from the trend's mechanic — the shape that made
it work — so the idea it gives you is the same shape with a
different subject, not the same video again. Social media teams use
the same flow to keep a content calendar honest: five ideas per
trend, every idea forced to carry a twist and a send reason, so a
weak idea is visible before anyone shoots it.

## What it does not do

- No trend research. Bring your own trend list (name + stage).
- No video, no voiceover, no captions. It makes the *idea* — the
  storyboard, captions and edit come after.
- No network, no keys, no accounts.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Good first issues are
labelled `good first issue`.

## Licence

MIT. See [LICENSE](LICENSE).
