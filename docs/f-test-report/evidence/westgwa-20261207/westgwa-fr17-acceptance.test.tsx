import { MantineProvider } from "@mantine/core";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { expect, it } from "vitest";

import { TransactionTable } from "./components/TransactionTable";
import type { Transaction } from "./hooks";

it("TC-FR17-01 shows the traceable transaction fields and non-FEFO badge", () => {
  const item: Transaction = {
    id: 7, batch_id: 9, batch_number: "B-9", ingredient_id: 1, ingredient_name: "雞肉",
    unit: "公斤", type: "ISSUE", quantity_delta: "-1.000", quantity_before: "8.000",
    quantity_after: "7.000", occurred_at: "2026-10-31T02:00:00Z", operator_id: 2,
    operator_name: "測試員工", reason: "先使用靠外側的批次", is_non_fefo: true,
    source_receipt_id: 3, source_receipt_number: "GR-003", source_item_id: 4,
    operation_group_id: "0b388368-cd02-4000-9ea2-a0b349f61840", reverses_transaction_id: null,
  };
  render(<MantineProvider env="test"><MemoryRouter><TransactionTable items={[item]} /></MemoryRouter></MantineProvider>);
  expect(screen.getByText("2026/10/31 10:00:00（台北）")).toBeTruthy();
  expect(screen.getByText("測試員工 (#2)")).toBeTruthy();
  expect(screen.getByRole("link", { name: "GR-003" }).getAttribute("href")).toContain("receipt_id=3");
  expect(screen.getByText("進貨明細 #4")).toBeTruthy();
  expect(screen.getByText(/-1\.000/)).toBeTruthy();
  expect(screen.getByText("批次 8.000 → 7.000")).toBeTruthy();
  expect(screen.getByText(item.reason)).toBeTruthy();
  expect(screen.getByText("● 非 FEFO")).toBeTruthy();
});
