<p align="center">
  <img src="assets/banner.png" alt="Firmable API starter kit: 32 recipes" width="100%">
</p>

# Firmable API Starter Kit

Working code that calls the [Firmable developer API](https://docs.firmable.com). Each recipe takes a list you already have, such as a CSV of company domains, calls Firmable's REST endpoints, applies rules you can read and change, and writes a report.

Every recipe has a Python and a TypeScript implementation that produce the same results.

> **This is API code with no LLM integration.** The recipes call Firmable's REST endpoints directly with an API key. They do not call OpenAI, Anthropic or any other model provider, and they use no agent framework. To use Firmable from Claude, ChatGPT or another AI assistant instead, see the [Firmable MCP docs](https://docs.firmable.com/mcp/overview).

## Table of contents

- [Folders](#folders)
- [Get started](#get-started)
- [Plan mode and live mode](#plan-mode-and-live-mode)
- [Interpreting the results](#interpreting-the-results)
- [Repository layout](#repository-layout)
- [Testing](#testing)
- [Supported versions](#supported-versions)
- [Contributing and security](#contributing-and-security)
- [License](#license)

## Folders

| Folder | Recipes | For | APIs |
| - | - | - | - |
| [gtm](gtm) | 17 | Sales and go-to-market workflows: qualification, enrichment, routing, contact finding, account packs | Company, People, Decisions, Tech Intelligence, AI Adoption |
| [decisions](decisions) | 5 | Yes or no questions across a list of companies, with the reason, source and date behind each answer | Decisions |
| [tech-intelligence](tech-intelligence) | 5 | The technologies observed at a list of companies, which appear together, and tiers and talking points from them | Tech Intelligence |
| [ai-adoption](ai-adoption) | 5 | AI adoption levels, areas and momentum across a list of companies, with briefs and outreach angles | AI Adoption |

The `decisions`, `tech-intelligence` and `ai-adoption` folders each focus on one API. Each has a flagship research example with an interactive explorer page, two research examples and two sales examples. The `gtm` folder combines several APIs in each recipe.

## Get started

You need Python 3.11 to 3.13 or Node.js 22 or 24. One language is enough. Pick a folder and work inside it:

```bash
git clone https://github.com/Firmable/firmable-api-gtm-starter-kit.git
cd firmable-api-gtm-starter-kit/decisions   # or gtm, tech-intelligence, ai-adoption

# Python
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# TypeScript
npm ci && npm run build
```

Then follow that folder's README. Each folder installs on its own, with its own `requirements-dev.txt` and `package.json`.

**Use a separate Python environment for each folder.** The `gtm` folder and the other three folders each ship their own copy of the shared client, and both copies install the Python module `firmable_client`. Installing two folders into one environment makes one overwrite the other.

CSV header names are matched after trimming surrounding whitespace, but remain case-sensitive. Blank lines are skipped; a quoted empty cell is kept as an input row and validated against the recipe’s required columns.

## Plan mode and live mode

Every run is plan mode unless you add `--live`. Plan mode checks the input and configuration and shows the calls and the most credits a live run could use. It makes no API call and needs no key.

| | Plan mode (default) | Live mode |
| - | - | - |
| Calls the API | No | Yes |
| Needs a key | No | `FIRMABLE_API_KEY` |
| Spends credits | No | Up to `--max-credits` |
| Writes | `plan.json` | `report.html`, `results.csv` and `results.json` |

A live run needs a developer key from [platform.firmable.com](https://platform.firmable.com) in `FIRMABLE_API_KEY`, and `--max-credits N` to cap what the run can spend. `--max-credits` is enforced by this code before each request. It is not a cap on your Firmable account.

## Interpreting the results

- Every count applies to the companies in your input file. It does not describe a market, sector or population.
- `unknown` means Firmable does not hold the fact. It is never treated as no.
- Not observed in the retrieved data does not mean it does not exist.
- A detected technology, an AI adoption level or a new role does not prove buying intent.
- Run outputs can hold personal data. `out/` folders are ignored by git; keep them out of commits.

## Repository layout

```text
firmable-api-gtm-starter-kit/
├── gtm/                    17 recipes that combine several APIs
├── decisions/              5 recipes on the Decisions API
├── tech-intelligence/      5 recipes on the Tech Intelligence API
├── ai-adoption/            5 recipes on the AI Adoption API
├── assets/banner.png       README banner
├── .github/                CI workflow, issue templates, pull request template
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
└── .gitignore
```

Each folder has the same structure:

```text
<folder>/
├── recipes/<name>/         README, config.example.json, examples, curl requests, python/, typescript/
├── shared/                 the shared client, in python/ and typescript/
├── tests/                  fixtures, parity checks and plan-mode smoke tests
├── docs/                   getting started, authentication, credits, API, results, architecture
├── assets/banner.png       folder README banner
└── .env.example            FIRMABLE_API_KEY placeholder
```

## Testing

Every test runs offline with synthetic fixtures. No test calls the Firmable API or needs a key. CI runs the same commands in every folder.

```bash
cd decisions   # or gtm, tech-intelligence, ai-adoption
pytest -q shared/python/tests recipes/*/python/tests   # Python unit and recipe tests
npm test                                               # TypeScript build, type check and tests
python tests/parity/run_parity.py                      # Python and TypeScript produce the same results
python tests/smoke/plan_all.py                         # every documented plan-mode command runs in both languages
```

## Supported versions

| Runtime | Versions tested in CI |
| - | - |
| Python | 3.11, 3.12, 3.13 |
| Node.js | 22, 24 |

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
