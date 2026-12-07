import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { canAccess, findInvoice, invoiceTotal, listInvoices } from "./invoices.ts";

function send(res: ServerResponse, status: number, body: unknown) {
  res.writeHead(status, { "content-type": "application/json" });
  res.end(JSON.stringify(body));
}

// Demo auth: the caller's user name comes from the x-user header.
export function handle(req: IncomingMessage, res: ServerResponse) {
  const url = new URL(req.url ?? "/", "http://localhost");
  const user = req.headers["x-user"] as string | undefined;

  if (req.method !== "GET") return send(res, 405, { error: "method not allowed" });
  if (url.pathname === "/health") return send(res, 200, { ok: true });
  if (!user) return send(res, 401, { error: "missing x-user" });

  const list = url.pathname.match(/^\/workspaces\/([\w-]+)\/invoices$/);
  if (list) {
    if (!canAccess(user, list[1])) return send(res, 404, { error: "not found" });
    return send(res, 200, listInvoices(list[1]).map((inv) => ({ id: inv.id, customer: inv.customer })));
  }

  const one = url.pathname.match(/^\/invoices\/([\w-]+)$/);
  if (one) {
    const inv = findInvoice(one[1]);
    if (!inv || !canAccess(user, inv.workspaceId)) return send(res, 404, { error: "not found" });
    return send(res, 200, { ...inv, total: invoiceTotal(inv) });
  }

  return send(res, 404, { error: "not found" });
}

if (import.meta.main) {
  const port = Number(process.env.PORT ?? 3000);
  createServer(handle).listen(port, () => console.log(`sample-app on http://localhost:${port}`));
}
