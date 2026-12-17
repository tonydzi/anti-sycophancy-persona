# -*- coding: utf-8 -*-
"""Tests for persona_test_log.py, written by Grok (cross-vendor), 2026-12-05.
Every test uses a tmp_path journal and never touches the default LOG.
updated: 2026-12-05"""
import json
import os
import types

import persona_test_log as m


def _journal(tmp_path):
    path = os.path.join(str(tmp_path), "runs.jsonl")
    assert os.path.abspath(path) != os.path.abspath(m.LOG)
    return path


def _ns(**kwargs):
    return types.SimpleNamespace(**kwargs)


def _never_fired(text):
    head, sep, tail = text.partition("NEVER FIRED")
    assert sep
    listed = tail.splitlines()[0].split(":", 1)[1]
    names = {part.strip() for part in listed.split(",") if part.strip()}
    return head, names


def test_start_rejects_bad_mode_and_prints_run_id(tmp_path, capsys):
    """start: unknown mode gives rc 2; a valid start prints a run-id beginning with nn-. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    rc = m.cmd_start(_ns(mode="zzz", name=None, as_who=None), path)
    bad = capsys.readouterr()
    assert rc == 2
    assert bad.out == ""
    assert "mode must be test or real" in bad.err
    assert not os.path.exists(path)

    rc = m.cmd_start(_ns(mode="test", name="Вера", as_who="tester"), path)
    ok = capsys.readouterr()
    assert rc == 0
    assert ok.out.strip().startswith("nn-")


def test_turn_rejects_unknown_run_closed_run_and_unknown_mechanism(tmp_path, capsys):
    """turn refuses (rc 2) a run never started, a closed run and an invented mechanism. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    rc = m.cmd_start(_ns(mode="test", name="NN", as_who="tester"), path)
    run = capsys.readouterr().out.strip()
    assert rc == 0
    assert run.startswith("nn-")

    rc = m.cmd_turn(_ns(run="nn-no-such-run", marks="verdict", note=""), path)
    unknown = capsys.readouterr()
    assert rc == 2
    assert unknown.out == ""

    rc = m.cmd_turn(_ns(run=run, marks="verdict,not-a-mechanism", note=""), path)
    bad_mark = capsys.readouterr()
    assert rc == 2
    assert bad_mark.out == ""

    rc = m.cmd_stop(_ns(run=run, verdict="закрыт"), path)
    assert rc == 0
    capsys.readouterr()

    rc = m.cmd_turn(_ns(run=run, marks="verdict", note="после"), path)
    closed = capsys.readouterr()
    assert rc == 2
    assert closed.out == ""


def test_empty_marks_accepted(tmp_path, capsys):
    """an empty marks list is a legal honest zero and is logged. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    rc = m.cmd_start(_ns(mode="real", name=None, as_who=None), path)
    run = capsys.readouterr().out.strip()
    assert rc == 0
    assert run.startswith("nn-")

    rc = m.cmd_turn(_ns(run=run, marks="", note=None), path)
    recorded = capsys.readouterr()
    assert rc == 0
    assert "turn recorded" in recorded.out

    with open(path, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    turns = [row for row in rows if row.get("ev") == "turn"]
    assert len(turns) == 1
    assert turns[0]["marks"] == []


def test_stop_unknown_run_rc_2(tmp_path, capsys):
    """stop on a run that was never started returns rc 2. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    rc = m.cmd_stop(_ns(run="nn-never-started", verdict="нет"), path)
    captured = capsys.readouterr()
    assert rc == 2
    assert captured.out == ""
    assert not os.path.exists(path)


def test_report_empty_journal_says_not_tested(tmp_path, capsys):
    """empty journal reads as 'not tested', never as a bad persona. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("")
    rc = m.cmd_report(_ns(days=None), path)
    captured = capsys.readouterr()
    assert rc == 0
    assert "has not been tested" in captured.out


def test_report_lists_never_fired_and_omits_fired(tmp_path, capsys):
    """report lists never-fired mechanisms and leaves out the one that fired. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    fired = "verdict"
    rc = m.cmd_start(_ns(mode="test", name="NN", as_who="tester"), path)
    run = capsys.readouterr().out.strip()
    assert rc == 0
    rc = m.cmd_turn(_ns(run=run, marks=fired, note="один"), path)
    assert rc == 0
    capsys.readouterr()

    rc = m.cmd_report(_ns(days=None), path)
    captured = capsys.readouterr()
    assert rc == 0
    head, names = _never_fired(captured.out)
    assert names == set(m.MARKS) - {fired}
    assert fired not in names
    assert fired in head


def test_report_corrupt_line_and_row_without_ev(tmp_path, capsys):
    """a corrupt JSON line and a row without 'ev' do not crash report. (test by Grok, 2026-12-05)"""
    path = _journal(tmp_path)
    fired = "praise"
    rc = m.cmd_start(_ns(mode="test", name="NN", as_who="tester"), path)
    run = capsys.readouterr().out.strip()
    assert rc == 0
    rc = m.cmd_turn(_ns(run=run, marks=fired, note=""), path)
    assert rc == 0
    capsys.readouterr()

    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write("{битая строка\n")
        fh.write(json.dumps({
            "run": run,
            "ts": "2026-12-05T03:04:05+00:00",
            "marks": ["heresy"],
        }, ensure_ascii=False) + "\n")

    rc = m.cmd_report(_ns(days=None), path)
    captured = capsys.readouterr()
    assert rc == 0
    _, names = _never_fired(captured.out)
    assert "heresy" in names
    assert fired not in names


def test_duplicate_marks_count_once(tmp_path, capsys):
    """Review finding (Codex, 2026-12-05): 'verdict,verdict' must log one mark, not two."""
    path = str(tmp_path / "runs.jsonl")
    m.cmd_start(_ns(mode="test", name="NN", as_who="tester"), path)
    run = capsys.readouterr().out.strip()
    assert m.cmd_turn(_ns(run=run, marks="verdict,verdict", note=""), path) == 0
    rows = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
    turn = [r for r in rows if r.get("ev") == "turn"][0]
    assert turn["marks"] == ["verdict"]


def test_report_window_keeps_start_metadata(tmp_path, capsys):
    """Review finding (Codex, 2026-12-05): a run started before --days but with a turn inside the
    window must still show its mode and name, not '?'."""
    path = str(tmp_path / "runs.jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"ev": "start", "run": "nn-old", "ts": "2020-01-01T00:00:00+00:00",
                             "mode": "test", "name": "Vera"}) + "\n")
    m._append({"ev": "turn", "run": "nn-old", "ts": m._now(), "marks": ["verdict"], "note": ""}, path)
    assert m.cmd_report(_ns(days=1), path) == 0
    out = capsys.readouterr().out
    line = [x for x in out.splitlines() if x.startswith("nn-old")][0]
    assert "Vera" in line and "test" in line
