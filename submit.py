import argparse
import json
import re

import requests

from evaluate import questions, record, status

API = "https://agents-course-unit4-scoring.hf.space"


def candidates(items, exclude=()):
    answers = []
    seen = set()
    for number, item in enumerate(items, 1):
        if number in exclude:
            continue
        task = item["task_id"]
        if task in seen:
            raise ValueError("Duplicate task ID")
        seen.add(task)
        row = record(item)
        if status(item) != "Ready" or not row["answer"]:
            continue
        answer = row["answer"].strip()
        if (row.get("mode") != "independent" or not answer or
                answer.upper().startswith(("UNKNOWN", "SEARCH ", "FINAL ANSWER"))):
            raise ValueError("Invalid candidate for " + task)
        answers.append(dict(task_id=task, submitted_answer=answer))
    return answers


def main():
    parser = argparse.ArgumentParser(description="Preview independent answers by default")
    parser.add_argument("--space", help="Hugging Face username/space")
    parser.add_argument("--send", action="store_true")
    parser.add_argument("--exclude", nargs="+", type=int, default=[], help="Question numbers to withhold")
    args = parser.parse_args()
    items = questions()
    answers = candidates(items, args.exclude)
    print(json.dumps(answers, indent=2))
    if not args.send:
        return
    if not answers or not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", args.space or ""):
        parser.error("Provide --space username/space and generate answers first")
    code = "https://huggingface.co/spaces/" + args.space + "/tree/main"
    requests.get(code, timeout=20).raise_for_status()
    live = requests.get(API + "/questions", timeout=30)
    live.raise_for_status()
    if {i["task_id"]: i["question"] for i in live.json()} != {i["task_id"]: i["question"] for i in items}:
        parser.error("Live questions differ from local data")
    payload = dict(username=args.space.split("/")[0], agent_code=code, answers=answers)
    response = requests.post(API + "/submit", json=payload, timeout=90)
    response.raise_for_status()
    print(response.json())


if __name__ == "__main__":
    main()
