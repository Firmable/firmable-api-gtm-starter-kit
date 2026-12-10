import { test } from "node:test";
import assert from "node:assert/strict";
import { decisions } from "../src/index.js";

const { SUBJECT_KEYS, answerFrom, checkTools, compare } = decisions;

const CATALOGUE = {
  tools: [
    { name: "acme_widget_is_blue", subject: "company",
      input_schema: { properties: { domain: {}, colour: {}, shade: {} }, required: ["domain", "colour"] } },
    { name: "acme_person_is_tall", subject: "person",
      input_schema: { properties: { person_id: {} }, required: ["person_id"] } },
  ],
};

const cases: [string | null, string, string][] = [
  ["unknown", "yes", "unknown"],
  ["unknown", "no", "unknown"],
  [null, "yes", "error"],
  ["maybe", "no", "error"],
  ["no", "no", "pass"],
  ["yes", "yes", "pass"],
  ["no", "yes", "fail"],
  ["yes", "no", "fail"],
];
for (const [answer, want, expected] of cases) {
  test(`compare never treats unknown as no: ${answer} vs ${want}`, () => {
    assert.equal(compare(answer, want), expected);
  });
}

test("checkTools accepts a valid check", () => {
  const checks = [{ tool: "acme_widget_is_blue", inputs: { colour: "blue", shade: "navy" } }];
  assert.deepEqual(checkTools(CATALOGUE, checks, "company"), []);
});

test("checkTools flags a tool not in the catalogue", () => {
  assert.deepEqual(checkTools(CATALOGUE, [{ tool: "acme_unknown_tool" }], "company"),
    ["Decision tool 'acme_unknown_tool' is not in the current tool list from GET /decisions."]);
});

test("checkTools flags a tool about another subject", () => {
  assert.deepEqual(checkTools(CATALOGUE, [{ tool: "acme_person_is_tall", inputs: {} }], "company"),
    ["Decision tool 'acme_person_is_tall' answers about person, not a company."]);
});

test("checkTools flags an input key the tool does not accept", () => {
  const checks = [{ tool: "acme_widget_is_blue", inputs: { colour: "blue", size: "large" } }];
  assert.deepEqual(checkTools(CATALOGUE, checks, "company"),
    ["Decision tool 'acme_widget_is_blue' does not accept input(s): size."]);
});

test("checkTools flags a subject key given as an input", () => {
  assert.ok(SUBJECT_KEYS.has("domain") && SUBJECT_KEYS.has("company_id"));
  const checks = [{ tool: "acme_widget_is_blue", inputs: { colour: "blue", domain: "acme.example" } }];
  assert.deepEqual(checkTools(CATALOGUE, checks, "company"),
    ["Decision tool 'acme_widget_is_blue' does not accept input(s): domain."]);
});

test("checkTools flags a missing required input but not a missing subject key", () => {
  // "domain" is required by the schema but is a subject key, so the recipe supplies it. "colour" is not.
  const checks = [{ tool: "acme_widget_is_blue", inputs: { shade: "navy" } }];
  assert.deepEqual(checkTools(CATALOGUE, checks, "company"),
    ["Decision tool 'acme_widget_is_blue' needs input(s): colour."]);
});

test("answerFrom keeps missing fields as null", () => {
  const record = answerFrom({ decision: "unknown", entity: "not an object", reasoning: ["not", "an", "object"] });
  assert.equal(record.answer, "unknown");
  assert.equal(record.entity_id, null);
  assert.equal(record.reasoning, null);
  assert.equal(record.confidence, null);
  assert.equal(record.request_id, null);
  assert.equal(answerFrom({ entity: { id: "f900000000001" } }).entity_id, "f900000000001");
});
