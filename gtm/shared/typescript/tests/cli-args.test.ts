import { test } from "node:test";
import assert from "node:assert/strict";
import { ConfigError, parseArgs } from "../src/index.js";

test("--flag=value gives the same arguments as --flag value", () => {
  const spaced = parseArgs(["--input", "a.csv", "--config", "c.json", "--out", "o", "--max-credits", "5", "--timeout", "9"]);
  const joined = parseArgs(["--input=a.csv", "--config=c.json", "--out=o", "--max-credits=5", "--timeout=9"]);
  assert.deepEqual(joined, spaced);
  assert.equal(joined.input, "a.csv");
  assert.equal(joined.maxCredits, 5);
});

test("only the first = splits the argument", () => {
  assert.equal(parseArgs(["--input=a=b.csv"]).input, "a=b.csv");
});

test("an empty value after = is kept as an empty value", () => {
  assert.equal(parseArgs(["--out="]).out, "");
});

test("a flag that takes no value rejects one", () => {
  assert.throws(() => parseArgs(["--live=1"]), new ConfigError("--live does not take a value."));
  assert.throws(() => parseArgs(["--help=1"]), new ConfigError("--help does not take a value."));
  assert.equal(parseArgs(["--live"]).live, true);
});

test("an unknown flag keeps the argument as typed", () => {
  assert.throws(() => parseArgs(["--nope=1"]), new ConfigError("Unknown argument: --nope=1"));
  assert.throws(() => parseArgs(["--nope"]), new ConfigError("Unknown argument: --nope"));
});

test("a numeric flag given with = goes through the number check", () => {
  assert.throws(() => parseArgs(["--max-credits=nan"]), new ConfigError("--max-credits must be a number, not 'nan'."));
  assert.throws(() => parseArgs(["--timeout="]), new ConfigError("--timeout must be a number, not ''."));
});

test("--help and -h", () => {
  assert.equal(parseArgs(["--help"]).help, true);
  assert.equal(parseArgs(["-h"]).help, true);
});

test("a missing value is reported", () => {
  assert.throws(() => parseArgs(["--out"]), new ConfigError("--out needs a value."));
});
