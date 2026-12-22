from status_widget import evaluate_entry

# Case 1: Normal session (should pass with no flags)
assert evaluate_entry(20, "Practiced functions") == []

# Case 2: Short session with a note
assert evaluate_entry(5, "Quick review") == ["short_session"]

# Case 3: Short session with an empty note
assert evaluate_entry(5, "") == ["short_session", "missing_note"]

# Case 4: Normal length, missing note only
assert evaluate_entry(15, "") == ["missing_note"]

# Case 5: Exact boundary (10 minutes is NOT a short_session)
assert evaluate_entry(10, "Hit the cutoff") == []

print("All 5 QA checks passed!")