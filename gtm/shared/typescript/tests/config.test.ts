import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { ConfigError, readConfig } from "../src/index.js";

for (const prefix of ["", "\uFEFF"]) {
  test(`config object (${prefix ? "BOM" : "plain"})`, (t) => {
    const dir = mkdtempSync(join(tmpdir(), "config-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const p = join(dir, "config.json");
    const data = { fetch_company: true, label: "inside\uFEFFvalue" };
    writeFileSync(p, prefix + JSON.stringify(data), "utf8");
    assert.deepEqual(readConfig(p), data);
  });
}

for (const kind of ["missing", "directory"]) {
  test(`config not a file (${kind})`, (t) => {
    const dir = mkdtempSync(join(tmpdir(), "config-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const p = join(dir, "config.json");
    if (kind === "directory") mkdirSync(p);
    assert.throws(() => readConfig(p), (e: Error) => e instanceof ConfigError && e.message.startsWith("Config file not found:"));
  });
}

for (const text of ["{nope", " \uFEFF{}", "\uFEFF\uFEFF{}"]) {
  test(`invalid config JSON ${JSON.stringify(text)}`, (t) => {
    const dir = mkdtempSync(join(tmpdir(), "config-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const p = join(dir, "config.json");
    writeFileSync(p, text, "utf8");
    assert.throws(() => readConfig(p), (e: Error) => e instanceof ConfigError && e.message.includes("is not valid JSON"));
  });
}

for (const text of ["[]", '"value"', "null"]) {
  test(`config must be an object ${text}`, (t) => {
    const dir = mkdtempSync(join(tmpdir(), "config-"));
    t.after(() => rmSync(dir, { recursive: true, force: true }));
    const p = join(dir, "config.json");
    writeFileSync(p, text, "utf8");
    assert.throws(() => readConfig(p), (e: Error) => e instanceof ConfigError && e.message.endsWith("must hold a JSON object."));
  });
}
