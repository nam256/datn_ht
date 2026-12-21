import { expect, test } from "@playwright/test";

// Mô phỏng đổi Wi‑Fi: API lan-origins trả IP khác → QR phải tự cập nhật, không cần bấm nút.
test("QR truy xuất tự đổi IP khi máy tính đổi mạng", async ({ page }) => {
  let currentIp = "192.168.1.5";
  await page.route("**/reports/lan-origins*", async (route) => {
    const origin = `http://${currentIp}:5173`;
    await route.fulfill({
      json: {
        frontend_port: 5173,
        origins: [origin],
        ips: [currentIp],
        interfaces: [{ name: "Wi-Fi", ip: currentIp, origin, virtual: false, active: true }],
      },
    });
  });

  await page.goto("/login");
  await page.getByLabel("Tên đăng nhập").fill("admin");
  await page.getByPlaceholder("Nhập mật khẩu").fill("admin123");
  await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await expect(page).toHaveURL(/\/$/);

  await page.goto("/trace?batch=NVL-QRTEST");
  const target = page.locator(".trace-qr a[href*='/trace?batch=']");
  await expect(target).toContainText("http://192.168.1.5:5173/trace", { timeout: 15_000 });

  currentIp = "10.20.30.40"; // đổi sang Wi‑Fi khác
  await expect(target).toContainText("http://10.20.30.40:5173/trace", { timeout: 15_000 });
  await expect(page.getByText(/đã tự cập nhật IP và QR/)).toBeVisible();
});

test("trang Báo cáo không còn biên bản pha trộn", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Tên đăng nhập").fill("admin");
  await page.getByPlaceholder("Nhập mật khẩu").fill("admin123");
  await page.getByRole("button", { name: "Đăng nhập", exact: true }).click();
  await expect(page).toHaveURL(/\/$/);
  await page.goto("/reports");
  await expect(page.getByRole("heading", { name: "Kết quả sắc ký khí" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Biên bản pha trộn" })).toHaveCount(0);
  await expect(page.locator(".reports-page .report-section")).toHaveCount(8);
  await expect(page.locator(".reports-page .ops-summary__item").first().locator("strong")).toHaveText("8");
});
