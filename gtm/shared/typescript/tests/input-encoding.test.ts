import { after, test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { InputError, readRows } from "../src/index.js";

const dir = mkdtempSync(join(tmpdir(), "firmable-input-"));
after(() => rmSync(dir, { recursive: true, force: true }));

for (const [name, text] of [
  ["input.csv", "account_name\nCafé Co\n"],
  ["input.json", '[{"account_name": "Café Co"}]'],
]) {
  test(`${name} rejects invalid UTF-8`, () => {
    const path = join(dir, name);
    writeFileSync(path, Buffer.from(text, "latin1"));

    const message = `${name} is not valid UTF-8. Save it as UTF-8 (in Excel, choose CSV UTF-8) and try again.`;
    assert.throws(() => readRows(path), (e: Error) => e instanceof InputError && e.message === message);
  });

  for (const bom of ["", "\uFEFF"]) {
    test(`${name} preserves UTF-8 ${bom ? "with" : "without"} a BOM`, () => {
      const path = join(dir, bom ? `bom-${name}` : `utf8-${name}`);
      writeFileSync(path, Buffer.from(bom + text, "utf8"));

      assert.deepEqual(readRows(path), [{ account_name: "Café Co", row_id: "row-1" }]);
    });
  }
}
