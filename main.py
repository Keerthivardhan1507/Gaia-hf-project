import argparse
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def main():
    parser = argparse.ArgumentParser(description="Inspect saved GAIA course questions offline")
    parser.add_argument("--show", type=int, metavar="N", help="Print question N, starting at 1")
    args = parser.parse_args()
    try:
        questions = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        parser.error("Missing data/questions.json. Run uv run inspect_gaia.py from the project root.")
    except ValueError as error:
        parser.error(f"Cannot read questions.json as UTF-8 JSON ({error})")

    if args.show is not None and not 1 <= args.show <= len(questions):
        parser.error(f"Choose a question from 1 to {len(questions)}")

    print(f"{len(questions)} questions")
    missing = 0
    for number, item in enumerate(questions, 1):
        name = item.get("file_name")
        attachment = ""
        if name:
            present = (DATA / "attachments" / Path(name).name).is_file()
            missing += int(not present)
            attachment = f"  [{'found' if present else 'missing'}] {name}"
        if args.show in (None, number):
            print(f"{number:2}. {item['task_id']}{attachment}")
            if args.show is not None:
                print(item["question"])
    print(f"Missing attachments across all questions: {missing}")


if __name__ == "__main__":
    main()
