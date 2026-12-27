# Use the shared Firmable client

The GTM recipes use the shared Python package `firmable_client` and the TypeScript workspace package `firmable-gtm-client`. This guide uses the copies in this repo. They are available to the recipes and examples here as part of the [local setup](getting-started.md).

## Run the offline examples

From `gtm`, install the [development dependencies](testing.md), then run either example. Both commands use a synthetic company profile and a fixture Decisions response. They never contact Firmable in this mode.

```sh
python docs/examples/client_quickstart.py
node docs/examples/client-quickstart.mjs
```

Both print `Company: Acme` and `Decision: yes`. The budget output shows a limit of 3, a published estimate of 1.04, a reservation of 2.04 and response-reported credits of 0.04. The company profile accounts for up to 1 credit and the Decision for 0.04. The client also reserves 1 credit for carried-over fractional charges. See [credits and pricing](credits-and-pricing.md) for how those values differ from the actual wallet deduction.

Try `--max-credits 0.5` with either command. The company lookup needs a reservation of 1 credit, so you will see a `budget_exceeded` message and `1. GET /company not_sent`. The demonstration exits successfully after reporting the expected refusal.

Offline code can use the same fixture transport as the tests:

```python
from firmable_client.testing import make_client

client, transport = make_client(scenario, max_credits=3)
```

```js
import { makeClient } from "firmable-gtm-client/testing";

const [client, transport] = makeClient(scenario, 3);
```

The examples show the format of `scenario.exchanges`. An unexpected request fails the example instead of going to the network.

## Call the live API

Set `FIRMABLE_API_KEY` to your `fbl_dev_` key. Keep it outside source files and logs. The client uses a fixed Firmable base URL and refuses redirects. To try the example scripts against the live service, replace the synthetic domain in the script with one you intend to look up, then pass `--live --max-credits 3`. Live requests can consume credits.

```python
import os

from firmable_client import CreditBudget, FirmableClient

client = FirmableClient(os.environ["FIRMABLE_API_KEY"], budget=CreditBudget(3))
company = client.get_company(fqdn="acme.example")
answer = client.make_decision("is_b2b", {"domain": "acme.example"})
tech = client.get_tech_intel({"fqdn": "acme.example"}, max_pages=1)
print(tech["complete"], tech["stop_reason"])
```

```js
import { CreditBudget, FirmableClient } from "firmable-gtm-client";

const client = new FirmableClient(process.env.FIRMABLE_API_KEY, {
  budget: new CreditBudget(3),
});
const company = await client.getCompany({ fqdn: "acme.example" });
const answer = await client.makeDecision("is_b2b", { domain: "acme.example" });
const tech = await client.getTechIntel({ fqdn: "acme.example" }, { maxPages: 1 });
console.log(tech.complete, tech.stop_reason);
```

Each call reserves credits from the same budget. The examples exercise the company and Decisions calls offline. For Tech Intel, inspect `complete` and `stop_reason` before treating a limited set of pages as the full result. Tech Intel keeps any pages already fetched and returns a later error in the result’s `error` field. A limit of 3 may refuse one or more of the illustrated calls.

## Read errors, budget and ledger entries

A reservation that would exceed the per-client credit limit raises `BudgetExceededError` before the request goes out. `budget.summary()` reports the limit, published estimate, reservation, response-reported credits and uncertain requests. Check the developer portal for the wallet deduction.

Request failures use the `FirmableError` family. Inspect `kind` first (for example, `budget_exceeded`), then `status` if there was an HTTP response. Python's `charge_uncertain` and TypeScript's `chargeUncertain` identify failures that may still have incurred a charge. The client does not retry, since another attempt can charge again.

`client.ledger.entries` records requests in order, with endpoint, status, outcome and credit details. It drops headers and redacts the API key. The examples print only the sequence, method, path and outcome. Read the ledger before deciding whether to attempt a failed call again.

These examples are tested offline in this repo. The shared client is an internal recipe component and is not published to PyPI or npm.
