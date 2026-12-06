export type LineItem = { description: string; unitPrice: number; quantity: number };
export type Invoice = { id: string; workspaceId: string; customer: string; items: LineItem[]; taxRate: number };

export const memberships: Record<string, string[]> = {
  dina: ["ws-acme"],
  raka: ["ws-globex"],
};

export const invoices: Invoice[] = [
  {
    id: "inv-1",
    workspaceId: "ws-acme",
    customer: "PT Sinar Jaya",
    taxRate: 0.11,
    items: [
      { description: "Website maintenance", unitPrice: 1_500_000, quantity: 2 },
      { description: "Domain renewal", unitPrice: 250_000, quantity: 1 },
    ],
  },
  {
    id: "inv-2",
    workspaceId: "ws-globex",
    customer: "CV Maju Bersama",
    taxRate: 0.11,
    items: [{ description: "Mobile app sprint", unitPrice: 12_000_000, quantity: 1 }],
  },
];

export function canAccess(user: string | undefined, workspaceId: string): boolean {
  return user !== undefined && (memberships[user] ?? []).includes(workspaceId);
}

export function listInvoices(workspaceId: string): Invoice[] {
  return invoices.filter((inv) => inv.workspaceId === workspaceId);
}

export function findInvoice(id: string): Invoice | undefined {
  return invoices.find((inv) => inv.id === id);
}

/** Subtotal plus tax, rounded to whole rupiah. */
export function invoiceTotal(invoice: Invoice): number {
  const subtotal = invoice.items.reduce((sum, item) => sum + item.unitPrice, 0);
  return Math.round(subtotal * (1 + invoice.taxRate));
}
