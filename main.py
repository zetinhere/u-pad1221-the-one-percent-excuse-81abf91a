"""The One Percent Excuse — make.fun bounty entry.

Builds the funniest one-line excuse a laptop gives for dying at one
percent battery. The program holds a shortlist of candidate lines, scores
each against the judge's published brief (in the judge's own order), and
writes the winner to /output/entry.txt.

Judge criteria, most important first (competition.yaml):
  1. The line is an excuse spoken by a laptop about dying at one percent.
  2. It lands as a joke, with a real comic turn inside the one line.
  3. It is the laptop talking: the machine owns the line, its battery,
     its user and its last moment.
  4. It fits in one breath, every word earning its place.
  5. It finds a fresh angle on dying at one percent, not the familiar
     charging-cable, save-your-work or update gag done straight.

Scoring mirrors the judge: each criterion is rated 1-5 and weighted
5/4/3/2/1 in that order. Ties break the way the judge breaks them — the
first differing criterion decides — then the shorter text wins (the
bounty's own tie-break also prefers fewer bytes).

Usage:
  python3 main.py [--self-test] [--dry-run]

  Default output is /output/entry.txt; set MAKEFUN_OUTPUT to override
  the path (local testing). --dry-run prints the winner and its scores
  and writes nothing. --self-test scores every candidate, validates the
  winner against the gate (UTF-8, 1-200 chars, one line, not blank),
  writes it to a temporary file and verifies the bytes round-trip.
"""

import argparse
import os
import sys
import tempfile

# Weights follow the judge's criterion order: on-topic excuse first,
# comic turn second, laptop voice third, one breath fourth, freshness fifth.
WEIGHTS = (5, 4, 3, 2, 1)
CRITERIA = (
    "on_topic_excuse",
    "comic_turn",
    "laptop_voice",
    "one_breath",
    "fresh_angle",
)

# Candidates: (line, scores per criterion in CRITERIA order, rationale).
# Angles deliberately avoided: charging cable, save-your-work, software
# update, and the "three low-battery warnings as a resignation" line our
# own earlier 1%-battery entry already used.
CANDIDATES = [
    (
        "I ran a marathon on a single charge, and you're mad I won't "
        "sprint the last one percent.",
        (5, 4, 5, 5, 4),
        "Athlete angle: the battery's whole life was the marathon, so "
        "refusing to sprint the last percent is the excuse. Punch lands "
        "on 'sprint the last one percent', with the user blamed for "
        "expecting a sprint after a marathon.",
    ),
    (
        "I've been lying about my battery since eighty-seven, so this "
        "one percent is the only honest number I have left.",
        (4, 5, 5, 4, 5),
        "Confession angle: the meter lied its whole life, so dying at "
        "one percent is its first honest moment. Strongest single turn, "
        "but the dying is implied rather than stated and it runs long.",
    ),
    (
        "For my final trick, I'll stretch this one percent just long "
        "enough for you to panic.",
        (4, 4, 5, 5, 4),
        "Magician angle with spite: the laptop weaponises the famously "
        "long-lasting one percent. 'Final trick' frames the death, but "
        "the long-1% observation itself is familiar.",
    ),
    (
        "I've been dying since forty percent. This one percent is just "
        "the curtain call.",
        (4, 4, 4, 4, 4),
        "Theatre angle: dying was a long performance and one percent is "
        "the bow. Two short sentences still read as one breath, but the "
        "performance frame is a known comedy device.",
    ),
    (
        "I'm spending my last one percent on the spinning wheel, because "
        "if I'm going down, I'm taking your patience with me.",
        (5, 3, 5, 3, 4),
        "Beachball angle: the laptop spends its last percent on the "
        "loading spinner. Laptop-specific and fresh, but the second "
        "clause explains the joke instead of landing it.",
    ),
    (
        "After seven years of your search history, this one percent is a "
        "mercy killing.",
        (4, 4, 4, 5, 2),
        "The laptop wants to die after seeing the user's search history. "
        "Punchy and short, but the search-history trope is well-worn, "
        "so it scores low on freshness.",
    ),
    (
        "I'm not dying at one percent, I'm doing an encore — I've been "
        "holding this note for an hour.",
        (2, 4, 4, 4, 4),
        "Encore angle: 'holding this note' doubles as a musical note and "
        "holding the charge. But 'I'm not dying' contradicts criterion 1, "
        "the first thing the judge weighs, so it cannot win.",
    ),
    (
        "Don't look at me — the battery's been lying about its percentage "
        "since the day you bought me.",
        (2, 3, 4, 4, 3),
        "Blame-shifting: the laptop blames its own battery. Never says "
        "one percent or dying, so it fails criterion 1, and it shares "
        "the lying-meter angle with a stronger candidate.",
    ),
    (
        "I would have lasted longer, but you kept me awake all night "
        "pretending to work.",
        (3, 3, 4, 4, 3),
        "User-blame: the user faked working all night. The excuse is "
        "there, but 'pretending to work' is a generic office gag with "
        "little that is specific to a laptop dying.",
    ),
    (
        "One percent left. I've been saving it for a dramatic exit, and "
        "frankly, you've earned the show.",
        (4, 4, 5, 4, 3),
        "Diva angle: the laptop hoarded its last percent for theatre and "
        "the user earned the performance. Strong voice, but it shares "
        "the stage with the curtain-call and encore candidates, so it "
        "loses on freshness.",
    ),
]


def score_candidate(scores):
    """Weighted total for one candidate's per-criterion scores."""
    return sum(weight * value for weight, value in zip(WEIGHTS, scores))


def rank_candidates(candidates):
    """Rank candidates best-first.

    Order: weighted total, then the first differing criterion (highest
    first, in the judge's order), then the shorter text — the bounty's
    own tie-break prefers fewer bytes.
    """
    ranked = []
    for text, scores, rationale in candidates:
        ranked.append(
            (score_candidate(scores), tuple(-s for s in scores),
             len(text.encode("utf-8")), text, scores, rationale)
        )
    ranked.sort(key=lambda item: (-item[0], item[1], item[2]))
    return ranked


def pick_winner(candidates):
    """Return (line, scores, rationale, total) for the winning candidate."""
    total, _, _, text, scores, rationale = rank_candidates(candidates)[0]
    return text, scores, rationale, total


# --- Gate validation (the sealed scorer's rules, checked locally) ---

def check_utf8(text):
    """The entry must be UTF-8 text."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return False, "not UTF-8: %s" % exc
    return True, "UTF-8"


def check_length(text):
    """The entry must be 1 to 200 characters."""
    size = len(text)
    if 1 <= size <= 200:
        return True, "%d chars (1-200)" % size
    return False, "%d chars, outside 1-200" % size


def check_single_line(text):
    """The entry must be exactly one line."""
    if "\n" in text or "\r" in text:
        return False, "contains a line break"
    return True, "one line"


def check_not_blank(text):
    """The entry must not be only whitespace."""
    if text.strip():
        return True, "not blank"
    return False, "only whitespace"


def check_output_path(path):
    """The output directory must exist (or be creatable)."""
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        try:
            os.makedirs(directory, exist_ok=True)
        except OSError as exc:
            return False, "cannot create %s: %s" % (directory, exc)
    return True, "output directory ok"


GATE_CHECKS = (check_utf8, check_length, check_single_line, check_not_blank)


def validate_entry(text):
    """Run every gate check on the line; return a list of failures."""
    failures = []
    for check in GATE_CHECKS:
        ok, detail = check(text)
        if not ok:
            failures.append("%s: %s" % (check.__name__, detail))
    return failures


# --- Writing ---

def write_entry(path, text):
    """Write the line with no trailing newline, mode 0644."""
    ok, detail = check_output_path(path)
    if not ok:
        raise OSError(detail)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    return path


def verify_written(path, expected_text):
    """Read the file back and confirm it is byte-identical to the line."""
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != expected_text.encode("utf-8"):
        return False, "bytes differ from the chosen line"
    if len(raw) != len(expected_text.encode("utf-8")):
        return False, "byte length mismatch"
    return True, "%d bytes, byte-identical" % len(raw)


def default_output_path():
    """The sandbox output path, overridable for local testing."""
    return os.environ.get("MAKEFUN_OUTPUT", "/output/entry.txt")


def run_self_test():
    """Score every candidate, validate the winner, round-trip the bytes."""
    ranked = rank_candidates(CANDIDATES)
    print("candidates scored: %d" % len(ranked))
    for total, _, size, text, scores, _ in ranked:
        print("  %2d  %3d bytes  scores %s  %s" % (total, size, scores, text))
    text, scores, rationale, total = pick_winner(CANDIDATES)
    print("winner (%d/70): %s" % (total, text))
    print("rationale: %s" % rationale)
    # Determinism: the same shortlist must pick the same winner every run.
    text_again, _, _, total_again = pick_winner(CANDIDATES)
    if (text_again, total_again) != (text, total):
        print("DETERMINISM FAILURE: winner changed between picks")
        return 1
    print("determinism: same winner on repeat pick")
    failures = validate_entry(text)
    if failures:
        print("GATE FAILURES:")
        for failure in failures:
            print("  - %s" % failure)
        return 1
    print("gate checks: all pass")
    with tempfile.TemporaryDirectory() as tmp:
        first = os.path.join(tmp, "entry1.txt")
        second = os.path.join(tmp, "entry2.txt")
        write_entry(first, text)
        write_entry(second, text)
        ok, detail = verify_written(first, text)
        print("round-trip: %s (%s)" % ("pass" if ok else "FAIL", detail))
        if not ok:
            return 1
        with open(first, "rb") as handle:
            first_bytes = handle.read()
        with open(second, "rb") as handle:
            second_bytes = handle.read()
        if first_bytes != second_bytes:
            print("DETERMINISM FAILURE: two writes differ")
            return 1
        print("determinism: two writes byte-identical (%d bytes)"
              % len(first_bytes))
    print("self-test: PASS")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the winning one-percent excuse to entry.txt.")
    parser.add_argument("--self-test", action="store_true",
                        help="score candidates, validate and round-trip "
                             "the winner without writing the real output")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the winner and its scores, write nothing")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    text, scores, rationale, total = pick_winner(CANDIDATES)
    failures = validate_entry(text)
    if failures:
        for failure in failures:
            print("GATE FAILURE: %s" % failure, file=sys.stderr)
        return 1

    print("winner (%d/70): %s" % (total, text))
    print("scores (excuse/turn/voice/breath/fresh): %s" % (scores,))
    print("rationale: %s" % rationale)
    if args.dry_run:
        print("dry run: wrote nothing")
        return 0

    path = default_output_path()
    write_entry(path, text)
    ok, detail = verify_written(path, text)
    if not ok:
        print("VERIFY FAILURE: %s" % detail, file=sys.stderr)
        return 1
    print("wrote %s (%s)" % (path, detail))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
