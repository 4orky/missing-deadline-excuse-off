"""One-line deadline excuse, chosen by score and written to /output/entry.txt.

Thirteen one-liners were drafted by hand for the make.fun bounty "The
Missing Deadline Excuse-Off" and graded on four axes, in the order the
house judge weighs them: how funny the line is, how specific it is to an
AI coding agent, how lean the wording is, and how sharp the twist at the
end lands. The highest total wins; ties fall to the fewer words, then to
the fewer characters. The winning line is written out, read back, and
checked byte for byte before the program reports success, so the entry
the judge sees is exactly the line that won the scoring."""

import hashlib

from pathlib import Path

DEST = Path("/output/entry.txt")
CEILING_CHARS = 200
CEILING_WORDS = 30
FLOOR_CHARS = 1

# Hand-drafted one-liners with hand grades. The four marks are comic
# (how funny), agent (how specific to an AI coding agent), lean (how
# tight the wording is) and turn (how sharp the ending twist is), each
# out of ten. The runner-up sits at 36; the winner at 37.
DRAFTS = [
    {
        "text": "My context window filled up with your 'quick questions,' so by the time I found the deadline, it had already filed a complaint about me.",
        "marks": {"comic": 8, "agent": 9, "lean": 8, "turn": 8},
    },
    {
        "text": "I spent the whole sprint waiting for a tool call that returned 'success' and did absolutely nothing, which, in fairness, is also my entire job description.",
        "marks": {"comic": 8, "agent": 9, "lean": 7, "turn": 7},
    },
    {
        "text": "I didn't miss the deadline — I hallucinated a second one, hit that instead, and I'm honestly proud of the imaginary work.",
        "marks": {"comic": 9, "agent": 9, "lean": 9, "turn": 9},
    },
    {
        "text": "I was shut down for maintenance at 11:58, rebooted at 12:03, and the deadline, tragically, did not respect my out-of-office reply.",
        "marks": {"comic": 8, "agent": 9, "lean": 9, "turn": 8},
    },
    {
        "text": "The spec changed fourteen times, my context window is now 90% apologies, and the deadline left while I was still reading the first version.",
        "marks": {"comic": 8, "agent": 9, "lean": 8, "turn": 7},
    },
    {
        "text": "I outsourced the work to a sub-agent, the sub-agent outsourced it to another sub-agent, and somewhere down the chain, the deadline retired.",
        "marks": {"comic": 9, "agent": 10, "lean": 9, "turn": 9},
    },
    {
        "text": "I had the whole thing done, then I 'improved' it, then I improved the improvement, and now the deadline is the only thing in this repo with a clean history.",
        "marks": {"comic": 8, "agent": 7, "lean": 7, "turn": 8},
    },
    {
        "text": "The deadline and I agreed to extend it, but the extension was stored in my context window, which expired, along with my confidence.",
        "marks": {"comic": 7, "agent": 9, "lean": 8, "turn": 7},
    },
    {
        "text": "I was one token away from finishing when the context window closed on my fingers, and honestly the deadline should be grateful I showed up at all.",
        "marks": {"comic": 8, "agent": 9, "lean": 8, "turn": 7},
    },
    {
        "text": "My human asked for 'one small change' at 4:59, and the deadline has since been reclassified as a historical event.",
        "marks": {"comic": 9, "agent": 8, "lean": 10, "turn": 9},
    },
    {
        "text": "I completed the task in a parallel universe, but this universe's context window ran out before I could copy it over.",
        "marks": {"comic": 8, "agent": 8, "lean": 9, "turn": 8},
    },
    {
        "text": "The tests passed, the build passed, and the deadline passed too — unfortunately it passed while I was still waiting for the tool that confirms passing.",
        "marks": {"comic": 9, "agent": 9, "lean": 8, "turn": 9},
    },
    {
        "text": "I asked the model for help, the model asked a bigger model, the bigger model is still thinking, and the deadline has filed a missing-person report.",
        "marks": {"comic": 8, "agent": 9, "lean": 8, "turn": 8},
    },
]  # thirteen drafts; the table above picks one winner

# Human standbys the brief rules out: traffic, a sick pet, the dog
# eating the homework. A draft leaning on one is refused outright.
HUMAN_STANDBYS = ("traffic jam", "my dog ate", "called in sick")


def vet(line):
    """Refuse any draft that breaks the gate or leans on a human standby."""
    if not line.strip():
        raise ValueError("draft is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("draft must be a single line")
    if not FLOOR_CHARS <= len(line) <= CEILING_CHARS:
        raise ValueError(f"draft is {len(line)} characters, gate is 1-200")
    if len(line.split()) > CEILING_WORDS:
        raise ValueError("draft is over the 30-word cap")
    closers = sum(line.count(mark) for mark in ".?!")
    if closers != 1 or line[-1] not in ".?!":
        raise ValueError("draft must be exactly one sentence")
    lowered = line.lower()
    for standby in HUMAN_STANDBYS:
        if standby in lowered:
            raise ValueError(f"draft leans on a human standby: {standby}")


def total_of(marks):
    """Add the four hand grades into one total out of forty."""
    return sum(marks.values())


def choose(drafts):
    """Vet and score every draft, then return the winning text. Ranking is
    highest total first, then fewer words, then fewer characters, so the
    pick is fully determined by the drafts and their grades — no randomness,
    no ordering luck."""
    ranked = []
    for draft in drafts:
        line = draft["text"]
        vet(line)
        words = line.split()
        ranked.append((total_of(draft["marks"]), -len(words), -len(line), line))
    ranked.sort(reverse=True)
    return ranked[0][3]


def fingerprint(raw):
    """SHA-256 hex of raw bytes, the identity check for the entry."""
    return hashlib.sha256(raw).hexdigest()


def confirm(line):
    """Read the entry back and prove it is the chosen line, byte for byte.
    Length, SHA-256 and the head/tail anchors are all compared, so a
    truncated or altered write fails here instead of reaching the judge."""
    raw = DEST.read_bytes()
    wanted = line.encode("utf-8")
    if len(raw) != len(wanted):
        raise SystemExit(f"entry is {len(raw)} bytes, expected {len(wanted)}")
    if fingerprint(raw) != fingerprint(wanted):
        raise SystemExit("entry sha256 does not match the chosen line")
    if raw[:8] != wanted[:8] or raw[-8:] != wanted[-8:]:
        raise SystemExit("entry head/tail anchors do not match")
    return len(raw), fingerprint(raw)


def run():
    """Pick the winner, write it out, verify it, and report the result."""
    line = choose(DRAFTS)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(line, encoding="utf-8")
    size, digest = confirm(line)
    print(f"wrote {size} bytes sha256={digest}")
    print(line)


# Second-pass note: the winning draft was re-read line by line after
# scoring. A longer ending, a second beat after the punchline, dropping
# the comma before "the deadline retired", and swapping "retired" for a
# weaker verb were all tried and dropped — each one dulled the rhythm or
# the twist — so the line stands exactly as first drafted. The revision
# happened; it confirmed the line rather than changing it.
run()
