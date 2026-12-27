from datetime import datetime
import csv
import json
import os


def evaluate_entry(minutes, note):
    """Return a list of QA flag names for a single session entry."""
    flags = []
    if minutes < 10:
        flags.append("short_session")
    cleaned_note = note.strip() if isinstance(note, str) else ""
    if not cleaned_note:
        flags.append("missing_note")
    return flags


def print_summary(jsonl_file_name="status_log.jsonl"):
    """Read JSONL logs and print session count, total minutes, and QA flag counts."""
    session_count = 0
    total_minutes = 0
    flagged_entries = 0
    flag_counts = {}

    if os.path.exists(jsonl_file_name):
        with open(jsonl_file_name, "r", encoding="utf-8") as json_file:
            for line in json_file:
                line = line.strip()
                if not line:
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue

                session_count += 1

                try:
                    total_minutes += int(record.get("minutes", 0))
                except (TypeError, ValueError):
                    pass

                flags = record.get("flags", [])
                if flags:
                    flagged_entries += 1
                    for flag in flags:
                        flag_counts[flag] = flag_counts.get(flag, 0) + 1

    print(
        f"Summary: {session_count} logged session(s), {total_minutes} total minute(s), "
        f"{flagged_entries} flagged."
    )
    if flag_counts:
        details = ", ".join(f"{name}={count}" for name, count in flag_counts.items())
        print(f"Flag breakdown: {details}")


if __name__ == "__main__":
    topic = input("What Python topic or task did you work on? ").strip()
    energy = input("How is your energy or focus right now? ").strip()

    while True:
        raw_minutes = input("How many minutes? ")
        try:
            minutes = int(raw_minutes)
            if minutes < 0:
                print("Please enter 0 or more.")
                continue
            break
        except ValueError:
            print("That doesn't look like a whole number—try again.")

    note = input("Any quick note or takeaway? ").strip()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    flags = evaluate_entry(minutes, note)
    if flags:
        print(f"QA Check: FLAGGED ({', '.join(flags)})")
    else:
        print("QA Check: PASS")

    print(f"\n[{timestamp}] STATUS | Topic: {topic} | Energy: {energy} | Time: {minutes}m | Note: {note}")

    energy_clean = energy.lower()
    if "low" in energy_clean or "tired" in energy_clean:
        print("Nudge: Keep it light today—consistency beats pushing through when you're worn down.")
    else:
        print("Nudge: Solid check-in—momentum builds one small session at a time.")

    # 1. Append to CSV
    csv_file_name = "status_log.csv"
    file_exists = os.path.exists(csv_file_name)

    with open(csv_file_name, "a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if not file_exists:
            writer.writerow(["timestamp", "topic", "energy", "minutes", "note"])
        writer.writerow([timestamp, topic, energy, minutes, note])

    # 2. Append as JSON Lines (.jsonl)
    entry = {
        "timestamp": timestamp,
        "topic": topic,
        "energy": energy,
        "minutes": minutes,
        "note": note,
        "flags": flags,
    }

    with open("status_log.jsonl", "a", encoding="utf-8") as json_file:
        json_file.write(json.dumps(entry) + "\n")

    # 3. Print JSONL summary
    print_summary()
