from playwright.sync_api import sync_playwright
from concurrent.futures import ThreadPoolExecutor
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font
from datetime import datetime
import time

# === CONFIG ===
URL_TO_TEST = "https://www.tommyjohn.com/collections/mens-all"
EXCEL_FILE = "playwright_metrics.xlsx"
NUM_USERS = 10
THRESHOLD_MS = 2000  # Load time threshold

# Create Excel workbook and headers
wb = Workbook()
ws = wb.active
ws.title = "Metrics"
ws.append([
    "User ID", "Page", "Load Time (ms)", "DOMContentLoaded (ms)",
    "FCP (ms)", "Timestamp", "Status"
])
bold_font = Font(bold=True)
for cell in ws["1:1"]:
    cell.font = bold_font

# Function to run a simulated user
def simulate_user(user_id: int):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        start = time.time()
        page.goto(URL_TO_TEST)
        page.wait_for_load_state("load")
        load_time = (time.time() - start) * 1000  # ms

        metrics = page.evaluate("""() => {
            const timing = performance.timing;
            const paint = performance.getEntriesByType("paint");
            const fcp = paint.find(e => e.name === "first-contentful-paint")?.startTime || 0;
            return {
                domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                fcp: fcp
            };
        }""")

        status = "PASS" if load_time <= THRESHOLD_MS else "FAIL"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Add row to Excel sheet
        ws.append([
            f"User-{user_id}",
            URL_TO_TEST,
            int(load_time),
            int(metrics["domContentLoaded"]),
            int(metrics["fcp"]),
            timestamp,
            status
        ])

        print(f"[User {user_id}] Load: {int(load_time)} ms | Status: {status}")
        browser.close()

# Simulate users concurrently
with ThreadPoolExecutor(max_workers=NUM_USERS) as executor:
    executor.map(simulate_user, range(1, NUM_USERS + 1))

# === Add Load Time Chart ===
chart = LineChart()
chart.title = "Page Load Time per User"
chart.style = 10
chart.y_axis.title = "Load Time (ms)"
chart.x_axis.title = "User ID"

data = Reference(ws, min_col=3, min_row=1, max_row=NUM_USERS + 1)
cats = Reference(ws, min_col=1, min_row=2, max_row=NUM_USERS + 1)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "I2")  # Position chart on Excel sheet

# Save Excel file
wb.save(EXCEL_FILE)
print(f"\n✅ Excel report saved: {EXCEL_FILE}")