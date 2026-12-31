import { test } from "node:test";
import assert from "node:assert/strict";
import { InvalidResponseError, validate } from "../src/index.js";
import { makeClient } from "../src/testing.js";

const BAD_DECISIONS: Array<[string, unknown]> = [
  ["list", ["yes"]],
  ["object", { a: 1 }],
  ["number", 1],
  ["boolean", true],
];

for (const [label, decision] of BAD_DECISIONS) {
  test(`decision rejects non-string ${label} directly`, () => {
    assert.throws(() => validate.decision({ decision }), InvalidResponseError);
  });
  test(`decision rejects non-string ${label} in batch`, () => {
    assert.throws(() => validate.decision({ results: [{ decision }] }), InvalidResponseError);
  });
}

test("decision message shows JSON for a list and an object", () => {
  assert.throws(() => validate.decision({ decision: ["yes"] }), /\["yes"\]/);
  assert.throws(() => validate.decision({ decision: { a: 1 } }), /\{"a":1\}/);
});

for (const decision of ["yes", "no", "unknown"]) {
  test(`decision still accepts ${decision}`, () => {
    validate.decision({ decision });
    validate.decision({ results: [{ decision }] });
  });
}

test("documented error row still passes", () => {
  validate.decision({ decision: null, error: "tool failed" });
});

test("client records invalid response for non-string decision", async () => {
  const [client] = makeClient({
    exchanges: [{ request: { method: "POST", path: "/decisions" }, response: { status: 200, json: { decision: ["yes"] } } }],
  });
  await assert.rejects(client.makeDecision("is_located_in", { domain: "acme.example" }), InvalidResponseError);
  assert.equal(client.ledger.entries.length, 1);
  assert.equal(client.ledger.entries[0].outcome, "invalid_response");
  assert.equal(client.budget.uncertainRequests, 1);
});
