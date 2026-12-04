import { test } from "node:test";
import assert from "node:assert/strict";
import { facts } from "../src/index.js";

const { COMPANY_FIELDS, PERSON_FIELDS, companyFacts, personFacts } = facts;
const sorted = (keys: string[]) => [...keys].sort();
const PERSON_KEYS = [...PERSON_FIELDS, "current_company_id", "current_company_name"];

test("companyFacts returns null for non-objects", () => {
  assert.equal(companyFacts(null), null);
  assert.equal(companyFacts("x"), null);
});

test("companyFacts fills missing fields with null and adds nothing", () => {
  const out = companyFacts({ id: "f900000000001", name: "Acme Example", unlisted_field: "ignored" });
  assert.deepEqual(sorted(Object.keys(out!)), sorted(COMPANY_FIELDS));
  assert.equal(out!.id, "f900000000001");
  assert.equal(out!.name, "Acme Example");
  for (const k of COMPANY_FIELDS) if (k !== "id" && k !== "name") assert.equal(out![k], null);
});

test("personFacts returns null for non-objects", () => {
  assert.equal(personFacts(null), null);
  assert.equal(personFacts("x"), null);
});

test("personFacts reads the current company", () => {
  const out = personFacts({ id: "f900000000002", name: "Pat Example",
    current_company: { id: "f900000000001", name: "Acme Example" } });
  assert.deepEqual(sorted(Object.keys(out!)), sorted(PERSON_KEYS));
  assert.equal(out!.current_company_id, "f900000000001");
  assert.equal(out!.current_company_name, "Acme Example");
  assert.equal(out!.position, null);
});

test("personFacts sets the current company to null when missing or not an object", () => {
  for (const person of [{ id: "f900000000002" }, { id: "f900000000002", current_company: "Acme Example" }]) {
    const out = personFacts(person);
    assert.deepEqual(sorted(Object.keys(out!)), sorted(PERSON_KEYS));
    assert.equal(out!.current_company_id, null);
    assert.equal(out!.current_company_name, null);
  }
});
