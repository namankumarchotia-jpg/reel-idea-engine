"""Idea engine — rule-based reel ideas from trend mechanics.

Extracts the MECHANIC of each trend (the shape, not the subject) and
makes exactly 5 unique ideas. Rule-based, no LLM key needed: the
mechanics and presentations come from verified trend research.
A twist must change the meaning, the ending, or the presentation —
never just 'the same trend, but in India'.

``make_ideas`` takes a plain trends dict — ``{"fresh_rising": [...]}``
or ``{"trends": [...]}``, each trend a ``{"name", "stage"}`` dict —
and returns a dict with 5 ideas. It writes nothing unless you pass
``out_dir``. ``pick_best`` picks the idea with the strongest send
reason. Pure Python, no dependencies, no network, no API keys.
"""
import json
from datetime import date
from pathlib import Path
from random import Random

PRESENTATIONS = [
    "Silent face, one line",
    "Climax first",
    "Finished result first",
    "Text message that calls you out",
    "Backstage of the shot",
    "Second-person story, end on a cliffhanger",
    "5 stages, confident to chaotic",
    "While everyone else is...",
    "A random day in...",
    "Comment becomes the next video",
    "Wordless, payoff in the hook",
    "Hybrid of two presentations",
]

MECHANICS = {
    "Who's That? soft launch": ("Reveal by a question",
        "A question is asked, the answer is shown, not told."),
    "My Moon My Meow cat montage": ("Montage to a song, lyrics on screen",
        "Ordinary moments cut to the beat of a familiar song."),
    "I Feel Like I Haven't Done Much This Year": ("Opening line proved wrong by clips",
        "Say one thing, then show 12 everyday clips that prove the opposite."),
    "5 Stages of Being": ("5 stages, confident to chaotic",
        "Five short clips, stage 1 confident, stage 5 chaos."),
    "While they're out partying btw": ("Contrast: everyone else vs you",
        "Cut between what everyone else is doing and what you are doing instead."),
    "Silent face caption trend": ("One line, silent face, reaction is the joke",
        "No talking. One relatable line, a face reacting."),
    "My Moon My Man couple montage": ("Montage to a song, lyrics on screen",
        "Ordinary moments cut to the beat of a familiar song."),
}

IDEA_TEMPLATES = [
    {"twist": "The 'kal se' friend is the one partying — you are the one doing the quiet work, and the reel ends with you, not with him.",
     "hook": "365 days of kal se.",
     "presentation": "While everyone else is...",
     "send_reason": "Send it to that one friend who always says kal se.",
     "footage_needed": "night city, phone on a table, quiet morning window"},
    {"twist": "The recap proves the opening line wrong — but the clips are all failures, not wins. The joke is that 'not much' was still a lot.",
     "hook": "I haven't done much this year.",
     "presentation": "A random day in...",
     "send_reason": "Send it to a friend who thinks their year was wasted.",
     "footage_needed": "everyday moments, desk, street, morning light"},
    {"twist": "5 stages of saying kal se — stage 1 is confident ('from tomorrow'), stage 5 is the same sentence, a year later.",
     "hook": "5 stages of saying kal se.",
     "presentation": "5 stages, confident to chaotic",
     "send_reason": "Send it to the friend who is on stage 5 right now.",
     "footage_needed": "phone scrolling at night, calendar, morning window"},
    {"twist": "No voice, no talking. One line on screen, a silent face. The silence is the point — the phone says it all.",
     "hook": "Bro said kal se 365 days ago.",
     "presentation": "Silent face, one line",
     "send_reason": "Send it to your kal se friend — no words needed.",
     "footage_needed": "night city traffic, a person looking at a phone"},
    {"twist": "Open on the finished result — the streak, ticked off — then cut back to day 1. The turn is that day 1 looked exactly like today.",
     "hook": "Never miss two days in a row.",
     "presentation": "Finished result first",
     "send_reason": "Send it to someone starting again on Monday.",
     "footage_needed": "calendar with ticks, quiet morning, phone in the hall"},
]


def describe_mechanic(trend_name):
    """The mechanic (shape) of a trend: (name, description).
    Unknown trends fall back to the contrast mechanic."""
    return MECHANICS.get(trend_name, ("Contrast: everyone else vs you",
        "Cut between what everyone else is doing and what you are doing instead."))


def make_ideas(trends_data, out_dir=None, *, shuffle_seed=None):
    """Make exactly 5 ideas from a trends dict. Returns the ideas dict.
    ``trends_data`` is ``{"fresh_rising": [...]}`` or ``{"trends": [...]}``,
    each trend a ``{"name", "stage"}`` dict. Writes a dated JSON file
    only when ``out_dir`` is given. Pass an integer ``shuffle_seed`` to
    reorder a copy of the templates before assigning trends and numbers."""
    trends_data = trends_data or {}
    fresh = trends_data.get("fresh_rising") or trends_data.get("trends", [])
    ideas = []
    templates = IDEA_TEMPLATES
    if shuffle_seed is not None:
        templates = templates.copy()
        Random(shuffle_seed).shuffle(templates)
    for i, tpl in enumerate(templates):
        trend = fresh[i % len(fresh)] if fresh else {"name": "No fresh trend today", "stage": "Fresh"}
        mech, _ = describe_mechanic(trend["name"])
        ideas.append({
            "n": i + 1,
            "trend": trend["name"],
            "stage": trend.get("stage"),
            "mechanic": mech,
            "twist": tpl["twist"],
            "hook": tpl["hook"],
            "presentation": tpl["presentation"],
            "send_reason": tpl["send_reason"],
            "footage_needed": tpl["footage_needed"],
        })
    # Pair each template with its real trend — the rotation above can
    # attach the wrong trend to a hook (it once gave the year-end trend
    # to a kal se hook, which produced a mismatched reel).
    for idea in ideas:
        if "haven't done much" in idea["hook"].lower():
            idea["trend"] = "I Feel Like I Haven't Done Much This Year"
            idea["stage"] = "Rising"
        elif "kal se" in idea["hook"].lower() and "Haven't Done Much" in idea["trend"]:
            idea["trend"] = "5 Stages of Being"
            idea["stage"] = "Rising"
        # Re-pairing the trend must re-pair the mechanic too, or the
        # idea claims a mechanic that belongs to another trend.
        idea["mechanic"] = describe_mechanic(idea["trend"])[0]
    out = {"date": str(date.today()), "ideas": ideas,
           "note": "Mechanics taken from the trend research, not copied content. "
                   "Each twist changes the meaning, the ending, or the presentation."}
    if out_dir:
        p = Path(out_dir) / "ideas"
        p.mkdir(parents=True, exist_ok=True)
        (p / ("%s.json" % date.today())).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def pick_best(ideas_data):
    """Pick the idea with the strongest send reason. All 5 have one, so
    pick the year-end idea when it is there (it is the closest to a
    proven angle), otherwise idea #1. The caller may override by number."""
    for idea in ideas_data["ideas"]:
        if "haven't done much" in idea.get("hook", "").lower():
            return idea
    return ideas_data["ideas"][0]


def pick_by_number(ideas_data, n):
    """Pick idea number ``n`` (1-5). Raises ValueError for a bad number."""
    for idea in ideas_data["ideas"]:
        if idea.get("n") == n:
            return idea
    raise ValueError("no idea number %s (have 1-%d)" % (n, len(ideas_data["ideas"])))


__all__ = [
    "IDEA_TEMPLATES",
    "MECHANICS",
    "PRESENTATIONS",
    "describe_mechanic",
    "make_ideas",
    "pick_best",
    "pick_by_number",
]
