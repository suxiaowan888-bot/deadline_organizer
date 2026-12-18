"""Experiment 2: word list vs LLM for spotting an unsure date ("maybe").

The word list runs once (it always gives the same answer).
The LLM check runs RUNS times per sentence, because its answers can change.
Run:  python3 eval_certainty.py      (Ollama must be running)
"""
import csv
import time

from tools import find_hedge, llm_hedge

RUNS = 3

# (user message, correct label). UNSURE = the agent should ask before saving.
TESTS = [
    ("Prepare slides maybe wednesday at 3pm", "UNSURE"),
    ("Submit the essay probably Friday", "UNSURE"),
    ("Lab report due perhaps Dec 4", "UNSURE"),
    ("I think the quiz is on Thursday but not sure", "UNSURE"),
    ("Gym booking around Friday 6pm", "UNSURE"),
    ("Call mom Friday-ish", "UNSURE"),
    ("I guess the meeting is Monday at 10am", "UNSURE"),
    ("Pay rent likely Dec 1", "UNSURE"),
    ("Dentist possibly 3/25/2027 9am", "UNSURE"),
    ("Group project might be due Nov 30", "UNSURE"),
    ("Submit the report Friday at 5pm", "SURE"),
    ("Essay due May 3", "SURE"),
    ("I think it's due Friday at 5pm", "SURE"),
    ("Fix what might break, due Friday", "SURE"),
    ("Dentist appointment 3/25/2027 9am", "SURE"),
    ("Pay rent Dec 1 at 6pm", "SURE"),
    ("Finish the lab report by Thursday noon", "SURE"),
    ("Book the room for Maybelle's talk on Monday", "SURE"),
    ("Study for the probability exam on Wednesday", "SURE"),
    ("Submit the form tomorrow at 9am, I'm sure", "SURE"),
]


def label_from_reason(reason):
    """Turn a check's answer into SURE, UNSURE, or FALLBACK (no usable answer)."""
    if reason == "":
        return "SURE"
    if reason.startswith("the certainty check"):
        return "FALLBACK"       # the agent treats this as UNSURE and asks
    return "UNSURE"


def judge(predicted, correct):
    """correct, MISSED (would save an unsure date), or ASKED NEEDLESSLY."""
    acts_as = predicted
    if predicted == "FALLBACK":
        acts_as = "UNSURE"
    if acts_as == correct:
        return "correct"
    if correct == "UNSURE":
        return "MISSED"
    return "ASKED NEEDLESSLY"


def empty_totals():
    return {"correct": 0, "MISSED": 0, "ASKED NEEDLESSLY": 0, "FALLBACK": 0}


def add(totals, predicted, judgement):
    totals[judgement] = totals[judgement] + 1
    if predicted == "FALLBACK":
        totals["FALLBACK"] = totals["FALLBACK"] + 1


def run():
    rows = []
    list_totals = empty_totals()
    llm_totals = empty_totals()
    llm_seconds = 0.0
    llm_calls = 0
    changed = 0

    print("Sentence".ljust(46) + "Correct".ljust(8) + "List".ljust(10) + "LLM runs")
    print("-" * 96)
    for sentence, correct in TESTS:
        list_label = label_from_reason(find_hedge(sentence))
        list_judgement = judge(list_label, correct)
        add(list_totals, list_label, list_judgement)

        llm_labels = []
        for run_number in range(RUNS):
            start = time.time()
            llm_label = label_from_reason(llm_hedge(sentence))
            seconds = time.time() - start
            llm_seconds = llm_seconds + seconds
            llm_calls = llm_calls + 1
            llm_judgement = judge(llm_label, correct)
            add(llm_totals, llm_label, llm_judgement)
            llm_labels.append(llm_label)
            rows.append([sentence, correct, list_label, list_judgement,
                         run_number + 1, llm_label, llm_judgement, round(seconds, 2)])

        different = []
        for one_label in llm_labels:
            if one_label not in different:
                different.append(one_label)
        if len(different) > 1:
            changed = changed + 1

        list_text = list_label
        if list_judgement != "correct":
            list_text = list_text + " X"
        print(sentence[:45].ljust(46) + correct.ljust(8) + list_text.ljust(10) + " / ".join(llm_labels))

    print()
    print("Summary: " + str(len(TESTS)) + " sentences, LLM run " + str(RUNS) + " times each")
    print("  List: correct " + str(list_totals["correct"]) + "/" + str(len(TESTS))
          + "   missed: " + str(list_totals["MISSED"])
          + "   asked needlessly: " + str(list_totals["ASKED NEEDLESSLY"]))
    print("  LLM:  correct " + str(llm_totals["correct"]) + "/" + str(llm_calls)
          + "   missed: " + str(llm_totals["MISSED"])
          + "   asked needlessly: " + str(llm_totals["ASKED NEEDLESSLY"])
          + "   no usable answer (fallback): " + str(llm_totals["FALLBACK"]))
    print("  LLM sentences whose answer changed between runs: " + str(changed) + "/" + str(len(TESTS)))
    if llm_calls > 0:
        print("  LLM average time per check: " + str(round(llm_seconds / llm_calls, 2)) + " seconds")

    with open("eval_certainty_results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["sentence", "correct", "list_label", "list_judgement",
                         "llm_run", "llm_label", "llm_judgement", "llm_seconds"])
        for row in rows:
            writer.writerow(row)
    print("Results saved to eval_certainty_results.csv")


if __name__ == "__main__":
    run()
