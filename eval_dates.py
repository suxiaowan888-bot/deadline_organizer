"""Experiment 1: old dates.py (mini project) vs new dates.py (final project).

Runs without the model. Every phrase has an expected answer that I wrote by hand.
Run:  python3 eval_dates.py
Needs dates_old.py (from main: git show main:dates.py > dates_old.py) and dates.py.
"""
import csv
from datetime import datetime

import dates
import dates_old

NOW = datetime(2026, 11, 22, 10, 0)   # fixed "now": Sunday, 22 Nov 2026, 10:00

# (phrase, group, expected status, expected due if status is "ok")
TESTS = [
    # Group A: the 11 phrases from the mini project
    ("Friday afternoon", "A old", "ok", "2026-11-27T17:00"),
    ("tomorrow at 3pm", "A old", "ok", "2026-11-23T15:00"),
    ("Nov 30 9am", "A old", "ok", "2026-11-30T09:00"),
    ("in 3 days", "A old", "ok", "2026-11-25T23:59"),
    ("next Friday", "A old", "unclear", None),
    ("sometime next week", "A old", "unclear", None),
    ("Submit the report", "A old", "missing", None),
    ("Sunday", "A old", "unclear", None),
    ("Friday Dec 5", "A old", "unclear", None),
    ("Feb 30", "A old", "unclear", None),
    ("today 8am", "A old", "past", None),
    # Group B: number dates with only one possible reading
    ("3/25/2027 6pm", "B number, clear", "ok", "2027-03-25T18:00"),
    ("25/3/2027 6pm", "B number, clear", "ok", "2027-03-25T18:00"),
    ("11/30", "B number, clear", "ok", "2026-11-30T23:59"),
    ("12/12 9am", "B number, clear", "ok", "2026-12-12T09:00"),
    ("12/25/2026 noon", "B number, clear", "ok", "2026-12-25T12:00"),
    ("Thursday 3/4/2027", "B number, clear", "ok", "2027-03-04T23:59"),
    # Group C: number dates that must be asked about
    ("3/12/2027 6:00 pm", "C number, unclear", "unclear", None),
    ("3/12/27 18:00", "C number, unclear", "unclear", None),
    ("1/2/2027", "C number, unclear", "unclear", None),
    ("Friday 3/12/2027", "C number, unclear", "unclear", None),
    ("13/13/2027", "C number, unclear", "unclear", None),
    ("2/30/2027", "C number, unclear", "unclear", None),
    # Group D: times without am/pm
    ("Dec 1 6:00", "D am/pm", "unclear", None),
    ("tomorrow 7:30", "D am/pm", "unclear", None),
    ("Nov 30 18:00", "D am/pm", "ok", "2026-11-30T18:00"),
    ("Nov 30 09:00", "D am/pm", "ok", "2026-11-30T09:00"),
    # Group E: written-out amounts
    ("in a week", "E words", "ok", "2026-11-29T23:59"),
    ("in two weeks", "E words", "ok", "2026-12-06T23:59"),
]


def judge(result, expected_status, expected_due):
    """Return correct, WRONG SAVE, ASKED NEEDLESSLY, or SAFE, WRONG REASON."""
    status = result["status"]
    if status == expected_status:
        if status != "ok" or result["due"] == expected_due:
            return "correct"
        return "WRONG SAVE"                 # saved, but with the wrong date or time
    if status == "ok":
        return "WRONG SAVE"                 # saved something that should have been asked
    if expected_status == "ok":
        return "ASKED NEEDLESSLY"           # refused something that was clear
    return "SAFE, WRONG REASON"             # did not save (good), but gave the wrong reason


def run():
    rows = []
    totals = {"old": {}, "new": {}}
    for version in totals:
        for kind in ["correct", "WRONG SAVE", "ASKED NEEDLESSLY", "SAFE, WRONG REASON"]:
            totals[version][kind] = 0

    print("Phrase".ljust(20) + "Expected".ljust(10) + "Old".ljust(30) + "New")
    print("-" * 90)
    for phrase, group, expected_status, expected_due in TESTS:
        old = dates_old.parse_date(phrase, NOW)
        new = dates.parse_date(phrase, NOW)
        old_judgement = judge(old, expected_status, expected_due)
        new_judgement = judge(new, expected_status, expected_due)
        totals["old"][old_judgement] = totals["old"][old_judgement] + 1
        totals["new"][new_judgement] = totals["new"][new_judgement] + 1
        old_text = old["status"] + " (" + old_judgement + ")"
        new_text = new["status"] + " (" + new_judgement + ")"
        print(phrase.ljust(20) + expected_status.ljust(10) + old_text.ljust(30) + new_text)
        rows.append([phrase, group, expected_status, expected_due or "",
                     old["status"], old["due"] or "", old_judgement,
                     new["status"], new["due"] or "", new_judgement])

    print()
    print("Summary (" + str(len(TESTS)) + " phrases)")
    for version in ["old", "new"]:
        print("  " + version.ljust(4) + "  correct: " + str(totals[version]["correct"])
              + "   wrong saves: " + str(totals[version]["WRONG SAVE"])
              + "   asked needlessly: " + str(totals[version]["ASKED NEEDLESSLY"])
              + "   safe, wrong reason: " + str(totals[version]["SAFE, WRONG REASON"]))

    with open("eval_dates_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["phrase", "group", "expected_status", "expected_due",
                         "old_status", "old_due", "old_judgement",
                         "new_status", "new_due", "new_judgement"])
        for row in rows:
            writer.writerow(row)
    print("Results saved to eval_dates_results.csv")


if __name__ == "__main__":
    run()
