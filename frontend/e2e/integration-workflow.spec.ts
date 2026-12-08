import { expect, test, type Page } from "@playwright/test";

const adminName = process.env.FOODFLOW_E2E_ADMIN_USERNAME;
const adminPassword = process.env.FOODFLOW_E2E_ADMIN_PASSWORD;
const staffName = process.env.FOODFLOW_E2E_STAFF_USERNAME;
const staffPassword = process.env.FOODFLOW_E2E_STAFF_PASSWORD;
const baseURL = process.env.E2E_BASE_URL ?? "http://127.0.0.1:5173";
const chicken = "雞胸肉";

async function login(page: Page, role: "ADMIN" | "STAFF") {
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

async function suggestIssue(page: Page, quantity: string) {
  await page.goto("/issues/new");
  await page.getByPlaceholder("搜尋食材名稱").fill(chicken);
  await page.getByRole("option", { name: chicken }).click();
  await page.getByLabel("需要數量").fill(quantity);
  await page.getByRole("button", { name: "取得建議" }).click();
}

test("IT-01 進貨入庫：草稿、確認及批次建立 @it-01", async ({ page }) => {
  await login(page, "ADMIN");
  await page.goto("/goods-receipts/new");
  await choose(page, "供應商", "順發生鮮批發");
  await page.getByLabel("進貨日期").fill("2026-10-31");

  for (const [index, amount, price, expiry] of [
    [0, "5", "120", "2026-11-01"],
    [1, "8", "115", "2026-11-07"],
  ] as const) {
    if (index === 1) await page.getByRole("button", { name: "新增明細" }).click();
    await choose(page, "食材", chicken);
    await page.getByLabel("數量（公斤）").nth(index).fill(amount);
    await page.getByLabel("單價").nth(index).fill(price);
    await page.getByLabel("到期日").nth(index).fill(expiry);
    await choose(page, "入庫位置", "COLD-A 冷藏庫 A");
  }

  await page.getByRole("button", { name: "儲存草稿" }).click();
  await expect(page).toHaveURL(/\/goods-receipts\/\d+/);
  await page.getByRole("button", { name: "確認入庫" }).click();
  await expect(page.getByRole("status").filter({ hasText: "進貨已確認入庫" })).toBeVisible();
  await page.goto("/inventory");
  await page.getByLabel("食材名稱").fill(chicken);
  await expect(page.getByText(/庫存量：13\.000/)).toBeVisible();
  await page.getByRole("link", { name: `查看批次：${chicken}` }).click();
  await expect(page.getByText("2026-11-01")).toBeVisible();
  await expect(page.getByText("2026-11-07")).toBeVisible();
});

test("IT-02 FEFO 領用：建議、改批及超量拒絕 @it-02", async ({ page }) => {
  await login(page, "STAFF");
  await suggestIssue(page, "3");
  const rows = page.locator("tr[data-batch]");
  await expect(rows).toHaveCount(2);
  await expect(rows.nth(0)).toContainText("2026-11-01");
  await rows.nth(0).getByRole("textbox").fill("3");
  await page.getByRole("button", { name: "確認領用" }).click();
  await expect(page.getByRole("status").filter({ hasText: "已領用" })).toBeVisible();

  await suggestIssue(page, "1");
  const secondRows = page.locator("tr[data-batch]");
  await secondRows.nth(0).getByRole("textbox").fill("");
  await secondRows.nth(1).getByRole("textbox").fill("1");
  await page.locator("tr[data-reason-for] input").fill("先用大包裝");
  await page.getByRole("button", { name: "確認領用" }).click();
  await expect(page.getByRole("status").filter({ hasText: "已領用" })).toBeVisible();

  await suggestIssue(page, "3");
  const excessRows = page.locator("tr[data-batch]");
  await excessRows.nth(1).getByRole("textbox").fill("");
  await excessRows.nth(0).getByRole("textbox").fill("3");
  await expect(page.getByRole("alert", { name: /無法取得建議/ })).toContainText("剩餘量只有 2 公斤");
  await page.goto("/");
  const alertRow = page.getByRole("row").filter({ hasText: chicken }).filter({ hasText: "低庫存" });
  await expect(alertRow).toContainText("9.000");
  await expect(alertRow).toContainText("10.000");
});

test("IT-03 預警到報廢：過期全數報廢並核對報表 @it-03", async ({ page, browser }, testInfo) => {
  await login(page, "STAFF");
  await page.goto("/");
  const expiredBatch = page.getByRole("row").filter({ hasText: chicken }).filter({ hasText: "2026-11-01" });
  await expect(expiredBatch).toContainText("2.000");
  await expiredBatch.getByRole("button", { name: "全數報廢" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toContainText("本次核對數量：2");
  await dialog.getByRole("button", { name: "確認全數報廢" }).click();
  await expect(page.getByRole("status").filter({ hasText: "報廢已完成" })).toBeVisible();
  await expect(page.getByRole("row").filter({ hasText: chicken }).filter({ hasText: "2026-11-01" })).toHaveCount(0);

  const adminContext = await browser.newContext({
    baseURL,
    recordVideo: { dir: testInfo.outputPath("admin-report-video") },
  });
  try {
    const adminPage = await adminContext.newPage();
    await login(adminPage, "ADMIN");
    await adminPage.goto("/reports?start_date=2026-10-31&end_date=2026-11-02");
    const stats = adminPage.getByRole("row").filter({ hasText: chicken }).last();
    await expect(stats).toContainText("13.000");
    await expect(stats).toContainText("4.000");
    await expect(stats).toContainText("2.000");
    await expect(stats).toContainText("7.000");
    await adminPage.goto("/reports?start_date=2026-11-02&end_date=2026-11-02");
    await expect(adminPage.getByRole("button").filter({ hasText: chicken })).toContainText("240.00");
  } finally {
    await adminContext.close();
  }
});

test("IT-04 盤點調整：權限、過時預覽拒絕及重核 @it-04", async ({ browser }, testInfo) => {
  const staffContext = await browser.newContext({
    baseURL,
    recordVideo: { dir: testInfo.outputPath("staff-video") },
  });
  const adminContext = await browser.newContext({
    baseURL,
    recordVideo: { dir: testInfo.outputPath("admin-video") },
  });
  try {
    const staffPage = await staffContext.newPage();
    const adminPage = await adminContext.newPage();
    await login(staffPage, "STAFF");
    await staffPage.goto("/stocktakes");
    await expect(staffPage.getByText("只有管理者可以盤點")).toBeVisible();

    await login(adminPage, "ADMIN");
    await adminPage.goto("/stocktakes");
    await adminPage.getByRole("button", { name: "開始多項盤點" }).click();
    await adminPage.getByLabel("搜尋食材或批號").fill(chicken);
    const batchB = adminPage.getByRole("row").filter({ hasText: chicken }).filter({ hasText: "2026-11-07" }).first();
    await expect(batchB).toContainText("7.000");
    await batchB.getByRole("button", { name: /加入/ }).click();
    await adminPage.getByLabel(/實際量/).fill("6");
    await choose(adminPage, /盤點原因/, "其他");
    await adminPage.getByLabel(/盤點說明/).fill("月底盤點");
    await adminPage.getByRole("button", { name: "預覽盤點差額" }).click();
    await expect(adminPage.getByRole("table", { name: "盤點預覽" })).toContainText("-1.000");

    await suggestIssue(staffPage, "1");
    await staffPage.locator("tr[data-batch]").first().getByRole("textbox").fill("1");
    await staffPage.getByRole("button", { name: "確認領用" }).click();
    await expect(staffPage.getByRole("status").filter({ hasText: "已領用" })).toBeVisible();
    await adminPage.getByRole("button", { name: "確認盤點" }).click();
    await expect(adminPage.getByRole("alert")).toContainText("重新預覽並核對");

    await adminPage.getByLabel(/實際量/).fill("5");
    await adminPage.getByRole("button", { name: "預覽盤點差額" }).click();
    await expect(adminPage.getByRole("table", { name: "盤點預覽" })).toContainText("-1.000");
    await adminPage.getByRole("button", { name: "確認盤點" }).click();
    await expect(adminPage.getByRole("status", { name: "盤點已完成" })).toBeVisible();
    await adminPage.goto("/inventory");
    await adminPage.getByLabel("食材名稱").fill(chicken);
    await expect(adminPage.getByText(/庫存量：5\.000/)).toBeVisible();
  } finally {
    await staffContext.close();
    await adminContext.close();
  }
});
