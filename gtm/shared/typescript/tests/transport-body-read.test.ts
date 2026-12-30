import assert from "node:assert/strict";
import { mock, test } from "node:test";
import { TransportError } from "../src/errors.js";
import { FetchTransport } from "../src/transport.js";

test("a failed response body read raises TransportError", async () => {
  const response = new Response();
  mock.method(response, "text", async () => { throw new TypeError("terminated"); });
  mock.method(globalThis, "fetch", async () => response);
  try {
    await assert.rejects(
      new FetchTransport().send({
        method: "GET", path: "/company", query: { fqdn: "acme.example" },
        jsonBody: null, headers: {}, timeout: 5,
      }),
      (error) => error instanceof TransportError && error.message.startsWith("Could not read the response"),
    );
  } finally {
    mock.restoreAll();
  }
});
