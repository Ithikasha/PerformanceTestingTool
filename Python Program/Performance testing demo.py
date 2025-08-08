# from playwright.sync_api import sync_playwright
# import json

# # Define performance thresholds in milliseconds
# thresholds = {
#     "domContentLoaded": 2000,
#     "loadTime": 5000,
#     "responseTime": 1000,
#     "firstPaint": 1500,
#     "firstContentfulPaint": 2000
# }

# def compare_metrics(metrics, page_name):
#     print(f"\n📊 Performance for: {page_name}")
#     for key, value in metrics.items():
#         threshold = thresholds.get(key, float('inf'))
#         status = "✅ PASS" if value <= threshold else "❌ FAIL"
#         print(f"{key}: {value:.2f} ms (Threshold: {threshold} ms) => {status}")

# with sync_playwright() as p:
#     browser = p.chromium.launch(headless=True)
#     context = browser.new_context()
#     page = context.new_page()

#     # --------------------------------
#     # 1. New Arrivals Page
#     # --------------------------------
#     page.goto("https://www.tommyjohn.com/collections/new-arrivals")
#     page.wait_for_load_state("load")
#     page.screenshot(path="new_arrivals.png")

#     metrics1 = page.evaluate("""() => {
#         const timing = performance.timing;
#         const perfEntries = performance.getEntriesByType('paint');
#         const firstPaint = perfEntries.find(e => e.name === 'first-paint')?.startTime || 0;
#         const fcp = perfEntries.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

#         return {
#             domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
#             loadTime: timing.loadEventEnd - timing.navigationStart,
#             responseTime: timing.responseEnd - timing.requestStart,
#             firstPaint: firstPaint,
#             firstContentfulPaint: fcp
#         };
#     }""")

#     compare_metrics(metrics1, "New Arrivals")

#     # --------------------------------
#     # 2. Sale Page
#     # --------------------------------
#     page.goto("https://www.tommyjohn.com/collections/mens-all")
#     page.wait_for_load_state("load")

#     entries = page.evaluate("""() => {
#         return performance.getEntriesByType('navigation');
#     }""")

#     metrics2 = page.evaluate("""() => {
#         const timing = performance.timing;
#         const perfEntries = performance.getEntriesByType('paint');
#         const firstPaint = perfEntries.find(e => e.name === 'first-paint')?.startTime || 0;
#         const fcp = perfEntries.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

#         return {
#             domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
#             loadTime: timing.loadEventEnd - timing.navigationStart,
#             responseTime: timing.responseEnd - timing.requestStart,
#             firstPaint: firstPaint,
#             firstContentfulPaint: fcp
#         };
#     }""")

#     compare_metrics(metrics2, "Sale Page")

#     # --------------------------------
#     # Save data to files
#     # --------------------------------
#     with open("metrics_new_arrivals.json", "w") as f:
#         json.dump(metrics1, f, indent=2)

#     with open("metrics_sale.json", "w") as f:
#         json.dump(metrics2, f, indent=2)

#     with open("navigation_entries.json", "w") as f:
#         json.dump(entries, f, indent=2)

#     browser.close()
#---------------------Converting theresult into excel------------------------
# from playwright.sync_api import sync_playwright
# import json
# from openpyxl import Workbook
# from openpyxl.styles import PatternFill

# # Define performance thresholds in milliseconds
# thresholds = {
#     "domContentLoaded": 2000,
#     "loadTime": 5000,
#     "responseTime": 1000,
#     "firstPaint": 1500,
#     "firstContentfulPaint": 2000
# }

# def compare_metrics(metrics):
#     result = {}
#     for key, value in metrics.items():
#         threshold = thresholds.get(key, float('inf'))
#         result[key] = {
#             "value": round(value, 2),
#             "status": "PASS" if value <= threshold else "FAIL"
#         }
#     return result

# def get_metrics(page):
#     return page.evaluate("""() => {
#         const timing = performance.timing;
#         const perfEntries = performance.getEntriesByType('paint');
#         const firstPaint = perfEntries.find(e => e.name === 'first-paint')?.startTime || 0;
#         const fcp = perfEntries.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

#         return {
#             domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
#             loadTime: timing.loadEventEnd - timing.navigationStart,
#             responseTime: timing.responseEnd - timing.requestStart,
#             firstPaint: firstPaint,
#             firstContentfulPaint: fcp
#         };
#     }""")

# with sync_playwright() as p:
#     browser = p.chromium.launch(headless=True)
#     context = browser.new_context()
#     page = context.new_page()

#     # --- Page 1 ---
#     page.goto("https://www.tommyjohn.com/collections/new-arrivals")
#     page.wait_for_load_state("load")
#     metrics1 = get_metrics(page)
#     result1 = compare_metrics(metrics1)

#     # --- Page 2 ---
#     page.goto("https://www.tommyjohn.com/collections/mens-all")
#     page.wait_for_load_state("load")
#     metrics2 = get_metrics(page)
#     result2 = compare_metrics(metrics2)

#     browser.close()

# # --- Save to Excel ---
# wb = Workbook()
# ws = wb.active
# ws.title = "Performance Metrics"

# # Header
# ws.append(["Metric", "Threshold (ms)", "New Arrivals Value", "New Arrivals Status",
#            "Sale Page Value", "Sale Page Status"])

# # Colors
# red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
# green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

# for metric in thresholds.keys():
#     row = [
#         metric,
#         thresholds[metric],
#         result1[metric]["value"], result1[metric]["status"],
#         result2[metric]["value"], result2[metric]["status"]
#     ]
#     ws.append(row)

# # Apply conditional formatting for Status columns (D, F)
# for col in [4, 6]:
#     for cell in ws.iter_cols(min_col=col, max_col=col, min_row=2):
#         for c in cell:
#             if c.value == "FAIL":
#                 c.fill = red_fill
#             elif c.value == "PASS":
#                 c.fill = green_fill

# # Save file
# wb.save("performance_results.xlsx")

# print("✅ Results saved to performance_results.xlsx")

#---------------stored the data in excel with two different pages-------------


# from playwright.sync_api import sync_playwright
# import json
# from openpyxl import Workbook
# from openpyxl.styles import PatternFill

# # Define performance thresholds in milliseconds
# thresholds = {
#     "domContentLoaded": 2000,
#     "loadTime": 5000,
#     "responseTime": 1000,
#     "firstPaint": 1500,
#     "firstContentfulPaint": 2000
# }

# # Colors for Excel
# red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
# green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

# def compare_metrics(metrics):
#     results = []
#     for key, value in metrics.items():
#         threshold = thresholds.get(key, float('inf'))
#         status = "PASS" if value <= threshold else "FAIL"
#         results.append((key, value, threshold, status))
#     return results

# with sync_playwright() as p:
#     browser = p.chromium.launch(headless=False)
#     context = browser.new_context()
#     page = context.new_page()

#     # Pages to test
#     pages = [
#         ("New Arrivals", "https://www.tommyjohn.com/collections/new-arrivals"),
#         ("Sale Page", "https://www.tommyjohn.com/collections/mens-all")
#     ]

#     all_results = []

#     for page_name, url in pages:
#         page.goto(url)
#         page.wait_for_load_state("load")
#         page.screenshot(path=f"{page_name}.png")

#         metrics = page.evaluate("""() => {
#             const timing = performance.timing;
#             const perfEntries = performance.getEntriesByType('paint');
#             const firstPaint = perfEntries.find(e => e.name === 'first-paint')?.startTime || 0;
#             const fcp = perfEntries.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

#             return {
#                 domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
#                 loadTime: timing.loadEventEnd - timing.navigationStart,
#                 responseTime: timing.responseEnd - timing.requestStart,
#                 firstPaint: firstPaint,
#                 firstContentfulPaint: fcp
#             };
#         }""")

#         results = compare_metrics(metrics)
#         for metric, value, threshold, status in results:
#             all_results.append([page_name, metric, value, threshold, status])

#     browser.close()

# # Save to Excel
# wb = Workbook()
# ws = wb.active
# ws.title = "Performance Metrics"
# ws.append(["Page Name", "Metric", "Value (ms)", "Threshold (ms)", "Status"])

# for row in all_results:
#     ws.append(row)

# # Apply conditional formatting
# for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
#     for cell in row:
#         if cell.value == "FAIL":
#             cell.fill = red_fill
#         elif cell.value == "PASS":
#             cell.fill = green_fill

# wb.save("performance_report.xlsx")
# print("✅ Report saved as performance_report.xlsx")

##### ------------------Used to add users----------------
# from playwright.sync_api import sync_playwright
# import json
# from openpyxl import Workbook
# from openpyxl.styles import PatternFill
# from concurrent.futures import ThreadPoolExecutor

# # Thresholds in milliseconds
# thresholds = {
#     "domContentLoaded": 2000,
#     "loadTime": 5000,
#     "responseTime": 1000,
#     "firstPaint": 1500,
#     "firstContentfulPaint": 2000
# }

# # Colors for Excel
# red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
# green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

# pages_to_test = [
#     ("New Arrivals", "https://www.tommyjohn.com/collections/new-arrivals"),
#     ("Sale Page", "https://www.tommyjohn.com/collections/mens-all")
# ]

# def compare_metrics(metrics):
#     results = []
#     for key, value in metrics.items():
#         threshold = thresholds.get(key, float('inf'))
#         status = "PASS" if value <= threshold else "FAIL"
#         results.append((key, value, threshold, status))
#     return results

# def run_test_for_user(user_id):
#     results = []
#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=True)
#         context = browser.new_context()
#         page = context.new_page()

#         for page_name, url in pages_to_test:
#             page.goto(url)
#             page.wait_for_load_state("load")

#             metrics = page.evaluate("""() => {
#                 const timing = performance.timing;
#                 const perfEntries = performance.getEntriesByType('paint');
#                 const firstPaint = perfEntries.find(e => e.name === 'first-paint')?.startTime || 0;
#                 const fcp = perfEntries.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

#                 return {
#                     domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
#                     loadTime: timing.loadEventEnd - timing.navigationStart,
#                     responseTime: timing.responseEnd - timing.requestStart,
#                     firstPaint: firstPaint,
#                     firstContentfulPaint: fcp
#                 };
#             }""")

#             cmp_results = compare_metrics(metrics)
#             for metric, value, threshold, status in cmp_results:
#                 results.append([f"User {user_id}", page_name, metric, value, threshold, status])

#         browser.close()
#     return results

# # Run 5 users in parallel
# all_results = []
# with ThreadPoolExecutor(max_workers=5) as executor:
#     futures = [executor.submit(run_test_for_user, user_id) for user_id in range(1, 6)]
#     for future in futures:
#         all_results.extend(future.result())

# # Save results to Excel
# wb = Workbook()
# ws = wb.active
# ws.title = "Performance Metrics"
# ws.append(["User", "Page Name", "Metric", "Value (ms)", "Threshold (ms)", "Status"])

# for row in all_results:
#     ws.append(row)

# # Apply conditional formatting
# for row in ws.iter_rows(min_row=2, min_col=6, max_col=6):
#     for cell in row:
#         if cell.value == "FAIL":
#             cell.fill = red_fill
#         elif cell.value == "PASS":
#             cell.fill = green_fill

# wb.save("performance_report.xlsx")
# print("✅ Report saved as performance_report.xlsx")

#--------------- Add charts in the code----------- working fine

from playwright.sync_api import sync_playwright
import json
from openpyxl import Workbook
from openpyxl.styles import PatternFill
from openpyxl.chart import BarChart, Reference
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

# Thresholds in milliseconds
thresholds = {
    "domContentLoaded": 12500,
    "loadTime": 17500,
    "responseTime": 1500,
    "firstPaint": 2500,
    "firstContentfulPaint": 2500
}

# Colors for Excel
red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

pages_to_test = [
    ("New Arrivals", "https://www.tommyjohn.com/collections/new-arrivals"),
    ("Sale 1 Page", "https://www.tommyjohn.com/collections/mens-all"),
    ("Sale 2 Page","https://www.tommyjohn.com/collections/womens-all")
]

def compare_metrics(metrics):
    results = []
    for key, value in metrics.items():
        threshold = thresholds.get(key, float('inf'))
        status = "PASS" if value <= threshold else "FAIL"
        results.append((key, value, threshold, status))
    return results

def run_test_for_user(user_id):
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        for page_name, url in pages_to_test:
            page.goto(url)
            page.wait_for_load_state("load")

            metrics = page.evaluate("""() => {
                const timing = performance.timing;
                const perfEntries = performance.getEntriesByType('paint');
                const firstPaint = perfEntries.find(e => e.name === 'first-paint')?.startTime || 0;
                const fcp = perfEntries.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

                return {
                    domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                    loadTime: timing.loadEventEnd - timing.navigationStart,
                    responseTime: timing.responseEnd - timing.requestStart,
                    firstPaint: firstPaint,
                    firstContentfulPaint: fcp
                };
            }""")

            cmp_results = compare_metrics(metrics)
            for metric, value, threshold, status in cmp_results:
                results.append([f"User {user_id}", page_name, metric, value, threshold, status])

        browser.close()
    return results

# Run 5 users in parallel
# all_results = []
# with ThreadPoolExecutor(max_workers=5) as executor:
#     futures = [executor.submit(run_test_for_user, user_id) for user_id in range(1, 6)]
#     for future in futures:
#         all_results.extend(future.result())

all_results = []
max_users = 100

with ThreadPoolExecutor(max_workers=max_users) as executor:
    futures = {
        executor.submit(run_test_for_user, user_id): user_id
        for user_id in range(1, max_users + 1)
    }

    for future in as_completed(futures):
        user_id = futures[future]
        try:
            result = future.result()
            if result:  # Ensure it's not None
                all_results.extend(result)
            print(f"User {user_id} completed successfully.")
        except Exception as e:
            print(f"User {user_id} failed with error: {e}")

print("All results collected:", all_results)

# Save results to Excel
wb = Workbook()
ws = wb.active
ws.title = "Performance Metrics"
ws.append(["User", "Page Name", "Metric", "Value (ms)", "Threshold (ms)", "Status"])

for row in all_results:
    ws.append(row)

# Apply conditional formatting
for row in ws.iter_rows(min_row=2, min_col=6, max_col=6):
    for cell in row:
        if cell.value == "FAIL":
            cell.fill = red_fill
        elif cell.value == "PASS":
            cell.fill = green_fill

# Prepare Pass/Fail summary for stacked bar chart
summary_ws = wb.create_sheet(title="Summary Chart")
summary_ws.append(["Metric", "Pass Count", "Fail Count"])

metric_counts = defaultdict(lambda: {"PASS": 0, "FAIL": 0})
for _, _, metric, _, _, status in all_results:
    metric_counts[metric][status] += 1

for metric, counts in metric_counts.items():
    summary_ws.append([metric, counts["PASS"], counts["FAIL"]])

# Create stacked bar chart
chart = BarChart()
chart.type = "col"
chart.grouping = "stacked"
chart.title = "Pass vs Fail per Metric"
chart.y_axis.title = "Count"
chart.x_axis.title = "Metric"

data = Reference(summary_ws, min_col=2, max_col=3, min_row=1, max_row=summary_ws.max_row)
cats = Reference(summary_ws, min_col=1, min_row=2, max_row=summary_ws.max_row)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
chart.height = 10
chart.width = 15

summary_ws.add_chart(chart, "E2")

# Save file
wb.save("performance_reports.xlsx")
print("✅ Report with stacked chart saved as performance_report.xlsx")

