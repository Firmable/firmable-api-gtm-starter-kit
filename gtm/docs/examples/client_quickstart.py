"""Use the shared Firmable client offline, or opt in to live requests."""

import argparse
import math
import os
import sys

from firmable_client import BudgetExceededError, CreditBudget, FirmableClient, FirmableError
from firmable_client.testing import make_client

DOMAIN = "acme.example"
SCENARIO = {"exchanges": [
    {
        "request": {"method": "GET", "path": "/company", "query": {"fqdn": DOMAIN}},
        "response": {"json": {"id": "f900000000001", "name": "Acme"}},
    },
    {
        "request": {"method": "POST", "path": "/decisions", "body": {
            "tool": "is_b2b", "question": {"domain": DOMAIN},
        }},
        "response": {"json": {"decision": "yes", "credits": 0.04}},
    },
]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--max-credits", type=float)
    args = parser.parse_args()
    limit = args.max_credits
    if limit is not None and (not math.isfinite(limit) or limit < 0):
        print("error: --max-credits must be a finite, non-negative number", file=sys.stderr)
        return 2

    if args.live:
        if limit is None:
            print("error: --live requires --max-credits", file=sys.stderr)
            return 2
        key = os.getenv("FIRMABLE_API_KEY")
        if not key:
            print("error: --live requires FIRMABLE_API_KEY", file=sys.stderr)
            return 2
        client = FirmableClient(key, budget=CreditBudget(limit))
    else:
        client, _ = make_client(SCENARIO, 3 if limit is None else limit)

    try:
        company = client.get_company(fqdn=DOMAIN)
        print(f"Company: {company['name']}")
        answer = client.make_decision("is_b2b", {"domain": DOMAIN})
        print(f"Decision: {answer['decision']}")
    except BudgetExceededError as error:
        print(f"{error.kind}: {error}")
    except FirmableError as error:
        print(f"{error.kind}: request failed", file=sys.stderr)
        return 1

    for label, value in client.budget.summary().items():
        print(f"{label}: {value:g}" if isinstance(value, (int, float)) else f"{label}: {value}")
    for entry in client.ledger.entries:
        print(f"{entry['seq']}. {entry['method']} {entry['path']} {entry['outcome']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
