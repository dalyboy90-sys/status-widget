import json

import pytest

from status_widget import evaluate_entry, print_summary


def test_evaluate_entry_flags_short_session():
    flags = evaluate_entry(5, "Solid progress")
    assert "short_session" in flags
    assert "missing_note" not in flags


@pytest.mark.parametrize("note", ["", "   ", "\t\n  "])
def test_evaluate_entry_flags_empty_or_whitespace_note(note):
    flags = evaluate_entry(15, note)
    assert "missing_note" in flags
    assert "short_session" not in flags


@pytest.mark.parametrize("minutes", [0, -1, -15])
def test_evaluate_entry_flags_zero_or_negative_minutes(minutes):
    flags = evaluate_entry(minutes, "Solid progress")
    assert "short_session" in flags
    assert "missing_note" not in flags


def test_evaluate_entry_passes_valid_session():
    flags = evaluate_entry(15, "Finished edge-case tests")
    assert flags == []


def test_print_summary_counts_sessions_and_flags(tmp_path, capsys):
    log_file = tmp_path / "status_log.jsonl"
    rows = [
        {"minutes": 5, "flags": ["short_session", "missing_note"]},
        {"minutes": 20, "flags": []},
        {"minutes": 15, "flags": ["short_session"]},
    ]
    log_file.write_text(
        "\n".join(json.dumps(row) for row in rows) + "\n",
        encoding="utf-8",
    )

    print_summary(str(log_file))
    output = capsys.readouterr().out

    assert "Summary: 3 logged session(s), 40 total minute(s), 2 flagged." in output
    assert "short_session=2" in output
    assert "missing_note=1" in output
def test_print_summary_skips_blank_and_corrupt_lines(tmp_path, capsys):
    log_file = tmp_path / "status_log.jsonl"
    log_file.write_text(
        "\n"
        "not valid json\n"
        '{"minutes": 10, "flags": ["short_session"]}\n'
        "   \n",
        encoding="utf-8",
    )

    print_summary(str(log_file))
    output = capsys.readouterr().out

    assert "Summary: 1 logged session(s), 10 total minute(s), 1 flagged." in output
    assert "short_session=1" in output
