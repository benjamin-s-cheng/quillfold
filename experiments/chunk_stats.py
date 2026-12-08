"""Print how the current notes split. I run this after editing a note."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from quillfold.pipeline import load_notes


def main():
    chunks = load_notes()
    print("%d chunks" % len(chunks))
    for chunk in chunks:
        words = len(chunk["body"].split())
        print("%-16s %-16s %3d words" % (chunk["source"], chunk["heading"], words))


if __name__ == "__main__":
    main()
