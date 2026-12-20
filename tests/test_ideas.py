import json
import subprocess
import sys
from pathlib import Path

import pytest

from reel_idea_engine import (
    IDEA_TEMPLATES,
    MECHANICS,
    PRESENTATIONS,
    describe_mechanic,
    make_ideas,
    pick_best,
    pick_by_number,
)

TRENDS = {"fresh_rising": [
    {"name": "I Feel Like I Haven't Done Much This Year", "stage": "Rising"},
    {"name": "5 Stages of Being", "stage": "Rising"},
    {"name": "While they're out partying btw", "stage": "Fresh"},
]}


def test_make_ideas_returns_five():
    out = make_ideas(TRENDS)
    assert len(out["ideas"]) == 5
    assert out["ideas"][0]["n"] == 1
    assert out["ideas"][4]["n"] == 5


def test_make_ideas_hooks_are_unique():
    out = make_ideas(TRENDS)
    hooks = [i["hook"] for i in out["ideas"]]
    assert len(set(hooks)) == 5


def test_make_ideas_every_idea_has_all_fields():
    fields = {"n", "trend", "stage", "mechanic", "twist", "hook",
              "presentation", "send_reason", "footage_needed"}
    for idea in make_ideas(TRENDS)["ideas"]:
        assert fields <= set(idea)
        assert idea["presentation"] in PRESENTATIONS


def test_make_ideas_year_end_hook_gets_year_end_trend():
    out = make_ideas(TRENDS)
    year_end = [i for i in out["ideas"] if "haven't done much" in i["hook"].lower()]
    assert len(year_end) == 1
    assert year_end[0]["trend"] == "I Feel Like I Haven't Done Much This Year"
    assert year_end[0]["stage"] == "Rising"
    # The mechanic must match the re-paired trend, not the one the
    # rotation first attached.
    assert year_end[0]["mechanic"] == "Opening line proved wrong by clips"


def test_make_ideas_kal_se_hook_never_gets_year_end_trend():
    out = make_ideas(TRENDS)
    for idea in out["ideas"]:
        if "kal se" in idea["hook"].lower():
            assert "Haven't Done Much" not in idea["trend"]


def test_make_ideas_empty_trends_falls_back():
    out = make_ideas({})
    assert len(out["ideas"]) == 5
    assert out["ideas"][0]["trend"] == "No fresh trend today"


def test_make_ideas_accepts_trends_key():
    out = make_ideas({"trends": [{"name": "Silent face caption trend", "stage": "Fresh"}]})
    assert out["ideas"][0]["trend"] == "Silent face caption trend"


def test_make_ideas_does_not_write_without_out_dir(tmp_path):
    make_ideas(TRENDS)
    assert list(tmp_path.iterdir()) == []


def test_make_ideas_writes_dated_file_with_out_dir(tmp_path):
    out = make_ideas(TRENDS, out_dir=tmp_path)
    files = list((tmp_path / "ideas").glob("*.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text()) == out


def test_describe_mechanic_known_and_unknown():
    name, _ = describe_mechanic("5 Stages of Being")
    assert name == "5 stages, confident to chaotic"
    name, _ = describe_mechanic("Some trend nobody knows")
    assert name == "Contrast: everyone else vs you"


def test_pick_best_prefers_year_end_idea():
    best = pick_best(make_ideas(TRENDS))
    assert "haven't done much" in best["hook"].lower()


def test_pick_best_falls_back_to_first():
    out = make_ideas({"trends": [{"name": "Silent face caption trend", "stage": "Fresh"}]})
    # No year-end hook... the templates always include one; force it out.
    out["ideas"] = [i for i in out["ideas"] if "haven't done much" not in i["hook"].lower()]
    assert pick_best(out)["n"] == 1


def test_pick_by_number():
    out = make_ideas(TRENDS)
    assert pick_by_number(out, 3)["n"] == 3
    with pytest.raises(ValueError):
        pick_by_number(out, 9)


def test_templates_match_presentations():
    for tpl in IDEA_TEMPLATES:
        assert tpl["presentation"] in PRESENTATIONS
    assert len(MECHANICS) >= 5


def test_cli_prints_five_ideas(tmp_path):
    target = tmp_path / "trends.json"
    target.write_text(json.dumps(TRENDS), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "reel_idea_engine", str(target)],
                       capture_output=True, text=True)
    assert r.returncode == 0
    assert r.stdout.count("#") == 5
    assert "365 days of kal se." in r.stdout


def test_cli_best_and_pick(tmp_path):
    target = tmp_path / "trends.json"
    target.write_text(json.dumps(TRENDS), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "reel_idea_engine", str(target),
                        "--best"], capture_output=True, text=True)
    assert r.returncode == 0
    assert "haven't done much" in r.stdout.lower()
    r = subprocess.run([sys.executable, "-m", "reel_idea_engine", str(target),
                        "--pick", "4"], capture_output=True, text=True)
    assert r.returncode == 0
    assert "#4" in r.stdout


def test_cli_json_output(tmp_path):
    target = tmp_path / "trends.json"
    target.write_text(json.dumps(TRENDS), encoding="utf-8")
    r = subprocess.run([sys.executable, "-m", "reel_idea_engine", str(target),
                        "--json"], capture_output=True, text=True)
    assert r.returncode == 0
    assert len(json.loads(r.stdout)["ideas"]) == 5


def _run_cli(*args):
    import os
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, "-m", "reel_idea_engine", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(root),
        env=env,
    )


@pytest.mark.parametrize("data", [[{"name": "A trend"}], [], None, {"other": []}])
def test_cli_rejects_invalid_trends_file(tmp_path, data):
    target = tmp_path / "trends.json"
    target.write_text(json.dumps(data), encoding="utf-8")
    result = _run_cli(str(target), "--out", str(tmp_path))
    assert result.returncode == 2
    assert "trends file must be an object with fresh_rising or trends" in result.stderr
    assert "Traceback" not in result.stderr
    assert result.stdout == ""
    assert not (tmp_path / "ideas").exists()


def test_cli_accepts_empty_trends_list(tmp_path):
    target = tmp_path / "trends.json"
    target.write_text('{"trends": []}', encoding="utf-8")
    result = _run_cli(str(target), "--json")
    assert result.returncode == 0
    assert len(json.loads(result.stdout)["ideas"]) == 5


def test_cli_prints_five_ideas_for_example_trends():
    result = _run_cli("examples/trends.json")
    assert result.returncode == 0
    idea_lines = [line for line in result.stdout.splitlines() if line.startswith("#")]
    assert len(idea_lines) == 5


def test_cli_best_matches_readme_example():
    result = _run_cli("examples/trends.json", "--best")
    assert result.returncode == 0
    assert "I haven't done much this year." in result.stdout
    assert "twist:" in result.stdout
    assert len([line for line in result.stdout.splitlines() if line.startswith("#")]) == 1


def test_cli_out_writes_ideas_json(tmp_path):
    result = _run_cli("examples/trends.json", "--out", str(tmp_path))
    assert result.returncode == 0
    assert list((tmp_path / "ideas").glob("*.json"))
