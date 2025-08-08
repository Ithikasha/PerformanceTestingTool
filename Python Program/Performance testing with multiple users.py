import subprocess
subprocess.run(["playwright", "install", "chromium"], check=True)

from playwright.sync_api import sync_playwright
from concurrent.futures import ThreadPoolExecutor
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font
from openpyxl.styles import Font, PatternFill
from datetime import datetime
from concurrent.futures import as_completed
import time

# === CONFIG ===
URL_TO_TEST = "https://www.tommyjohn.com/collections/mens-all"
EXCEL_FILE = "playwright_metrics2.xlsx"
NUM_USERS = 5
#THRESHOLD_MS = 18600  # Load time threshold
THRESHOLDS = {
    "EXCELLENT": 15200,
    "GOOD": 22600,
    "SLOW": 27500,
}

# THRESHOLDS = {
#     "EXCELLENT": 800,
#     "GOOD": 1000,
#     "SLOW": 1500,
# }

# Fill Colors
STATUS_COLORS = {
    "EXCELLENT": PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),  # Light Green
    "GOOD": PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),       # Pale Green
    "SLOW": PatternFill(start_color="FFF4CC", end_color="FFF4CC", fill_type="solid"),       # Light Yellow
    "FAIL": PatternFill(start_color="F4CCCC", end_color="F4CCCC", fill_type="solid"),       # Light Red
}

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

        page.goto(URL_TO_TEST)
        page.wait_for_load_state("load")

        metrics = page.evaluate("""() => {
            const timing = performance.timing;
            const paint = performance.getEntriesByType("paint");
            const fcp = paint.find(e => e.name === "first-contentful-paint")?.startTime || 0;

            return {
                loadTime: timing.loadEventEnd - timing.navigationStart,
                domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                fcp: fcp
            };
        }""")

        load_time = metrics["loadTime"]
        status = "PASS" if load_time <= THRESHOLDS else "FAIL"
        # Determine test result
        #result = "PASS" if load_time <= THRESHOLDS["GOOD"] else "FAIL"

    # Status Assignment
        if load_time <= THRESHOLDS["EXCELLENT"]:
            status = "EXCELLENT"
        elif load_time <= THRESHOLDS["GOOD"]:
            status = "GOOD"
        elif load_time <= THRESHOLDS["SLOW"]:
            status = "SLOW"
        else:
            status = "FAIL"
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

        # Apply color fill to the status cell
        status_cell = ws.cell(row=ws.max_row, column=7)  # Status column
        status_cell.fill = STATUS_COLORS.get(status, PatternFill(fill_type=None))

        print(f"[User {user_id}] Load: {int(load_time)} ms | DCL: {int(metrics['domContentLoaded'])} ms | FCP: {int(metrics['fcp'])} ms | Status: {status}")
        browser.close()

        
# Simulate users concurrently
# results = []
# with ThreadPoolExecutor(max_workers=NUM_USERS) as executor:
#     futures = [executor.submit(simulate_user, i) for i in range(1, NUM_USERS + 1)]
#     for future in as_completed(futures):
#         results.append(future.result)

# # Sort results by user_id
# results.sort(key=lambda x: x["user_id"])
with ThreadPoolExecutor(max_workers=NUM_USERS) as executor:
    executor.map(simulate_user, range(1, NUM_USERS + 1))

# for result in results:
#     ws.append(result["row"])
#     status_cell = ws.cell(row=ws.max_row, column=7)  # Column 7 = Status
#     status_cell.fill = STATUS_COLORS.get(result["status"], PatternFill(fill_type=None))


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
