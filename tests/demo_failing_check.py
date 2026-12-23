"""Demo: the pipeline stops loudly when the data is wrong.

Makes a throwaway copy of the raw files, spoils it on purpose (a city spelling
that the cleaning step has never seen, on 25 order rows), runs the real M1
pipeline on the copy, and shows that a named check fails and the run exits with
an error. Outputs go to the temporary folder, so the real outputs/ and
data/clean/ are not touched.

Run from the repo root:  python tests/demo_failing_check.py
Exit code 0 means the pipeline correctly REFUSED the spoiled data.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        raw = tmp / "raw"
        shutil.copytree(RAW, raw)

        # Spoil 25 rows: "Gurugram" becomes a spelling the mapping does not know.
        lines = (raw / "orders.csv").read_text(encoding="utf-8").splitlines(keepends=True)
        changed = 0
        for i, line in enumerate(lines):
            if changed < 25 and ",Gurugram," in line:
                lines[i] = line.replace(",Gurugram,", ",Gurgoan,", 1)
                changed += 1
        (raw / "orders.csv").write_text("".join(lines), encoding="utf-8")
        print(f"Spoiled {changed} rows: city 'Gurugram' -> 'Gurgoan' (a new spelling).")

        run = subprocess.run(
            [sys.executable, str(ROOT / "pipeline" / "run_m1.py"), "--raw-dir", str(raw),
             "--out-dir", str(tmp / "out"), "--clean-dir", str(tmp / "clean")],
            capture_output=True, text=True, cwd=ROOT)

        fails = [l for l in run.stdout.splitlines() if l.startswith("[FAIL]")]
        print(f"Pipeline exit code: {run.returncode}")
        for l in fails:
            print(l)
        if run.returncode != 0 and fails:
            print("OK: the pipeline refused the spoiled data and named the failing check(s).")
            return 0
        print("PROBLEM: the pipeline accepted spoiled data.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
