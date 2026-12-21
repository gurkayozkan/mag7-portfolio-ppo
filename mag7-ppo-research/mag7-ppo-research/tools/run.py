"""Run the study in the active Python environment without overwriting its source."""
import argparse
import shutil
import subprocess
import sys
from datetime import datetime

from verify import ROOT, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", action="store_true", help="open a working copy in JupyterLab")
    args = parser.parse_args()
    verify()
    source = ROOT / "Mag7_PPO.ipynb"
    if args.lab:
        copy = ROOT / "Mag7_PPO.local.ipynb"
        if not copy.exists():
            shutil.copyfile(source, copy)
        else:
            print("Reopening your existing local copy.", flush=True)
        subprocess.run([sys.executable, "-m", "jupyterlab", copy.name], cwd=ROOT, check=True)
        return
    folder = ROOT / "runs" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    destination = folder / source.name
    subprocess.run([
        sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute",
        "--ExecutePreprocessor.timeout=1800", "--output", str(destination), source.name,
    ], cwd=ROOT, check=True)
    verify()
    print(f"Completed study: {destination}")


if __name__ == "__main__":
    main()
