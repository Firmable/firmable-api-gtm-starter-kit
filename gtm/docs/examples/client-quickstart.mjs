import { parseArgs } from "node:util";
import { BudgetExceededError, CreditBudget, FirmableClient, FirmableError } from "firmable-gtm-client";
import { makeClient } from "firmable-gtm-client/testing";

const domain = "acme.example";
const scenario = { exchanges: [
  {
    request: { method: "GET", path: "/company", query: { fqdn: domain } },
    response: { json: { id: "f900000000001", name: "Acme" } },
  },
  {
    request: { method: "POST", path: "/decisions", body: {
      tool: "is_b2b", question: { domain },
    } },
    response: { json: { decision: "yes", credits: 0.04 } },
  },
] };

function usageError(message) {
  console.error(`error: ${message}`);
  return 2;
}

async function main() {
  let values;
  try {
    ({ values } = parseArgs({ options: {
      live: { type: "boolean" },
      "max-credits": { type: "string" },
    } }));
  } catch (error) {
    return usageError(error.message);
  }

  const rawLimit = values["max-credits"];
  const limit = rawLimit === undefined ? undefined : Number(rawLimit);
  const decimal = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;
  if (limit !== undefined && (!decimal.test(rawLimit.trim()) || !Number.isFinite(limit) || limit < 0)) {
    return usageError("--max-credits must be a finite, non-negative number");
  }

  let client;
  if (values.live) {
    if (limit === undefined) return usageError("--live requires --max-credits");
    const key = process.env.FIRMABLE_API_KEY;
    if (!key) return usageError("--live requires FIRMABLE_API_KEY");
    client = new FirmableClient(key, { budget: new CreditBudget(limit) });
  } else {
    [client] = makeClient(scenario, limit ?? 3);
  }

  try {
    const company = await client.getCompany({ fqdn: domain });
    console.log(`Company: ${company.name}`);
    const answer = await client.makeDecision("is_b2b", { domain });
    console.log(`Decision: ${answer.decision}`);
  } catch (error) {
    if (error instanceof BudgetExceededError) {
      console.log(`${error.kind}: ${error.message}`);
    } else if (error instanceof FirmableError) {
      console.error(`${error.kind}: request failed`);
      return 1;
    } else {
      throw error;
    }
  }

  for (const [label, value] of Object.entries(client.budget.summary())) {
    console.log(`${label}: ${value}`);
  }
  for (const entry of client.ledger.entries) {
    console.log(`${entry.seq}. ${entry.method} ${entry.path} ${entry.outcome}`);
  }
  return 0;
}

process.exitCode = await main();
