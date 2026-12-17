"""Cold-email subject line formula entry.

Writes one reusable fill-in subject-line formula plus one filled example
to /output/entry.txt (falling back to ./output/entry.txt when /output is
not writable, e.g. when run locally).
"""

import os

ENTRY = (
    "Formula: [Name], [their page] [specific friction] \u2014 want [concrete fix]? "
    "Example: Maya, Loopwork's signup asks for a card before the trial "
    "\u2014 want the no-card flow sketch?"
)


def main() -> None:
    # Gate guard: UTF-8 text of 1-280 characters, under 40 words total.
    assert 1 <= len(ENTRY) <= 280, f"entry is {len(ENTRY)} chars, gate is 1-280"
    assert ENTRY.strip(), "entry must not be only white space"
    words = len(ENTRY.split())
    assert words < 40, f"entry is {words} words, limit is under 40"
    ENTRY.encode("utf-8")  # must be valid UTF-8

    for out_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(out_dir, exist_ok=True)
            path = os.path.join(out_dir, "entry.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(ENTRY)
            print(f"wrote {path} ({len(ENTRY)} chars, {words} words)")
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.txt to /output or ./output")


if __name__ == "__main__":
    main()
