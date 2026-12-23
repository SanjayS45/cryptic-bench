# Cryptic Bench 1.0

[Interactive results](https://sanjays45.github.io/cryptic-bench/) · [Research paper (PDF)](https://sanjays45.github.io/cryptic-bench/paper.pdf) · [Recorded runs](runs/)

How often can small language models solve a daily cryptic clue? We tested three Qwen3 models, a dictionary solver and a hybrid across 28 consecutive Minute Cryptic puzzles. The hybrid and dictionary solver each solved 2 on the first guess and 6 with hints. This pilot does not evaluate frontier models.

## Project guide

Independent research pilot, 23 December 2026. Run commands from this directory with Python 3.10+. Use Python 3.13 on Apple Silicon for MLX. The code ZIP contains recorded outputs with spoilers and a reconstruction script. Only the docs folder is intended for web hosting.

## Verify the released pilot

If archive.json is absent, run `python3 archive.py` once with curl available. This makes 28 spaced requests to public dated Crypticle pages. It may stop if the source changes. Use the material subject to the source's terms. Do not upload the reconstructed clue file with the site. The reconstructed file stays local and is excluded from version control.

    python3 -m unittest
    python3 audit.py archive.json verified.js runs/hybrid.json runs/lex.json runs/4.json runs/1.7.json runs/0.6.json

The auditor checks ordered IDs, data hashes, attempt counts, exact matches, length flags and summaries against raw guesses. It prints two-sided exact McNemar comparisons (first and final) and emits a browser data file. The website uses this exact order in docs/data.js. When changing the roster update names and types in app.js, the fixed labels and narrative in index.html and the paper. Use the audit command before publishing. The script checks scoring consistency, not the authenticity of submitted traces.

## Run models or agents

Set BENCH_KEY in the environment for authenticated APIs. Select only an endpoint you trust to receive the key and puzzle text. These commands use one fresh user message per attempt. Each full pilot costs up to 84 model calls. Never expose a credential in site files.

    python3 bench.py MODEL_ID result.json --url https://YOUR-HOST/v1/chat/completions --revision SNAPSHOT
    python3 completion.py MODEL_ID reasoning.json --budget 4096
    python3 audit.py archive.json comparison.js result.json reasoning.json

bench.py uses temperature zero and max_tokens (48 by default). Pass --turns 1 for an unaided-only run. completion.py uses max_completion_tokens, provider sampling defaults and records returned usage, model and finish reason. Both default to the OpenAI chat completions URL. Use --url for a compatible model or agent server. A submitted agent may implement its own tools behind the same HTTP interface. Isolate it from files, network search, source dates and keys. Disclose tools, compute, sampling, snapshot and retrieval separately. Compare only matched budgets and tracks. A transport failure stops the run and leaves a .partial file. Diagnose it, then restart with a fresh output path. An empty model answer counts as a miss.

For custom test sets pass --data private.json containing a JSON list of objects with id, clue, enum (string), answer and source (URL for audit export). Use separate development and held-out sets, distinct normalized answers and independent key review. Do not include dates or answers in clue text. A run file includes metadata, ordered records and stats. Each record has id and attempts with raw, seconds, length_ok and correct. To integrate Python agents, pass a callable that receives only the prompt string and returns one answer to bench.play. Run untrusted code in a separate environment.

## Reproduce local systems

    python3 -m pip install -r requirements-mlx.txt
    python3 models.py 4 local4
    python3 bench.py mlx-community/Qwen3-4B-Instruct-2507-4bit new4.json --mlx local4 --revision 50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b
    python3 lexicon.py archive.json newlex.json /usr/share/dict/web2 /usr/share/dict/web2a
    python3 hybrid.py local4 50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b newhybrid.json /usr/share/dict/web2 /usr/share/dict/web2a

For smaller models substitute 0.6 or 1.7 in models.py and copy model and revision from the corresponding run metadata. Give each snapshot a separate directory. Check dictionary SHA-256 values against runs/lex.json. Other word lists change the task. Tokens and timing may vary with library and hardware. MLX generation uses its default greedy sampler, with thinking disabled in the chat template. Prompt logic and normalization live in bench.py. The primary metric is cumulative[0], the assisted metric cumulative[2]. Any valid ASCII-letter response with the correct total number of letters passes the length diagnostic, even if nonsensical. Word boundaries are ignored.

## Sources

[Minute Cryptic](https://www.minutecryptic.com/) is the original game. [Crypticle](https://crypticle.org/minute-cryptic/archive/) supplies the public transcriptions used as keys. Each answer is linked from the scorecard. No affiliation or endorsement. The website replays stored records locally. No server or analytics required.

## Website and paper

GitHub Pages serves docs/ from main. Preview with `python3 -m http.server 8000 --directory docs`. To regenerate the pilot paper, install reportlab and run `python3 paper.py`. The manuscript contains fixed analysis text and tables. Update them before publishing new runs.
