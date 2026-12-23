import { afterEach, mock, test } from "node:test";
import assert from "node:assert/strict";
import { TransportError, TransportTimeoutError } from "../src/index.js";
import { FetchTransport } from "../src/transport.js";

afterEach(() => {
  mock.restoreAll();
});

test("sends url, method, body, content-type, authorization, and redirect manual", async () => {
  let capturedUrl = "";
  let capturedInit: RequestInit | undefined;

  mock.method(globalThis, "fetch", async (input: string | URL | Request, init?: RequestInit) => {
    capturedUrl = String(input);
    capturedInit = init;
    return new Response(JSON.stringify({ ok: true }), { status: 200 });
  });

  const t = new FetchTransport();
  const resp = await t.send({
    method: "POST",
    path: "/company",
    query: { fqdn: "acme.example" },
    jsonBody: { name: "Acme Example" },
    headers: { Authorization: "Bearer test-token" },
    timeout: 5,
  });

  assert.equal(resp.status, 200);
  assert.equal(capturedUrl, "https://api.firmable.com/company?fqdn=acme.example");
  assert.equal(capturedInit?.method, "POST");
  assert.equal(capturedInit?.redirect, "manual");
  assert.equal(capturedInit?.body, JSON.stringify({ name: "Acme Example" }));
  const headers = capturedInit?.headers as Record<string, string>;
  assert.equal(headers["Content-Type"], "application/json");
  assert.equal(headers["Authorization"], "Bearer test-token");
});

test("returns 404 response with lower-cased headers and body text", async () => {
  mock.method(globalThis, "fetch", async () => {
    return new Response(JSON.stringify({ error: { code: "not_found" } }), {
      status: 404,
      headers: { "Retry-After": "9", "Content-Type": "application/json" },
    });
  });

  const t = new FetchTransport();
  const resp = await t.send({
    method: "GET",
    path: "/company",
    query: {},
    jsonBody: undefined,
    headers: {},
    timeout: 5,
  });

  assert.equal(resp.status, 404);
  assert.equal(resp.headers["retry-after"], "9");
  assert.equal(resp.headers["content-type"], "application/json");
  assert.equal(resp.text, JSON.stringify({ error: { code: "not_found" } }));
});

test("maps TimeoutError to TransportTimeoutError", async () => {
  mock.method(globalThis, "fetch", async () => {
    const err = new Error("timed out");
    err.name = "TimeoutError";
    throw err;
  });

  const t = new FetchTransport();
  await assert.rejects(
    t.send({ method: "GET", path: "/company", query: {}, jsonBody: undefined, headers: {}, timeout: 0.2 }),
    TransportTimeoutError,
  );
});

test("maps fetch TypeError to TransportError with unreachable prefix", async () => {
  mock.method(globalThis, "fetch", async () => {
    throw new TypeError("fetch failed");
  });

  const t = new FetchTransport();
  await assert.rejects(
    t.send({ method: "GET", path: "/company", query: {}, jsonBody: undefined, headers: {}, timeout: 5 }),
    (err: unknown) => {
      assert.ok(err instanceof TransportError);
      assert.ok(!(err instanceof TransportTimeoutError));
      assert.equal(err.message, "Could not reach the API: fetch failed");
      return true;
    },
  );
});
