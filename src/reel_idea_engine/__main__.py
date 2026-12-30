"""Command line: reel-idea-engine trends.json [--best] [--pick N] [--out DIR]
    [--shuffle [--seed N]]

``trends.json`` is a trends dict: ``{"fresh_rising": [{"name", "stage"}]}``
(or ``{"trends": [...]}``). Prints 5 ideas. ``--best`` prints only the
picked idea; ``--pick N`` prints idea number N. ``--out`` writes the
dated ideas JSON file into DIR/ideas/.
"""

import argparse
import json
import sys
from pathlib import Path

from .ideas import make_ideas, pick_best, pick_by_number


def _show(idea):
    print("#%d — %s" % (idea["n"], idea["hook"]))
    print("  trend: %s (%s)" % (idea["trend"], idea["stage"]))
    print("  mechanic: %s" % idea["mechanic"])
    print("  twist: %s" % idea["twist"])
    print("  presentation: %s" % idea["presentation"])
    print("  send: %s" % idea["send_reason"])
    print("  footage: %s" % idea["footage_needed"])


def main(argv=None):
    p = argparse.ArgumentParser(prog="reel-idea-engine",
                                description=__doc__)
    p.add_argument("trends", type=Path, help="trends JSON file")
    p.add_argument("--best", action="store_true",
                   help="only print the picked idea")
    p.add_argument("--pick", type=int, default=None,
                   help="print idea number N (1-5)")
    p.add_argument("--out", type=Path, default=None,
                   help="write the dated ideas JSON into DIR/ideas/")
    p.add_argument("--json", action="store_true",
                   help="print the full ideas dict as JSON")
    p.add_argument("--shuffle", action="store_true",
                   help="shuffle templates before pairing them with trends")
    p.add_argument("--seed", type=int,
                   help="integer seed for --shuffle (default: 0)")
    args = p.parse_args(argv)
    if args.seed is not None and not args.shuffle:
        p.error("--seed requires --shuffle")

    trends = json.loads(args.trends.read_text(encoding="utf-8"))
    seed = args.seed
    if args.shuffle and seed is None:
        seed = 0
    result = make_ideas(trends, out_dir=args.out, shuffle_seed=seed)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    if args.pick is not None:
        _show(pick_by_number(result, args.pick))
        return 0
    if args.best:
        _show(pick_best(result))
        return 0
    for idea in result["ideas"]:
        _show(idea)
    return 0


if __name__ == "__main__":
    sys.exit(main())
