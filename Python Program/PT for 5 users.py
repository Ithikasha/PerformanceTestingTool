from playwright.sync_api import sync_playwright
from concurrent.futures import ThreadPoolExecutor
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference

# ================= CONFIGURATION =================
URL_TO_TEST = "https://www.tommyjohn.com/collections/new-arrivals"
USERS = 5
THRESHOLDS = {
    "fp_fcp_diff": 500,     # ms
    "load_dcl_diff": 1000   # ms
}
RETRIES = 1
TIMEOUT = 60000  # 60 seconds

# ==================================================

def safe_goto(page, url, retries=1):
    """Goto with retries and domcontentloaded wait."""
    for attempt in range(retries + 1):
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=TIMEOUT)
            return True
        except Exception as e:
            if attempt == retries:
                print(f"[ERROR] Failed to load after {retries+1} attempts: {e}")
                return False

def simulate_user(user_id):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        if not safe_goto(page, URL_TO_TEST, RETRIES):
            browser.close()
            return (f"User-{user_id}", None, None)

        # Collect performance metrics
        metrics = page.evaluate(
            """() => {
                const perf = performance.getEntriesByType('navigation')[0];
                const fp = performance.getEntriesByName('first-paint')[0]?.startTime || 0;
                const fcp = performance.getEntriesByName('first-contentful-paint')[0]?.startTime || 0;
                return {
                    fp: Math.round(fp),
                    fcp: Math.round(fcp),
                    loadTime: Math.round(perf.loadEventEnd),
                    dcl: Math.round(perf.domContentLoadedEventEnd)
                };
            }"""
        )

        # Calculate differences
        diffs = {
            "fp_fcp_diff": metrics["fcp"] - metrics["fp"],
            "load_dcl_diff": metrics["loadTime"] - metrics["dcl"]
        }

        browser.close()
        return (f"User-{user_id}", metrics, diffs)

# Run test for multiple users
results = []
with ThreadPoolExecutor() as executor:
    futures = [executor.submit(simulate_user, i + 1) for i in range(USERS)]
    for f in futures:
        results.append(f.result())

# Save to Excel
wb = Workbook()
ws = wb.active
ws.title = "Performance Results"

# Headers
ws.append(["User", "FP (ms)", "FCP (ms)", "Load Time (ms)", "DCL (ms)",
           "FP-FCP Diff (ms)", "Load-DCL Diff (ms)",
           "FP-FCP Status", "Load-DCL Status"])

# Data rows
for user, metrics, diffs in results:
    if metrics is None:
        ws.append([user, "FAIL", "FAIL", "FAIL", "FAIL", "FAIL", "FAIL", "FAIL", "FAIL"])
    else:
        fp_fcp_status = "PASS" if diffs["fp_fcp_diff"] <= THRESHOLDS["fp_fcp_diff"] else "FAIL"
        load_dcl_status = "PASS" if diffs["load_dcl_diff"] <= THRESHOLDS["load_dcl_diff"] else "FAIL"
        ws.append([
            user,
            metrics["fp"], metrics["fcp"], metrics["loadTime"], metrics["dcl"],
            diffs["fp_fcp_diff"], diffs["load_dcl_diff"],
            fp_fcp_status, load_dcl_status
        ])

# Auto-generate Load Time chart
chart = BarChart()
chart.title = "Load Time per User"
chart.x_axis.title = "User"
chart.y_axis.title = "Load Time (ms)"
data = Reference(ws, min_col=4, min_row=1, max_row=len(results) + 1)
cats = Reference(ws, min_col=1, min_row=2, max_row=len(results) + 1)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
ws.add_chart(chart, "K2")

# Save
wb.save("performance_results.xlsx")
print("✅ Performance test completed. Results saved to 'performance_results.xlsx'")
