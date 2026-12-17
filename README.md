# GAIA question explorer

Run these commands in the project directory with uv and Python 3.13.

```powershell
uv sync --locked
uv run main.py
uv run main.py --show 1
```

The viewer reads `data/questions.json` locally. Use the number beside a task ID
to display its full question. Place supporting files in `data/attachments/`
using the listed filenames. The viewer checks for files without executing them.

## Data sources

- `uv run inspect_gaia.py` fetches the Agents Course questions and **overwrites**
  `data/questions.json`. It saves question metadata only.
- `uv run download_gaia.py` loads the separate Hugging Face GAIA 2023 Level 1
  validation split and prints its schema. It may require dataset access and
  authentication. It leaves the course JSON unchanged.


## Groq text agent

Run uv run agent.py to list eligible tasks offline. The agent skips YouTube,
audio and images. Run uv run download_files.py for the Python and Excel files.
If the course API returns 404, the script tries the gated GAIA validation
dataset. Request access at https://huggingface.co/datasets/gaia-benchmark/GAIA
and run uv run hf auth login with an approved account before retrying.

Copy .env.example to .env if missing and enter your Groq key locally.
Run uv run agent.py --run 3 for a single test, then uv run agent.py --all.
These commands send questions and eligible file contents to Groq and may
send model-generated queries to web search providers. Each task allows
up to four Groq calls and three lookups. Review results/*.json before
submission. Batch runs skip saved answers. A single run can replace one.
No automatic submission or scoring is included. Run uv run python -m unittest
for offline checks.

For a separate assisted run, use `uv run agent.py --all --evidence results/research.txt`.
The file is a JSON object mapping task IDs to manually researched text.
Only listed tasks run. Notes go to Groq. Outputs stay in results/assisted/
and should be kept separate from independent benchmark scores.


## Independent evaluation and deployment

Use `uv run evaluate.py --run` to resume independent evaluation. Run without
the flag to inspect progress offline. The independent runner uses only
`results/independent-v2/`. The original and assisted files are excluded.
Research traces show retrieved text, not proof of correctness. Check the
question, date and requested answer format before publishing.

Launch locally with `uv run app.py`. The selected question button replaces
that task's independent record. The batch button skips existing candidates.
Use `uv run submit.py` for an offline preview.

Build with `uv run package_space.py`. Extract results/space.zip into a
public Gradio Space under your username. Only the allowlisted files in
that archive belong in the Space. Set GROQ_API_KEY and APP_PASSWORD as
Space secrets, and GROQ_MODEL if changing models. Login is owner with
the configured password. Public source remains visible. Space runs are
separate from local runs and storage can reset.

After reviewing local answers and verifying your public Space, the explicit
command `uv run submit.py --space USER/SPACE --send` sends the local candidates
to the course leaderboard. This action publishes under USER. Do not include
assisted answers. Only the official scorer determines the score.
Use `--exclude 11` on both preview and send to omit question 11 if review shows an incorrect answer. Recheck exclusions after rerunning.
