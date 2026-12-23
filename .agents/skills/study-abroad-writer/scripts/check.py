"""Check final plain-text fields locally. No applicant text is printed."""
import argparse
import re
from collections import Counter
from pathlib import Path


def read_text(path):
    return path.read_text(encoding="utf-8-sig").strip()


def issues(text):
    if not text:
        yield "empty field"
    if re.search(r"\b(?:TODO|TBD|FIXME|XXX+)\b|\*{3,}|_{3,}|\{\{.*?\}\}|\[(?:insert|enter|name|date|amount|university|applicant|course|address|your)\b.*?\]", text, re.I):
        yield "possible placeholder"
    if re.search(r"(?i)\b(?:as an AI language model|here is the revised|replace this with)\b", text):
        yield "possible drafting note"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--max-words", type=int)
    parser.add_argument("--min-chars", type=int)
    parser.add_argument("--max-chars", type=int)
    parser.add_argument("--total-chars", type=int)
    args = parser.parse_args()
    failed = False
    total = 0
    seen = Counter()
    for index, path in enumerate(args.files, 1):
        text = read_text(path)
        words, chars = len(text.split()), len(text)
        total += chars
        print(f"Field {index} | {words} words | {chars} characters")
        errors = list(issues(text))
        if args.max_words is not None and words > args.max_words:
            errors.append("above word cap")
        if args.min_chars is not None and chars < args.min_chars:
            errors.append("below character minimum")
        if args.max_chars is not None and chars > args.max_chars:
            errors.append("above character cap")
        for error in errors:
            print("Check:", error)
            failed = True
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text.casefold()):
            if len(sentence.split()) >= 6:
                seen[" ".join(sentence.split())] += 1
    print(f"Total | {total} characters")
    if args.total_chars is not None and total > args.total_chars:
        print("Check: above combined character cap")
        failed = True
    repeats = sum(n > 1 for n in seen.values())
    if repeats:
        print(f"Review {repeats} repeated sentence(s) across the text")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
