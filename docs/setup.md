# Run the study

[Overview](../README.md) · [Executed notebook](../Mag7_PPO.ipynb) · [Data and method](method.md)

For a quick review, open the notebook on GitHub and scroll to section 6. The saved tables and charts are included. If GitHub cannot render the preview, download the ZIP, extract it and open [Mag7_PPO.html](Mag7_PPO.html) in a browser. The exported tables and figures are embedded. Some mathematical typesetting may require an internet connection.

## Choose a route

| Goal | Where to start | What you get |
|---|---|---|
| Check the published numbers | Run `python tools/review.py` from the project root | A comparison using rounded report data, no training |
| Rerun on GitHub | **Actions → Verify research archive → Run workflow**, check **Train all policies** and run on `main` | Download **executed-study** from the completed run |
| Use a browser notebook | **Code → Codespaces → Create codespace on main** | A Linux workspace with Python 3.13 and the included dependencies |
| Match the recorded Python version | Install locally below | A CPU environment with Python 3.13.9 |

GitHub-hosted runs require the corresponding feature and account permissions. Usage may count toward your GitHub quota. Pushes and pull requests run only the quick integrity and summary checks. In Codespaces, wait for setup to complete and use the terminal commands under **Start a run**. Stop the codespace when finished.

## Install locally

Use **Code → Download ZIP** and extract it, or copy the HTTPS address from **Code** and clone it with Git. Open a terminal in the directory containing `Mag7_PPO.ipynb`, `requirements.txt` and `data/`. Install [Python 3.13.9](https://www.python.org/downloads/release/python-3139/) for the closest match to the study.

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```

If activation is restricted, use `.venv\Scripts\python.exe` in place of `python` in every command below.

**macOS or Linux**

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

**All platforms**

```bash
python -m pip install --upgrade pip
```

On Linux or Windows, install the CPU wheel first to avoid downloading GPU libraries. On macOS skip this command and let the requirements file install PyTorch.

```bash
python -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
```

Complete the installation and verify the frozen inputs.

```bash
python -m pip install -r requirements.txt
python -m pip check
python tools/verify.py
```

The [requirements](../requirements.txt) pin the research dependencies and add JupyterLab. The notebook sets PyTorch to one CPU thread. No external data service is needed after installation.

## Start a run

**Full run** — From the root, execute the following command. Allow several minutes for 110 fits, the bootstrap and SHAP calculations. The duration depends on CPU speed. Each run creates a separate `runs/<timestamp>/Mag7_PPO.ipynb`. The trained policies live in kernel memory. The output notebook stores the analysis and plots.

```bash
python tools/run.py
```

**Interactive run** — Open a working copy, select the environment's Python kernel and choose **Kernel → Restart Kernel and Run All Cells**. Reopening the command preserves local edits. Rename the local copy if you want a fresh one. Codespaces users can follow the Jupyter server link through the forwarded port or open a duplicate of the notebook in the built-in editor.

```bash
python tools/run.py --lab
```

## Check your results

| Checkpoint | Expected result |
|---|---|
| §1 | 10 files and 619 aligned weekly rows |
| §§5–6 | Macro selected, 145.37% cumulative net return versus 135.64% for equal weight |
| §8 | Four-week block Sharpe gap +0.0606, 95% interval [−0.0128, +0.1286] |
| §9 | 113 orders checked, 64 combinations per order |
| §10 | Gross attribution totals 3.927 basis points per week including the reference |

Small numerical differences can arise across platforms. For larger differences check the interpreter with `python -c "import sys; print(sys.executable)"`, then run `python -m pip check` and `python tools/verify.py`. If an input fails verification, restore the original file from the ZIP. Opening and saving CSVs in spreadsheet software can change their bytes. For missing modules inside Jupyter, confirm the selected kernel belongs to the same environment.

## Optional data reconstruction

The [preparation script](../data/prepare_model2_data.py) documents how the three derived input files were built. The seven price histories are already supplied. For a source refresh, use a separate clean copy of the repository with the same environment. These commands contact external providers and replace the derived CSVs.

```bash
python data/prepare_model2_data.py data/.history --download
python data/prepare_model2_data.py data/.history --margin
python data/prepare_model2_data.py data/.replay --forward --download
```

Provider formats, availability and revisions may change. Keep refreshed data separate from the frozen study. The verification tool will flag any changed inputs. The optional EPS mode is outside the reported design.

## Reproduction record

A Linux CPU rerun on Python 3.13.9 completed all 15 code cells. Macro PPO returned 145.368% and equal weighting returned 135.643%. The four-week bootstrap reproduced the +0.0606 Sharpe gap and [−0.0128, +0.1286] interval. The gross SHAP decomposition reconciled to 3.927 bp per holding week.

Compared with the saved notebook, several displayed fee totals differed by at most $0.006. The lower bound for the annual mean difference in the two-week sensitivity check was −0.0796 pp instead of −0.0797 pp. These differences leave the main comparison unchanged. The original executed notebook remains the reference.
