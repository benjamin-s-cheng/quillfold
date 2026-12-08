"""A small set of questions I ask the notes on a given weekday.

Monday is garden, Tuesday is the keyboard, and so on. The list is data,
the functions only pick and record what I already asked.
"""

from collections import defaultdict

PLAN = {
    0: ["potted the basil", "liquid feed on sundays", "east bed watering"],
    1: ["25g springs", "shift on the pinky", "corne thumb keys"],
    2: ["heading chunks versus windows", "when the model is called"],
    3: ["cone 6", "saturday firing", "cool shelf"],
    4: ["shop box restart", "sqlite wal"],
    5: ["april invoices", "rent due on the 3rd"],
    6: ["what did I forget this week"],
}


def questions_for(weekday):
    if weekday not in PLAN:
        raise ValueError("weekday must be 0..6")
    return list(PLAN[weekday])


def all_questions():
    rows = []
    for day in range(7):
        for question in PLAN[day]:
            rows.append({"weekday": day, "question": question})
    return rows


def unique_questions():
    seen = []
    for row in all_questions():
        if row["question"] not in seen:
            seen.append(row["question"])
    return seen


class AskLedger:
    def __init__(self):
        self.counts = defaultdict(int)
        self.last = {}

    def mark(self, question, day_number):
        self.counts[question] += 1
        self.last[question] = day_number
        return self.counts[question]

    def due(self, weekday, day_number, min_gap=6):
        """Questions for this weekday that were not asked in the last min_gap days."""
        ready = []
        for question in questions_for(weekday):
            previous = self.last.get(question)
            if previous is None or (day_number - previous) >= min_gap:
                ready.append(question)
        return ready

    def never_asked(self):
        return [question for question in unique_questions() if self.counts[question] == 0]

    def most_asked(self, k=5):
        ranked = sorted(self.counts.items(), key=lambda item: item[1], reverse=True)
        return [{"question": question, "count": count} for question, count in ranked[:k] if count]


def coverage(ledger):
    total = len(unique_questions())
    asked = total - len(ledger.never_asked())
    return {"total": total, "asked": asked, "left": total - asked}


def weekday_name(weekday):
    names = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
    return names[weekday]
