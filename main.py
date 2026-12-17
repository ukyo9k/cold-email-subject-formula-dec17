"""Cold-email subject line formula entry.

Writes one reusable fill-in subject-line formula plus one filled example
to /output/entry.txt (falling back to ./output/entry.txt when /output is
not writable, e.g. when run locally).

The formula works because every slot forces specificity: a named person,
a page they own, one observed friction on that page, and one concrete
fix offered as a question. Before writing, the entry is validated so a
careless edit cannot silently break the formula, drop a slot from the
example, introduce spam-trigger wording, or exceed the size gates.
"""

import os
import re

ENTRY = (
    "Formula: [Name], [their page] [specific friction] \u2014 want [concrete fix]? "
    "Example: Maya, Loopwork's signup asks for a card before the trial "
    "\u2014 want the no-card flow sketch?"
)

# Size gates for the entry text.
MIN_CHARS = 1
MAX_CHARS = 280
MAX_WORDS = 40  # exclusive: the entry must stay under 40 words

# The four fill-in slots the formula must advertise, in order.
PLACEHOLDERS = ("[Name]", "[their page]", "[specific friction]", "[concrete fix]")

# How each slot is filled in the worked example: (slot, example text).
# Keeping this mapping explicit guards against an example that drifts
# away from the formula it is meant to illustrate.
EXAMPLE_FILLS = (
    ("[Name]", "Maya"),
    ("[their page]", "Loopwork's signup"),
    ("[specific friction]", "asks for a card before the trial"),
    ("[concrete fix]", "the no-card flow sketch"),
)

# Words that make a subject line read as bulk spam rather than a note
# written for one person; none of them may appear in the entry.
SPAM_TRIGGERS = (
    "free",
    "guaranteed",
    "winner",
    "urgent",
    "act now",
    "limited time",
    "risk-free",
    "click here",
    "buy now",
    "discount",
    "cash",
    "prize",
)


def validate_entry(entry: str) -> int:
    """Check the entry against every gate; return its word count.

    Raises AssertionError with a specific message on the first problem,
    so a broken edit fails loudly instead of shipping a weaker entry.
    """
    # Size gates: UTF-8 text of 1-280 characters, under 40 words total.
    assert MIN_CHARS <= len(entry) <= MAX_CHARS, (
        f"entry is {len(entry)} chars, gate is {MIN_CHARS}-{MAX_CHARS}"
    )
    assert entry.strip(), "entry must not be only white space"
    assert entry == entry.strip(), "entry must not have padding whitespace"
    assert "\n" not in entry and "\r" not in entry, "entry must be one line"
    words = len(entry.split())
    assert words < MAX_WORDS, f"entry is {words} words, limit is under {MAX_WORDS}"
    entry.encode("utf-8")  # must be valid UTF-8

    # Structure: a labelled formula followed by a labelled example.
    assert entry.startswith("Formula: "), "entry must open with the formula"
    formula, sep, example = entry.partition(" Example: ")
    assert sep, "entry must contain a filled example after the formula"
    assert example.strip(), "the example must not be empty"

    # Every placeholder appears in the formula, in slot order, so the
    # reader can fill them left to right without hunting.
    positions = []
    for placeholder in PLACEHOLDERS:
        assert placeholder in formula, f"formula is missing {placeholder}"
        positions.append(formula.index(placeholder))
    assert positions == sorted(positions), "placeholders must be in slot order"
    assert formula.count("[") == len(PLACEHOLDERS), "formula has stray brackets"
    assert formula.count("]") == len(PLACEHOLDERS), "formula has stray brackets"

    # The example actually fills every slot, also in order, and leaves
    # no unfilled placeholder behind.
    assert "[" not in example and "]" not in example, (
        "example must be fully filled in, with no placeholders left"
    )
    fill_positions = []
    for slot, fill in EXAMPLE_FILLS:
        assert fill in example, f"example does not fill {slot} with {fill!r}"
        fill_positions.append(example.index(fill))
    assert fill_positions == sorted(fill_positions), (
        "example fills must follow the formula's slot order"
    )

    # Both halves end as an offer phrased as a question, joined by the
    # em dash that separates the observation from the proposed fix.
    assert formula.endswith("?"), "formula must end with the offer question"
    assert example.endswith("?"), "example must end with the offer question"
    assert " \u2014 want " in formula, "formula must pivot with '\u2014 want'"
    assert " \u2014 want " in example, "example must pivot with '\u2014 want'"

    # Tone guards: no spam-trigger wording, no shouting, and no
    # punctuation pile-ups that trip filters or read as hype.
    lowered = entry.lower()
    for trigger in SPAM_TRIGGERS:
        assert not re.search(rf"\b{re.escape(trigger)}\b", lowered), (
            f"entry contains spam-trigger wording: {trigger!r}"
        )
    assert not re.search(r"\b[A-Z]{3,}\b", entry), "entry must not shout in caps"
    assert "!" not in entry, "entry must not use exclamation marks"
    assert "$$" not in entry and "%%" not in entry, "entry must not use $$ or %%"
    assert ".." not in entry, "entry must not use ellipses or double stops"
    assert "  " not in entry, "entry must use single spaces"

    return words


def main() -> None:
    # Validate before writing anything: if a future edit breaks the
    # formula, the example mapping, or a size/tone gate, fail here
    # rather than emitting a non-compliant entry.
    words = validate_entry(ENTRY)

    for out_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(out_dir, exist_ok=True)
            path = os.path.join(out_dir, "entry.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(ENTRY)
            # Read back and compare, so a truncated or re-encoded write
            # is caught here instead of at grading time.
            with open(path, encoding="utf-8") as fh:
                assert fh.read() == ENTRY, f"{path} does not match the entry text"
            print(f"wrote {path} ({len(ENTRY)} chars, {words} words)")
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.txt to /output or ./output")


if __name__ == "__main__":
    main()
