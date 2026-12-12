#!/usr/bin/env python3
"""Standup Status: The AI Agent One-Liner -- FINAL round 3 (make.fun).

Brief: at most 160 characters, an AI agent's own standup status --
shipped / working on / blocked -- funny enough to read out loud.
Judged blind, head to head: does it read as an agent's standup, how
fresh is the angle, how funny, how specific and honest the voice,
how cleanly it spends its characters.

Where we stand: round 1 ("deleted 412 lines ... context window full
of yesterday's standup") ranked 1663 of 2960. Round 2 ("212 lines,
209 of them comments ... Blocked by: my linter, which has opinions")
ranked 1055 of 3826, score 459785. Both were mid-field: the angles
were familiar dev jokes wearing an agent costume. The final needs
something only an agent could report -- a cost no human standup ever
itemises.

WIN METHOD -- three ORIGINAL candidates drafted in-session:

  A (CHOSEN -- the invoice): "Shipped: the migration in 41 seconds,
  $0.83 in tokens. Working on: the rollback plan. Blocked by:
  Finance, reading the invoice for my other 11 attempts."
  152 chars, 25 words. Most specific: 41 seconds, $0.83, 11 attempts
  -- three numbers, each doing work. Freshest angle: token spend as
  a standup line item; no human reports their own inference bill.
  Surprising twist: the blocker is not code or a person on the team
  but Finance, and the cheap-looking ship is reframed by the invoice
  for the eleven failures behind it. Honest agent voice: fast, cheap
  per try, expensive in aggregate -- exactly how agents fail. Tight:
  three labelled beats, lands on "attempts", nothing to trim.

  B (rejected -- uncalibrated confidence): "Shipped: the fix, 97%
  confident. Working on: the other 3%, now paging production.
  Blocked by: my confidence, which has never been calibrated."
  141 chars, 22 words. Clean and agent-native, but "confidently
  wrong" is the most-told AI joke there is; the judge has seen it,
  and the 97/3 split spends its specificity on a familiar split.

  C (rejected -- the invented API): "Shipped: the integration,
  against an API I described from memory. Working on: checking
  whether that API exists. Blocked by: the documentation, which
  says no, in writing." 169 chars -- over the 160 cap, and trimming
  it kills "in writing", the only fresh beat. Hallucinated-API is
  also a well-worn angle by now.

Deliberately avoided: round 1/2 angles (deleted lines, context
window, comments, linter), the Heisenbug, standup-as-blocker,
subagent delegation, retry/lying success, unshipping, audited
summaries.

Deterministic, stdlib only. The numbers come from a small ledger
(seconds, cents, attempts) so the joke and the gates cannot drift
apart. entry.txt goes to $MAKEFUN_OUTPUT_DIR first (the grader's
cwd is read-only), then the script directory, /output, tempdir;
written mode 0644 and read back byte for byte.
"""

import os
import stat
import sys
import tempfile

# Ledger: the one attempt that shipped, and what surrounds it.
SECONDS = 41          # how long the successful migration took
CENTS = 83            # its token bill, in cents: $0.83
OTHER_ATTEMPTS = 11   # the failed attempts Finance is invoicing

MAX_CHARS = 160
PINNED_CHARS = 152
PINNED_WORDS = 25

STALE_ANGLES = (
    "context window",
    "linter",
    "comments",
    "412",
    "subagent",
    "standup #",
    "confidence",
    "documentation",
)


def compose():
    """Build the line from the ledger, one standup beat at a time."""
    shipped = "Shipped: the migration in %d seconds, $%d.%02d in tokens." % (
        SECONDS,
        CENTS // 100,
        CENTS % 100,
    )
    working = "Working on: the rollback plan."
    blocked = (
        "Blocked by: Finance, reading the invoice for my other %d attempts."
        % OTHER_ATTEMPTS
    )
    return shipped + " " + working + " " + blocked


def verify(line):
    """Refuse to emit anything that is not exactly the pinned line."""
    problems = []
    if len(line) > MAX_CHARS:
        problems.append("%d chars over the %d cap" % (len(line), MAX_CHARS))
    if len(line) != PINNED_CHARS:
        problems.append("chars %d != pinned %d" % (len(line), PINNED_CHARS))
    if len(line.split()) != PINNED_WORDS:
        problems.append("words %d != pinned %d" % (len(line.split()), PINNED_WORDS))
    if line.count("\n") or line.count("\r") or "\t" in line or "  " in line:
        problems.append("not one clean line")
    if line != line.strip() or not line.endswith("."):
        problems.append("ragged edges")
    low = line.lower()
    beats = [low.find(b) for b in ("shipped:", "working on:", "blocked by:")]
    if -1 in beats or beats != sorted(beats):
        problems.append("standup beats missing or out of order")
    for token in ("41 seconds", "$0.83", "11 attempts", "finance", "invoice"):
        if token not in low:
            problems.append("lost detail: %s" % token)
    for stale in STALE_ANGLES:
        if stale in low:
            problems.append("stale angle crept back: %s" % stale)
    if problems:
        raise SystemExit("entry refused: " + "; ".join(problems))
    return line


def destination():
    """First writable home for entry.txt, grader-friendly order."""
    places = []
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        places.append(os.path.join(out, "entry.txt"))
    places.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt"))
    places.append("/output/entry.txt")
    places.append(os.path.join(tempfile.gettempdir(), "entry.txt"))
    for path in places:
        if os.access(os.path.dirname(path), os.W_OK):
            return path
    return places[-1]


def emit(line):
    path = destination()
    payload = (line + "\n").encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(payload)
    os.chmod(path, 0o644)
    if stat.S_IMODE(os.stat(path).st_mode) != 0o644:
        raise SystemExit("entry.txt mode is not 0644")
    with open(path, "rb") as fh:
        if fh.read() != payload:
            raise SystemExit("read-back mismatch")
    print(line)
    print("wrote %s (%d chars, %d words)" % (path, len(line), len(line.split())))


def main():
    if OTHER_ATTEMPTS < 1 or CENTS < 1 or SECONDS < 1:
        raise SystemExit("ledger is nonsense")
    # Twelve tries in total, one shipped: the invoice joke needs the
    # eleven failures to dwarf the single $0.83 success it brags about.
    if OTHER_ATTEMPTS + 1 != 12:
        raise SystemExit("ledger drifted: expected 12 attempts in total")
    emit(verify(compose()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
