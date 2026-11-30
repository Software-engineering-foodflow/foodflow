import { MantineProvider } from "@mantine/core";
import { render, screen, within } from "@testing-library/react";
import { expect, it, vi } from "vitest";

import type { Receipt } from "../api";
import { ReceiptDetails } from "./ReceiptDetails";

const viewport = vi.hoisted(() => ({ mobile: true }));
vi.mock("@mantine/hooks", async (original) => ({
  ...await original<typeof import("@mantine/hooks")>(),
  useMediaQuery: () => viewport.mobile,
}));

it("preserves every readonly field while switching between mobile cards and the table", () => {
  const item = { id: 11, ingredient_id: 1, ingredient_name: "雞胸肉", unit: "公斤",
    quantity: "2.125", unit_price: "0.00", expiry_date: "2026-12-12", location_id: 1,
    location_name: "原入庫冷藏櫃", note: "第一行\n第二行", batch_id: 8, batch_number: "B-00000003" };
  const receipt: Receipt = { id: 1, receipt_number: "GR-00000001", supplier_id: 1,
    supplier_name: "供應商", receipt_date: "2026-11-30", status: "CONFIRMED",
    created_by_id: 1, created_by_name: "管理者", created_at: "2026-11-30T01:00:00Z",
    confirmed_at: "2026-11-30T02:00:00Z", requires_approval: false, approvals: [],
    items: [item, { ...item, id: 12, ingredient_name: "白米", quantity: null, unit_price: null,
      expiry_date: null, location_id: null, location_name: null, note: null,
      batch_id: null, batch_number: null }] };
  const view = () => <MantineProvider env="test"><ReceiptDetails receipt={receipt} /></MantineProvider>;
  const { rerender } = render(view());
  for (const mobile of [true, false, true]) {
    viewport.mobile = mobile;
    rerender(view());
    const first = screen.getByRole(mobile ? "region" : "row", { name: "明細 1" });
    const second = screen.getByRole(mobile ? "region" : "row", { name: "明細 2" });
    expect(first.textContent).toContain("雞胸肉");
    for (const value of ["2.125", "公斤", "0.00", "2026-12-12", "原入庫冷藏櫃", "第一行\n第二行", "B-00000003"]) {
      expect(first.textContent).toContain(value);
    }
    expect(second.textContent).toContain("白米");
    expect(second.textContent?.match(/—/g)).toHaveLength(6);
    expect(within(first).queryByRole("textbox")).toBeNull();
    expect(screen.queryByRole("table", { name: "進貨明細" }) !== null).toBe(!mobile);
    expect(first.textContent).not.toContain("ID：");
  }
});
