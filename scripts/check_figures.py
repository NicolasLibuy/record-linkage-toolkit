"""Run every notebook and compare the headline figures with docs/figures.json.

    python scripts/check_figures.py              run the notebooks, then check
    python scripts/check_figures.py --no-run     check the committed outputs only

The notebooks in the repository are not modified. Exit status 1 means that a notebook
failed, or that a figure in the text no longer matches the code.
"""
import json
import re
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]


def squeeze(text):
    """Collapse runs of spaces, so column widths do not matter."""
    return re.sub(r"\s+", " ", text)


def output_text(nb):
    parts = []
    for cell in nb.cells:
        for out in cell.get("outputs", []):
            parts.append(out.get("text", "") or out.get("data", {}).get("text/plain", ""))
    return squeeze("\n".join(parts))


def main():
    run = "--no-run" not in sys.argv
    problems, outputs = [], {}

    for path in sorted(ROOT.glob("content/*/nb*.ipynb")):
        key = path.name[:4]
        nb = nbformat.read(path, as_version=4)
        if run:
            from nbclient import NotebookClient
            try:
                NotebookClient(nb, timeout=1200, kernel_name="python3",
                               resources={"metadata": {"path": str(path.parent)}}).execute()
                print(f"{key}  ran")
            except Exception as error:
                problems.append(f"{key} failed: {str(error)[-800:]}")
                continue
        outputs[key] = output_text(nb)

    for fig in json.loads((ROOT / "docs/figures.json").read_text(encoding="utf-8"))["figures"]:
        if fig["notebook"] in outputs and squeeze(fig["output"]) not in outputs[fig["notebook"]]:
            problems.append(f"{fig['name']}: {fig['notebook']} no longer shows '{fig['output']}'")
        for chapter, text in fig["chapters"].items():
            if text not in (ROOT / chapter).read_text(encoding="utf-8"):
                problems.append(f"{fig['name']}: {chapter} does not contain '{text}'")

    print("\n".join(problems) if problems else "all figures agree")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
