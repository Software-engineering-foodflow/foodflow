import { expect, test, type Page } from "@playwright/test";

const adminName = process.env.FOODFLOW_E2E_ADMIN_USERNAME;
const adminPassword = process.env.FOODFLOW_E2E_ADMIN_PASSWORD;
const staffName = process.env.FOODFLOW_E2E_STAFF_USERNAME;
const staffPassword = process.env.FOODFLOW_E2E_STAFF_PASSWORD;
const baseURL = process.env.E2E_BASE_URL ?? "http://127.0.0.1:5173";
const chickenName = "雞胸肉";

function displayedQuantity(value: string) {
  const escaped = value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`(?<![\\d.])${escaped}(?:\\.000)?(?![\\d])`);
}

async function login(page: Page, role: "ADMIN" | "STAFF" = "ADMIN") {
  const username = role === "ADMIN" ? adminName : staffName;
  const password = role === "ADMIN" ? adminPassword : staffPassword;
  if (!username || !password) throw new Error(`缺少 FOODFLOW_E2E_${role}_USERNAME／PASSWORD。`);
  await page.goto("/login");
  await page.getByLabel("帳號").fill(username);
  await page.getByLabel("密碼").fill(password);
  await page.getByRole("button", { name: "登入" }).click();
  await expect(page).toHaveURL(/\/$/);
}

async function choose(page: Page, label: string | RegExp, option: string | RegExp) {
  await page.getByRole("combobox", { name: label }).last().click();
  await page.getByRole("option", { name: option }).click();
}

test("TC-SM-01 步驟 1–4：10/31 進貨後 FEFO 領用與超量拒絕 @sm01-1031", async ({ page }) => {
  await login(page);

  // seed-demo 固定在 2026/10/31，提供 SRS 指定的雞胸肉 5kg／8kg 批次。
  await page.goto("/inventory");
  await page.getByLabel("食材名稱").fill(chickenName);
  await expect(page.getByText(chickenName, { exact: true }).first()).toBeVisible();
  await expect(page.getByText(/庫存量：13\.000|庫存量：13/).first()).toBeVisible();

  await page.getByRole("link", { name: new RegExp(`查看批次：${chickenName}`) }).click();
  const initialBatches = page.locator('main [data-with-border]');
  const initialBatchA = initialBatches.filter({ hasText: "2026-11-01" });
  const initialBatchB = initialBatches.filter({ hasText: "2026-11-07" });
  await expect(initialBatchA).toContainText("即期");
  await expect(initialBatchB).toContainText("正常");

  await page.goto("/issues/new");
  const ingredientPicker = page.getByPlaceholder("搜尋食材名稱");
  await ingredientPicker.fill(chickenName);
  await page.getByRole("option", { name: chickenName }).click();
  await page.getByLabel("需要數量").fill("3");
  await page.getByRole("button", { name: "取得建議" }).click();
  const rows = page.locator("tr[data-batch]");
  await expect(rows).toHaveCount(2);
  const batchA = await rows.nth(0).getAttribute("data-batch");
  const batchB = await rows.nth(1).getAttribute("data-batch");
  await expect(rows.nth(0)).toContainText(displayedQuantity("5"));
  await rows.nth(0).getByRole("textbox").fill("3");
  await page.getByRole("button", { name: "確認領用" }).click();
  const firstIssue = page.getByRole("status", { name: /已領用/ });
  await expect(firstIssue).toBeVisible();
  await expect(firstIssue).toContainText(displayedQuantity("2"));

  await page.goto("/issues/new");
  await page.getByPlaceholder("搜尋食材名稱").fill(chickenName);
  await page.getByRole("option", { name: chickenName }).click();
  await page.getByLabel("需要數量").fill("1");
  await page.getByRole("button", { name: "取得建議" }).click();
  const secondRows = page.locator("tr[data-batch]");
  await expect(secondRows).toHaveCount(2);
  await secondRows.nth(0).getByRole("textbox").fill("");
  await secondRows.nth(1).getByRole("textbox").fill("1");
  await expect(page.getByLabel("沒有照先到期先使用的原因（必填）")).toBeVisible();
  await page.getByLabel("沒有照先到期先使用的原因（必填）").fill("先用大包裝");
  await page.getByRole("button", { name: "確認領用" }).click();
  await expect(page.getByText(/未依先到期先使用：先用大包裝/)).toBeVisible();

  await page.goto("/issues/new");
  await page.getByPlaceholder("搜尋食材名稱").fill(chickenName);
  await page.getByRole("option", { name: chickenName }).click();
  await page.getByLabel("需要數量").fill("3");
  await page.getByRole("button", { name: "取得建議" }).click();
  const finalRows = page.locator("tr[data-batch]");
  await expect(finalRows).toHaveCount(2);
  await finalRows.nth(1).getByRole("textbox").fill("");
  await finalRows.nth(0).getByRole("textbox").fill("3");
  await expect(page.getByRole("alert", { name: /無法取得建議/ })).toBeVisible();
  await expect(page.getByRole("alert", { name: /無法取得建議/ })).toContainText(displayedQuantity("2"));
  expect(batchA).toBeTruthy();
  expect(batchB).toBeTruthy();

});

test("TC-SM-01 步驟 5：11/01 批次 A 今日到期 @sm01-1101", async ({ page }) => {
  await login(page);
  await page.goto("/");
  const batchA = page.getByRole("row").filter({ hasText: chickenName }).filter({ hasText: "2026-11-01" });
  await expect(batchA).toContainText("今日到期");
  await expect(batchA).toContainText(displayedQuantity("2"));
});

test("TC-SM-01 步驟 6：11/02 批次 A 過期且不自動扣庫存 @sm01-1102", async ({ page }) => {
  await login(page);
  await page.goto("/");
  const batchA = page.getByRole("row").filter({ hasText: chickenName }).filter({ hasText: "2026-11-01" });
  await expect(batchA).toContainText("過期");
  await expect(batchA).toContainText(displayedQuantity("2"));
  const chickenLowStock = page.getByRole("row").filter({ hasText: chickenName })
    .filter({ has: page.locator('[data-status="LOW_STOCK"]') });
  await expect(chickenLowStock).toBeVisible();
  await expect(chickenLowStock).toContainText(displayedQuantity("7"));
  await expect(chickenLowStock).toContainText(displayedQuantity("10"));
  await expect(chickenLowStock).toContainText(displayedQuantity("3"));

  await page.goto("/inventory");
  await page.getByLabel("食材名稱").fill(chickenName);
  const inventory = page.locator("main");
  await expect(inventory).toContainText(/庫存量：9\.000|庫存量：9/);
  await expect(inventory).toContainText(/過期量：2\.000|過期量：2/);
  // Inventory displays physical and expired quantities; their difference is the SRS available quantity 7.
  await expect(inventory).toContainText("安全量：10");

  await page.goto("/issues/new");
  await page.getByPlaceholder("搜尋食材名稱").fill(chickenName);
  await page.getByRole("option", { name: chickenName }).click();
  await page.getByLabel("需要數量").fill("1");
  await page.getByRole("button", { name: "取得建議" }).click();
  const candidates = page.locator("tr[data-batch]");
  await expect(candidates).toHaveCount(1);
  await expect(candidates.first()).toContainText(displayedQuantity("7"));
  await expect(candidates.first()).not.toContainText("2026-11-01");
});

test("TC-SM-01 步驟 7：員工全數報廢批次 A 並即時扣庫存 @sm01-1102", async ({ page }) => {
  await login(page, "STAFF");
  await page.goto("/");
  const row = page.getByRole("row").filter({ hasText: chickenName }).filter({ hasText: "2026-11-01" });
  const batchesResponse = await page.request.get("/api/v1/waste-records/batches");
  expect(batchesResponse.ok()).toBeTruthy();
  const batch = (await batchesResponse.json()).items.find((item: { ingredient_name: string; expiry_date: string }) =>
    item.ingredient_name === chickenName && item.expiry_date === "2026-11-01");
  expect(batch).toBeTruthy();
  await row.getByRole("button", { name: /全數報廢/ }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toContainText("本次核對數量：2");
  await dialog.getByRole("button", { name: "確認全數報廢" }).click();
  await expect(page.getByRole("status").filter({ hasText: "報廢已完成" })).toContainText("報廢已完成");
  await expect(page.getByRole("row").filter({ hasText: chickenName }).filter({ hasText: "2026-11-01" })).toHaveCount(0);

  const wasteResponse = await page.request.get("/api/v1/waste-records");
  expect(wasteResponse.ok()).toBeTruthy();
  const waste = (await wasteResponse.json()).items.find((item: { batch_id: number }) => item.batch_id === batch.id);
  expect(waste).toMatchObject({ quantity: "2.000", quantity_after: "0.000" });
  const ledgerResponse = await page.request.get(`/api/v1/inventory/batches/${batch.id}/transactions`);
  expect(ledgerResponse.ok()).toBeTruthy();
  expect((await ledgerResponse.json()).items).toContainEqual(expect.objectContaining({
    type: "WASTE", quantity_delta: "-2.000", quantity_after: "0.000",
  }));
});

test("TC-SM-01 步驟 8：管理者盤點批次 B 為 6 @sm01-after-d1", async ({ page }) => {
  await login(page);
  await page.goto("/stocktakes");
  await page.getByRole("button", { name: "開始多項盤點" }).click();
  await page.getByLabel("搜尋食材或批號").fill(chickenName);
  const batchB = page.getByRole("row").filter({ hasText: chickenName }).filter({ hasText: "2026-11-07" }).first();
  await expect(batchB).toBeVisible();
  await batchB.getByRole("button", { name: /加入/ }).click();
  await page.getByLabel(/實際量/).fill("6");
  await choose(page, /盤點原因/, "日常");
  await page.getByRole("button", { name: "預覽盤點差額" }).click();
  await expect(page.getByRole("table", { name: "盤點預覽" })).toContainText("-1.000");
  await page.getByRole("button", { name: "確認盤點" }).click();
  await expect(page.getByRole("status", { name: "盤點已完成" })).toBeVisible();
});

test("TC-SM-01 步驟 9–11：併發領用、重送確認及員工盤點權限 @sm01-after-d1", async ({ browser }, testInfo) => {
  const contextA = await browser.newContext({
    baseURL,
    recordVideo: { dir: testInfo.outputPath("staff-a-video") },
  });
  const contextB = await browser.newContext({
    baseURL,
    recordVideo: { dir: testInfo.outputPath("staff-b-video") },
  });
  const staffA = await contextA.newPage();
  const staffB = await contextB.newPage();
  try {
    await Promise.all([login(staffA, "STAFF"), login(staffB, "STAFF")]);
    const prepareIssue = async (issuePage: Page) => {
      await issuePage.goto("/issues/new");
      await issuePage.getByPlaceholder("搜尋食材名稱").fill(chickenName);
      await issuePage.getByRole("option", { name: chickenName }).click();
      await issuePage.getByLabel("需要數量").fill("4");
      await issuePage.getByRole("button", { name: "取得建議" }).click();
      await expect(issuePage.locator("tr[data-batch]")).toHaveCount(1);
      await expect(issuePage.locator("tr[data-batch]").first()).toContainText(displayedQuantity("6"));
    };
    await Promise.all([prepareIssue(staffA), prepareIssue(staffB)]);
    await Promise.all([
      staffA.getByRole("button", { name: "確認領用" }).click(),
      staffB.getByRole("button", { name: "確認領用" }).click(),
    ]);
    await expect.poll(async () => {
      const doneA = await staffA.getByRole("status", { name: /已領用/ }).isVisible().catch(() => false);
      const failedA = await staffA.getByRole("alert", { name: /領用沒有完成/ }).isVisible().catch(() => false);
      const doneB = await staffB.getByRole("status", { name: /已領用/ }).isVisible().catch(() => false);
      const failedB = await staffB.getByRole("alert", { name: /領用沒有完成/ }).isVisible().catch(() => false);
      return (doneA || failedA) && (doneB || failedB);
    }).toBe(true);
    const outcomes = await Promise.all([
      staffA.getByRole("status", { name: /已領用/ }).isVisible().catch(() => false),
      staffB.getByRole("status", { name: /已領用/ }).isVisible().catch(() => false),
    ]);
    expect(outcomes.filter(Boolean)).toHaveLength(1);
    const failures = [staffA, staffB].map((issuePage) => issuePage.getByRole("alert", { name: /領用沒有完成/ }));
    await expect(failures[outcomes[0] ? 1 : 0]).toBeVisible();
    await expect(failures[outcomes[0] ? 1 : 0]).toContainText(displayedQuantity("2"));

    const adminContext = await browser.newContext({
      baseURL,
      recordVideo: { dir: testInfo.outputPath("admin-video") },
    });
    const adminPage = await adminContext.newPage();
    await login(adminPage, "ADMIN");

    // Replay the already confirmed seed receipt through the authenticated browser session.
    const optionResponse = await adminPage.request.get(`/api/v1/goods-receipts/options/ingredients?search=${encodeURIComponent(chickenName)}`);
    expect(optionResponse.ok()).toBeTruthy();
    const option = (await optionResponse.json()).items.find((item: { name: string }) => item.name === chickenName);
    expect(option).toBeTruthy();
    const receiptResponse = await adminPage.request.get(`/api/v1/goods-receipts?ingredient_id=${option.id}&page_size=100`);
    expect(receiptResponse.ok()).toBeTruthy();
    const receipts = (await receiptResponse.json()).items as { id: number; items: { ingredient_name: string }[] }[];
    const receipt = receipts.find((item) => item.items.some((line) => line.ingredient_name === chickenName));
    expect(receipt).toBeTruthy();
    const firstConfirm = await adminPage.request.post(`/api/v1/goods-receipts/${receipt!.id}/confirm`);
    const replayConfirm = await adminPage.request.post(`/api/v1/goods-receipts/${receipt!.id}/confirm`);
    expect(firstConfirm.ok()).toBeTruthy();
    expect(await replayConfirm.json()).toEqual(await firstConfirm.json());

    const staffCheckContext = await browser.newContext({
      baseURL,
      recordVideo: { dir: testInfo.outputPath("staff-check-video") },
    });
    const staffCheckPage = await staffCheckContext.newPage();
    try {
      await login(staffCheckPage, "STAFF");
      await staffCheckPage.goto("/stocktakes");
      await expect(staffCheckPage.getByText("只有管理者可以盤點")).toBeVisible();
      await adminPage.goto("/stocktakes");
      await expect(adminPage.getByRole("button", { name: "開始多項盤點" })).toBeVisible();
      await adminPage.goto("/reports?start_date=2026-10-29&end_date=2026-11-02");
      const chickenStats = adminPage.getByRole("row").filter({ hasText: chickenName });
      const chickenCells = chickenStats.locator("td");
      await expect(chickenCells.nth(1)).toContainText(/進貨.*13\.000/);
      await expect(chickenCells.nth(1)).toContainText(/領用.*-8\.000/);
      await expect(chickenCells.nth(1)).toContainText(/報廢.*-2\.000/);
      await expect(chickenCells.nth(1)).toContainText(/盤虧.*-1\.000/);
      await expect(chickenCells.nth(2)).toContainText(/0\.000.*2\.000/);
    } finally {
      await staffCheckContext.close();
      await adminContext.close();
    }
  } finally {
    await contextA.close();
    await contextB.close();
  }
});

test("TC-SM-02 管理者後台：建立主檔、進貨、庫存、盤點與統計 @sm02", async ({ page }) => {
  await login(page);
  const suffix = `PW-${Date.now()}`;
  const ingredientName = `Playwright 食材 ${suffix}`;
  const supplierName = `Playwright 供應商 ${suffix}`;
  const locationName = `Playwright 冷藏庫 ${suffix}`;

  await page.goto("/ingredients");
  await page.getByRole("button", { name: "新增食材" }).click();
  const ingredientDialog = page.getByRole("dialog");
  await ingredientDialog.getByLabel("名稱（必填）").fill(ingredientName);
  await choose(page, "分類", "肉品海鮮");
  await ingredientDialog.getByLabel("庫存單位（必填）").fill("公斤");
  await choose(page, "保存方式（必填）", "冷藏");
  await ingredientDialog.getByLabel("安全庫存量").fill("2");
  await ingredientDialog.getByRole("button", { name: "儲存", exact: true }).click();
  await expect(page.getByText(ingredientName, { exact: true })).toBeVisible();

  await page.goto("/suppliers");
  await page.getByRole("button", { name: "新增供應商" }).click();
  const supplierDialog = page.getByRole("dialog");
  await supplierDialog.getByLabel("名稱（必填）").fill(supplierName);
  await supplierDialog.getByLabel("電話").fill("02-5550-0199");
  await supplierDialog.getByRole("button", { name: "儲存", exact: true }).click();
  await expect(page.getByText(supplierName, { exact: true })).toBeVisible();

  await page.goto("/storage-locations");
  await page.getByRole("button", { name: "新增位置" }).click();
  const locationDialog = page.getByRole("dialog");
  await locationDialog.getByLabel("位置代碼").fill(suffix);
  await locationDialog.getByLabel(/^名稱/).fill(locationName);
  await choose(page, "儲存類型", "冷藏");
  await locationDialog.getByRole("button", { name: "儲存", exact: true }).click();
  await expect(page.getByText(locationName, { exact: true })).toBeVisible();

  await page.goto("/goods-receipts/new");
  await choose(page, "供應商", supplierName);
  await page.getByLabel("進貨日期").fill("2026-10-31");
  await choose(page, "食材", ingredientName);
  await page.getByLabel(/數量/).fill("5");
  await page.getByLabel("單價").fill("30");
  await page.getByLabel("到期日").fill("2026-11-07");
  await choose(page, "入庫位置", new RegExp(locationName));
  await page.getByRole("button", { name: "儲存草稿" }).click();
  await expect(page).toHaveURL(/\/goods-receipts\/\d+/);
  await page.getByRole("button", { name: "確認入庫" }).click();
  await expect(page.getByRole("status")).toContainText("進貨已確認入庫");

  await page.goto("/inventory");
  await page.getByLabel("食材名稱").fill(ingredientName);
  await expect(page.getByText(/庫存量：5\.000|庫存量：5/).first()).toBeVisible();
  await page.getByRole("link", { name: `查看批次：${ingredientName}` }).click();
  await expect(page.getByText(ingredientName).first()).toBeVisible();

  await page.goto("/stocktakes");
  await page.getByRole("button", { name: "開始多項盤點" }).click();
  await page.getByLabel("搜尋食材或批號").fill(ingredientName);
  const batchRow = page.getByRole("row").filter({ hasText: ingredientName }).first();
  await batchRow.getByRole("button", { name: /加入/ }).click();
  const actual = page.getByLabel(/實際量/);
  await actual.fill("4");
  await choose(page, /盤點原因/, "日常");
  await page.getByRole("button", { name: "預覽盤點差額" }).click();
  await expect(page.getByRole("table", { name: "盤點預覽" })).toContainText("-1.000");
  await page.getByRole("button", { name: "確認盤點" }).click();
  await expect(page.getByRole("status", { name: "盤點已完成" })).toBeVisible();

  await page.goto("/reports?start_date=2026-10-31&end_date=2026-10-31");
  const ingredientStats = page.getByRole("row").filter({ hasText: ingredientName });
  const ingredientCells = ingredientStats.locator("td");
  await expect(ingredientCells.nth(1)).toContainText(/進貨.*\+5\.000/);
  await expect(ingredientCells.nth(1)).toContainText(/盤虧.*-1\.000/);
  await expect(ingredientCells.nth(2)).toContainText(/0\.000.*4\.000/);
});
