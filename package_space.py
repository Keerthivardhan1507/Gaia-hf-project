from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def package():
    root = Path(__file__).resolve().parent
    out = root / "results" / "space.zip"
    out.parent.mkdir(exist_ok=True)
    with ZipFile(out, "w", ZIP_DEFLATED) as archive:
        archive.write(root / "SPACE.md", "README.md")
        for name in ("agent.py", "evaluate.py", "app.py", "download_files.py", "submit.py",
                     "requirements.txt", "data/questions.json"):
            archive.write(root / name, name)
    with ZipFile(out) as archive:
        if archive.testzip():
            raise ValueError("Archive validation failed")
        print(archive.namelist())


if __name__ == "__main__":
    package()
