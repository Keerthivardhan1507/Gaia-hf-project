import json
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile
from huggingface_hub import get_token

import requests

DATA = Path(__file__).resolve().parent / "data"
FILES = DATA / "attachments"


def supported(item):
    return Path(item.get("file_name") or "").suffix.lower() in {"", ".py", ".xlsx"} and "youtu" not in item["question"].lower()


def questions():
    return json.loads((DATA / "questions.json").read_text(encoding="utf-8"))


def download():
    FILES.mkdir(exist_ok=True)
    for item in questions():
        name = item.get("file_name")
        if not name or not supported(item):
            continue
        path = FILES / Path(name).name
        if path.exists():
            print("Already saved", path.name)
            continue
        task = quote(item["task_id"], safe="")
        response = requests.get(f"https://agents-course-unit4-scoring.hf.space/files/{task}", timeout=45)
        if response.status_code == 404:
            token = get_token()
            response = requests.get(
                "https://huggingface.co/datasets/gaia-benchmark/GAIA/resolve/main/2023/validation/" + quote(path.name),
                headers={"Authorization": f"Bearer {token}"} if token else {}, timeout=45)
        if not response.ok:
            print(name, "HTTP", response.status_code, response.headers.get("X-Error-Code", ""))
            continue
        if path.suffix == ".py":
            compile(response.content, name, "exec")  # Syntax check only
            if not response.content.strip():
                raise ValueError("Empty source")
        else:
            from io import BytesIO
            with ZipFile(BytesIO(response.content)) as workbook:
                if "xl/workbook.xml" not in workbook.namelist():
                    raise ValueError("Invalid workbook")
        path.write_bytes(response.content)
        print("Saved", name, len(response.content))


if __name__ == "__main__":
    download()
