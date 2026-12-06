import test from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import type { AddressInfo } from "node:net";
import { findInvoice, invoiceTotal, listInvoices } from "../src/invoices.ts";
import { handle } from "../src/server.ts";

test("lists only the workspace's invoices", () => {
  assert.deepEqual(listInvoices("ws-acme").map((i) => i.id), ["inv-1"]);
});

test("invoice total is quantity × unit price, plus tax", () => {
  // (1.500.000 × 2 + 250.000 × 1) × 1.11 = 3.607.500
  assert.equal(invoiceTotal(findInvoice("inv-1")!), 3_607_500);
});

async function get(path: string, user?: string) {
  const server = createServer(handle).listen(0);
  const { port } = server.address() as AddressInfo;
  try {
    const res = await fetch(`http://localhost:${port}${path}`, { headers: user ? { "x-user": user } : {} });
    return { status: res.status, body: await res.json() };
  } finally {
    server.close();
  }
}

test("health needs no auth", async () => {
  assert.equal((await get("/health")).status, 200);
});

test("no user → 401", async () => {
  assert.equal((await get("/invoices/inv-1")).status, 401);
});

test("member reads own invoice", async () => {
  const { status, body } = await get("/invoices/inv-1", "dina");
  assert.equal(status, 200);
  assert.equal(body.customer, "PT Sinar Jaya");
});

test("outsider gets 404 with no invoice data", async () => {
  const { status, body } = await get("/invoices/inv-1", "raka");
  assert.equal(status, 404);
  assert.equal(body.customer, undefined);
});
