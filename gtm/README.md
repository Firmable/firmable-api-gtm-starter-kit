<p align="center">
  <img src="assets/banner.png" alt="Firmable GTM recipes: 17 workflows" width="100%">
</p>

# Firmable GTM Recipes

Seventeen working sales and go-to-market workflows built on the [Firmable developer API](https://docs.firmable.com). Each recipe takes a list you already have, such as a CSV of account domains, calls Firmable's REST endpoints, applies rules you can read and change, and produces a report a salesperson can use.

Every recipe has a Python and a TypeScript implementation that produce the same results.

> **This is API code with no LLM integration.** The recipes call Firmable's REST endpoints directly and apply deterministic rules from their configuration. They do not call OpenAI, Anthropic or any other model provider, and they use no agent framework. Some Firmable Decisions tools use a decision model inside Firmable's service; each report names those tools.

Looking for examples that focus on one API instead? See the [decisions](../decisions), [tech-intelligence](../tech-intelligence) and [ai-adoption](../ai-adoption) folders.

## Table of contents

- [Recipes](#recipes)
- [Get started](#get-started)
- [Plan mode and live mode](#plan-mode-and-live-mode)
- [How a run works](#how-a-run-works)
- [Command-line options](#command-line-options)
- [Output files](#output-files)
- [Credits](#credits)
- [Interpreting the results](#interpreting-the-results)
- [Repository layout](#repository-layout)
- [Testing](#testing)
- [Documentation](#documentation)
- [Supported versions](#supported-versions)
- [Contributing and security](#contributing-and-security)

## Recipes

Each recipe folder has a README with inputs, rules, costs and commands, plus `python/README.md` and `typescript/README.md` for language-specific setup. The last column is the most credits a plan-mode run of the bundled example input could use. Your own list will cost more or less, and plan mode tells you before you spend anything.

### Qualify and research accounts

| Recipe | What it does | APIs | Example input, up to |
| - | - | - | - |
| [account-qualification](recipes/account-qualification) | Checks companies against your qualification criteria and keeps unknown answers visible | Company, Decisions | 3.96 credits |
| [tech-sales-opportunities](recipes/tech-sales-opportunities) | Finds technologies relevant to your integrations, competitors or services, with evidence | Tech Intel, Company | 16.8 credits |
| [ai-account-brief](recipes/ai-account-brief) | Turns AI adoption and technology data into a factual account brief | Company, AI Adoption, Tech Intel | 27 credits |
| [pre-call-account-pack](recipes/pre-call-account-pack) | Assembles company facts, contacts, technologies and checks before a call | Company, People search, People, Tech Intel, Decisions, AI Adoption (optional) | 28.92 credits |

### Find and check people

| Recipe | What it does | APIs | Example input, up to |
| - | - | - | - |
| [account-contact-finder](recipes/account-contact-finder) | Finds relevant people at your accounts | Company, People search, Decisions, People | 15.6 credits |
| [buying-committee-map](recipes/buying-committee-map) | Shows who fills each buying-committee role at an account and which roles have no one observed | Company, People search, Decisions | 9 credits |
| [champion-tracker](recipes/champion-tracker) | Finds people at your target accounts who used to work at your customers or other companies you name | Company, People search, Decisions, People (optional) | 4.2 credits |
| [contact-health-check](recipes/contact-health-check) | Reviews whether contacts still work where you think and whether their details are usable | People, Decisions | 2.72 credits |
| [new-role-outreach](recipes/new-role-outreach) | Finds contacts whose role changed inside your outreach window | People search, People, Decisions | 28.04 credits |

### Route, segment and clean up

| Recipe | What it does | APIs | Example input, up to |
| - | - | - | - |
| [territory-routing](recipes/territory-routing) | Assigns accounts to teams with ordered rules and a review queue | Company, Decisions (optional) | 4.32 credits |
| [inbound-lead-router](recipes/inbound-lead-router) | Routes an inbound lead from a work email or domain to a queue with ordered rules, in a batch or from a local server | Company, Decisions (optional), People (optional) | 5.32 credits |
| [campaign-audience-check](recipes/campaign-audience-check) | Checks accounts against one or more campaign audiences and says include, exclude or review | Decisions, Company (optional) | 0.48 credits |
| [ai-adoption-segmentation](recipes/ai-adoption-segmentation) | Assigns accounts to AI-related campaign segments with explained rules | AI Adoption, Tech Intel (optional), Decisions (optional) | 15.6 credits |
| [duplicate-account-review](recipes/duplicate-account-review) | Reviews candidate duplicate pairs and explains the evidence | Company, Decisions | 5.24 credits |
| [crm-enrichment](recipes/crm-enrichment) | Fills empty fields in a company or contact CSV and reports conflicts | Company, People | 4 credits |

### Monitor change

| Recipe | What it does | APIs | Example input, up to |
| - | - | - | - |
| [account-change-monitor](recipes/account-change-monitor) | Compares a new snapshot of your accounts with the previous one | Company, People, Tech Intel, AI Adoption | 19.6 credits |
| [expansion-signals](recipes/expansion-signals) | Flags accounts recorded in several countries, with several sites or with local teams, and assigns expansion tiers | Decisions, Company (optional) | 0.72 credits |

## Get started

You need Python 3.11 to 3.13 or Node.js 22 or 24. One language is enough. Use a separate Python environment for each folder of this repository: the `gtm` folder and the other three folders each ship their own copy of the shared client, and both copies install the Python module `firmable_client`.

```bash
git clone https://github.com/Firmable/firmable-api-gtm-starter-kit.git && cd firmable-api-gtm-starter-kit/gtm

# Python
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# TypeScript
npm ci && npm run build
```

Plan a run. Nothing is sent and no key is needed:

```bash
cd recipes/account-qualification
gtm-account-qualification --input examples/input.csv --config config.example.json --out out
# or
node typescript/dist/src/cli.js --input examples/input.csv --config config.example.json --out out
```

It prints the calls a live run could make and their upper-bound cost, and writes `out/plan.json`:

```text
account-qualification: 3 input row(s)
  GET /decisions         up to    1 request(s), up to 0 credits
  GET /company           up to    3 request(s), up to 3 credits
  POST /decisions        up to   12 request(s), up to 0.96 credits
Published estimate, upper bound: 3.96 credits
Reservation this code would hold, upper bound: 4.96 credits
```

To run it live:

1. Create a developer key at [platform.firmable.com](https://platform.firmable.com). See [docs/authentication.md](docs/authentication.md).
2. `export FIRMABLE_API_KEY=fbl_dev_...`, or copy `.env.example` to `.env` and load it in your shell. Never commit it.
3. Add `--live --max-credits N`, with N at least the reservation plan mode printed:

   ```bash
   gtm-account-qualification --input examples/input.csv --config config.example.json --out out --live --max-credits 5
   ```

4. Open `out/report.html` in a browser. Replace `examples/input.csv` with your own list.

## Plan mode and live mode

Every run is plan mode unless you add `--live`. There is no demo mode with sample data.

| | Plan mode (default) | Live mode |
| - | - | - |
| Calls the API | No | Yes |
| Needs a key | No | `FIRMABLE_API_KEY` |
| Spends credits | No | Up to `--max-credits` |
| Writes | `plan.json`: the calls and the most credits they could use | `report.html`, `results.csv` and `results.json` |

## How a run works

```mermaid
flowchart LR
    classDef input fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#0f172a
    classDef step fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#0f172a
    classDef plan fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#0f172a
    classDef api fill:#ccfbf1,stroke:#0d9488,stroke-width:1.5px,color:#0f172a
    classDef output fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#0f172a

    IN("<b>Input</b><br/>CSV or JSON of<br/>accounts or contacts<br/>+ config file"):::input
    V["<b>Validate</b><br/>Strict config,<br/>unique row ids"]:::step
    L{"<b>--live?</b>"}:::step
    PLAN("<b>plan.json</b><br/>Planned calls<br/>and max credits<br/>No API call, no key"):::plan
    BUD["<b>Credit budget</b><br/>Checked before<br/>every request"]:::step
    API[["<b>Firmable API</b><br/>Company, People,<br/>Decisions, Tech Intel,<br/>AI Adoption"]]:::api
    RULES["<b>Recipe rules</b><br/>Ordered, written in the config"]:::step
    OUT("<b>Results</b><br/>report.html<br/>results.csv<br/>results.json"):::output

    IN --> V --> L
    L -- "no (default)" --> PLAN
    L -- "yes" --> BUD --> API --> RULES --> OUT
```

Everything except the API call runs on your machine. The shared client sits behind the budget check. It uses a fixed base URL, a bearer key from the environment and an explicit timeout. It never retries and refuses redirects. A per-run cache answers repeat requests, so duplicate input rows do not cost twice. Every request, including refused, failed and cached ones, goes to a ledger without the key. Details: [docs/architecture.md](docs/architecture.md).

## Command-line options

Every recipe takes the same options. The command is `gtm-<recipe>`, for example `gtm-account-qualification`. The TypeScript equivalent is `node typescript/dist/src/cli.js` inside the recipe folder.

| Option | Required | Meaning |
| - | - | - |
| `--input` | Yes | CSV or JSON input file |
| `--config` | Yes | JSON configuration file. Unknown keys are rejected. |
| `--out` | No | Output folder. Default `out`. |
| `--live` | No | Call the Firmable API and spend credits. Without it the run is plan mode. |
| `--max-credits` | With `--live` | Credit limit for the run |
| `--timeout` | No | Seconds to wait for each response |

`inbound-lead-router` also has a `serve` command, a small local server that routes one lead at a time. It is an example for your own machine, with no authentication. See its [README](recipes/inbound-lead-router).

## Output files

| File | For | Contents |
| - | - | - |
| `report.html` | People | A readable report. Open it in a browser. |
| `results.csv` | Spreadsheets | One row per input row, in input order. |
| `results.json` | Code and audit | Everything, including the request and response ledger. |
| `plan.json` | Plan mode | The calls a live run could make and the most credits they could use. |

See [docs/understanding-results.md](docs/understanding-results.md).

## Credits

- Live runs spend developer credits. Search and listing decision tools are free; profiles, Decisions answers, Tech Intel and AI Adoption are charged. Prices are in [docs/credits-and-pricing.md](docs/credits-and-pricing.md).
- `--max-credits` is a limit enforced by this code before each request. It is not a cap on your Firmable account.
- A timeout or server error on a paid call may still have been charged. Reports count these separately. Nothing is retried automatically.
- New developer accounts get 100 free credits, and 40 more on the 1st of each month.

## Interpreting the results

- `unknown` means Firmable does not hold the fact. It is never treated as no.
- Not observed in the retrieved data does not mean it does not exist.
- A detected technology, an AI adoption level or a new role does not prove buying intent.
- Recipes flag data problems they can detect. They do not correct upstream data.

## Repository layout

```text
gtm/
├── recipes/<name>/
│   ├── README.md               question, inputs, endpoints, rules, cost, commands
│   ├── config.example.json     the rules you can change
│   ├── examples/input.csv      sample input
│   ├── curl/requests.sh        the underlying requests, with curl
│   ├── python/                 package gtm-<name>
│   └── typescript/             package gtm-<name>
├── shared/
│   ├── python/                 firmable-api-client: client, budget, ledger, pricing, io, report, cli
│   └── typescript/             the same modules in TypeScript, linked with npm workspaces
├── tests/
│   ├── fixtures/<name>/        synthetic scenarios shared by both languages
│   ├── parity/                 checks Python and TypeScript produce the same results
│   └── smoke/                  runs every documented plan-mode command
├── docs/                       getting started, authentication, credits, API, results, architecture
├── assets/banner.png           README banner
└── .env.example                FIRMABLE_API_KEY placeholder
```

## Testing

Every test runs offline with synthetic fixtures. No test calls the Firmable API or needs a key, and CI runs the same commands.

```bash
pytest -q shared/python/tests recipes/*/python/tests   # Python unit and recipe tests
npm test                                               # TypeScript build, type check and tests
python tests/parity/run_parity.py                      # Python and TypeScript produce the same results
python tests/smoke/plan_all.py                         # every documented plan-mode command runs in both languages
```

See [docs/testing.md](docs/testing.md).

## Documentation

- [Getting started](docs/getting-started.md)
- [Authentication](docs/authentication.md)
- [Credits and pricing](docs/credits-and-pricing.md)
- [API reference](docs/api-reference.md)
- [Understanding results](docs/understanding-results.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Architecture](docs/architecture.md)
- [Testing](docs/testing.md)
- [Using the shared client](docs/using-the-client.md)

## Supported versions

| Runtime | Versions tested in CI |
| - | - |
| Python | 3.11, 3.12, 3.13 |
| Node.js | 22, 24 |

## Contributing and security

See [CONTRIBUTING.md](../CONTRIBUTING.md) and [SECURITY.md](../SECURITY.md).
