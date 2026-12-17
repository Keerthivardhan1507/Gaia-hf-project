import argparse
import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

from agent import solve
from download_files import DATA, FILES, questions, supported

RUN = DATA.parent / "results" / "independent-v2"
load_dotenv(DATA.parent / ".env")


def status(item):
    if not supported(item):
        return "Media skipped"
    name = item.get("file_name")
    if name and not (FILES / Path(name).name).is_file():
        return "File missing"
    return "Ready"


def validate(result):
    answer = result["answer"]
    if not answer:
        return result
    question = result["question"].lower()
    if (("award number" in question and not re.fullmatch(r"[A-Za-z0-9-]+", answer))
            or ("ioc country code" in question and not re.fullmatch(r"[A-Z]{3}", answer))
            or ("without abbreviations" in question and "." in answer)
            or ("only the first name" in question and len(answer.split()) != 1)):
        return dict(result, status="Format review", rejected=answer, answer="")
    return result


def record(item):
    path = RUN / (Path(item["task_id"]).name + ".json")
    if path.exists():
        result = json.loads(path.read_text(encoding="utf-8"))
        if (result.get("mode") == "independent" and result.get("task_id") == item["task_id"]
                and result.get("question") == item["question"]):
            return validate(result)
    return {"answer": "", "status": status(item), "trace": []}


def run_one(item):
    if status(item) != "Ready":
        return record(item)
    if not os.getenv("GROQ_API_KEY"):
        raise ValueError("Set GROQ_API_KEY")
    trace = []
    answer = solve(item, trace=trace)
    if not answer or answer.upper() == "UNKNOWN":
        answer = ""
    result = dict(mode="independent", task_id=item["task_id"], question=item["question"],
                  answer=answer, status="Candidate" if answer else "Unresolved", trace=trace)
    RUN.mkdir(parents=True, exist_ok=True)
    path = RUN / (Path(item["task_id"]).name + ".json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=2), encoding="utf-8")
    tmp.replace(path)
    return validate(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    items = questions()
    for n, item in enumerate(items, 1):
        row = record(item)
        if args.run and not row["answer"] and status(item) == "Ready":
            try:
                row = run_one(item)
            except requests.HTTPError as exc:
                print(n, "HTTP", exc.response.status_code)
                if exc.response.status_code in (401, 403, 429):
                    break
                continue
            except requests.RequestException as exc:
                print(n, type(exc).__name__)
                continue
        print(n, row["status"], ascii(row["answer"]))
    print(sum(bool(record(i)["answer"]) for i in items), "candidates out of", len(items))


if __name__ == "__main__":
    main()
