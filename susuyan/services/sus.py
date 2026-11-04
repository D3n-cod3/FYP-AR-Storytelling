"""System Usability Scale (SUS) questionnaire and scoring (supports Objective 3).

SUS is a standard 10-question survey for measuring how easy a system is to use.
A score above about 68 is usually considered above average.
"""

# The standard 10 SUS statements (Brooke, 1996), answered by teachers.
SUS_TEACHER_ITEMS = [
    "I think that I would like to use this system frequently.",
    "I found the system unnecessarily complex.",
    "I thought the system was easy to use.",
    "I think that I would need the support of a technical person to be able to use this system.",
    "I found the various functions in this system were well integrated.",
    "I thought there was too much inconsistency in this system.",
    "I would imagine that most people would learn to use this system very quickly.",
    "I found the system very cumbersome to use.",
    "I felt very confident using the system.",
    "I needed to learn a lot of things before I could get going with this system.",
]

# Child-friendly wording of the same 10 items, in the same order and the same positive/negative pattern.
SUS_PUPIL_ITEMS = [
    "I would like to use Susuyan again.",
    "Susuyan was confusing.",
    "Susuyan was easy to use.",
    "I needed help from a grown-up to use Susuyan.",
    "All the parts of Susuyan worked well together.",
    "Some things in Susuyan did not make sense.",
    "My friends could learn to use Susuyan quickly.",
    "Susuyan was hard to use.",
    "I felt good using Susuyan.",
    "I had to learn a lot before I could use Susuyan.",
]


def sus_score(answers):
    """Score 10 answers on a 1-5 scale into a SUS score from 0 to 100.

    Odd-numbered items (positive statements) score answer - 1; even-numbered items
    (negative statements) score 5 - answer. The total is multiplied by 2.5.
    """
    if len(answers) != 10 or not all(isinstance(a, int) and 1 <= a <= 5 for a in answers):
        raise ValueError("SUS needs exactly 10 answers, each from 1 to 5")
    # enumerate counts from 0, so i % 2 == 0 is item 1, 3, 5... (the positive statements).
    total = sum((a - 1) if i % 2 == 0 else (5 - a) for i, a in enumerate(answers))
    return total * 2.5  # each item scores 0–4, so 10 items give 0–40; × 2.5 makes it 0–100
