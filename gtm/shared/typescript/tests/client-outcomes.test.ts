import assert from "node:assert/strict";
import { test } from "node:test";
import {
  CreditBudget, FirmableClient, RedirectBlockedError, TransportError, TransportTimeoutError,
} from "../src/index.js";
import { makeClient, TEST_KEY } from "../src/testing.js";

class Unreachable {
  async send(): Promise<never> {
    throw new TransportError("Could not reach the API: boom");
  }
}

function assertReleased(client: FirmableClient, outcome: string) {
  assert.equal(client.ledger.entries.length, 1);
  const entry = client.ledger.entries[0];
  assert.equal(entry.outcome, outcome);
  assert.equal(entry.reserved, 0);
  assert.equal(entry.charge_uncertain, false);
  assert.equal(client.budget.reserved, 0);
  assert.equal(client.budget.uncertainRequests, 0);
}

test("billable transport error releases the reservation", async () => {
  const client = new FirmableClient(TEST_KEY, { budget: new CreditBudget(10), transport: new Unreachable() });
  await assert.rejects(client.getCompany({ fqdn: "acme.example" }), (error) => {
    assert.ok(error instanceof TransportError);
    assert.equal(error.kind, "transport_error");
    assert.equal(error.endpoint, "GET /company");
    assert.equal(error.chargeUncertain, false);
    return true;
  });
  assertReleased(client, "error");
  assert.equal(client.ledger.entries[0].status, null);
  const summary = client.budget.summary();
  assert.equal(summary.reserved_by_this_code, 0);
  assert.equal(summary.published_estimate_upper_bound, 0);
});

for (const [response, ErrorType, outcome] of [
  [{ timeout: true }, TransportTimeoutError, "timeout"],
  [{ status: 302 }, RedirectBlockedError, "error"],
] as const) {
  test(`free decisions endpoint: ${ErrorType.name} releases the reservation`, async () => {
    const [client, transport] = makeClient({ exchanges: [{
      request: { method: "GET", path: "/decisions" }, response,
    }] });
    await assert.rejects(client.listDecisionTools(), (error) => {
      assert.ok(error instanceof ErrorType);
      assert.equal(error.chargeUncertain, false);
      return true;
    });
    assert.equal(transport.sent.length, 1);
    assertReleased(client, outcome);
  });
}

for (const [name, response, expected] of [
  ["single answer", { decision: "yes", credits: 0.04 }, 0.04],
  ["row sum", { results: [{ decision: "yes", credits: 0.04 },
    { decision: "no", credits: 0.04 }, { decision: "unknown" }] }, 0.08],
  ["batch without credits", { results: [{ decision: "yes" }] }, null],
  ["top-level total wins", { credits: 1, results: [{ decision: "yes", credits: 0.04 }] }, 1],
  ["unknown without credits", { decision: "unknown" }, null],
] as const) {
  test(`reported credits: ${name}`, async () => {
    const [client] = makeClient({ exchanges: [{
      request: { method: "POST", path: "/decisions" }, response: { json: response },
    }] });
    const question = "results" in response
      ? { records: response.results.map((_, i) => ({ domain: `company${i}.example` })) }
      : { domain: "acme.example" };
    await client.makeDecision("is_b2b", question);
    assert.equal(client.ledger.entries.length, 1);
    assert.equal(client.ledger.entries[0].reported_credits, expected);
    assert.equal(client.budget.reported, expected ?? 0);
  });
}
