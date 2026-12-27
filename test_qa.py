import pytest

from status_widget import evaluate_entry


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
