# Contributing

## Ground rules

- Recipes call the Firmable REST API directly. Do not add LLM, agent-framework or generative-AI dependencies.
- Business rules are deterministic and written in configuration or code, not inferred.
- Keep `yes`, `no` and `unknown` distinct. Unknown is never treated as no.
- Every recipe has a Python and a TypeScript implementation that produce the same `results.json`, `results.csv` and Markdown files for the same input. A change to one language needs the same change in the other.
- Fixtures are synthetic. Use `.example` domains, IDs such as `f900000000001` and fictional names. Never commit real API responses that contain personal or customer data.
- Do not add runtime dependencies without a strong reason. The shared clients use only the standard library and Node built-ins.

## Set up

The repository has four folders: `gtm`, `decisions`, `tech-intelligence` and `ai-adoption`. Each installs and tests on its own. Work inside the folder you are changing, with a separate Python environment for each folder.

```bash
cd decisions   # or gtm, tech-intelligence, ai-adoption
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
npm ci
npm run build
```

## Before opening a pull request

```bash
pytest -q shared/python/tests recipes/*/python/tests
npm test
python tests/parity/run_parity.py
python tests/smoke/plan_all.py
```

Run these from the folder you changed. All four must pass. CI runs the same commands in every folder without an API key.

## Adding a recipe

Add a recipe to the folder whose API it uses most. Copy the structure of an existing recipe in that folder, such as `gtm/recipes/account-qualification` or `decisions/recipes/company-fact-brief`. See that folder's `docs/architecture.md` and `docs/testing.md`. Add a `tests/fixtures/<name>/` folder, keep the console script name in `python/pyproject.toml` identical to the `bin` name in `typescript/package.json`, add the recipe to the folder's `requirements-dev.txt`, its `tsconfig.json` references and the table in its README, and update the recipe counts in the root README (banner alt text, Folders table and repository layout tree).

## Writing style

Australian English. Plain, factual sentences. Say whether a behaviour is built, proposed or undecided.
