import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

import { readConfig } from "../src/io.js";

test("readConfig accepts UTF-8 BOM", () => {
  const dir = mkdtempSync(join(tmpdir(), "fbl-bom-"));
  try {
    const file = join(dir, "config.json");
    writeFileSync(file, "\uFEFF{\"ok\": true}", "utf-8");
    assert.deepEqual(readConfig(file), { ok: true });
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
