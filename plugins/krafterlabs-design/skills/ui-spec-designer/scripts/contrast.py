#!/usr/bin/env python3
"""WCAG contrast of two hex colours, so nobody computes it by hand.

  contrast.py <fg> <bg> [--min 4.5]     prints the ratio; exit 1 if below --min (default 4.5)

Use 4.5 for body text, 3 for large text and UI parts. Stdlib only.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import HEX, contrast  # noqa: E402


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    mn = 4.5
    if "--min" in argv:
        try:
            mn = float(argv[argv.index("--min") + 1])
            args = [a for a in args if a != argv[argv.index("--min") + 1]]
        except (IndexError, ValueError):
            print("error: --min needs a number", file=sys.stderr)
            return 2
    if len(args) != 2 or not all(HEX.match(a) for a in args):
        print(__doc__)
        return 2
    r = contrast(args[0], args[1])
    print(f"{r:.2f}:1 {'PASS' if r >= mn else 'FAIL'} (min {mn:g})")
    return 0 if r >= mn else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
