# # performance_multi_metrics.py
# from playwright.sync_api import sync_playwright
# from concurrent.futures import ThreadPoolExecutor, as_completed
# from openpyxl import Workbook
# from openpyxl.styles import PatternFill, Font
# from openpyxl.chart import LineChart, Reference
# from datetime import datetime
# import traceback

# # ======= CONFIG =======
# URL_TO_TEST = "https://www.tommyjohn.com/collections/new-arrivals"
# NUM_USERS = 6                   # change to how many simulated users you want
# TIMEOUT = 60_000                # navigation timeout in ms
# RETRIES = 1                     # retry attempts for navigation
# OUTPUT_FILE = "performance_full_report.xlsx"

# # thresholds in ms (set values appropriate to your app)
# THRESHOLDS = {
#     "loadTime": 8000,
#     "domContentLoaded": 5000,
#     "firstPaint": 2000,
#     "firstContentfulPaint": 2500,
#     "ttfb": 1000,
#     "redirectTime": 500,
#     "dnsLookupTime": 300,
#     "connectTime": 500,
#     "fp_fcp_diff": 500,
#     "load_dcl_diff": 1000
# }
# # ======================

# # cell fills
# PASS_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
# FAIL_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
# ERROR_FILL = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")

# def safe_goto(page, url, retries=1):
#     """Try to goto url with retries. Returns True if success, False if final failure."""
#     for attempt in range(retries + 1):
#         try:
#             page.goto(url, wait_until="domcontentloaded", timeout=TIMEOUT)
#             return True
#         except Exception as e:
#             if attempt == retries:
#                 print(f"[safe_goto] final failure visiting {url}: {e}")
#                 return False
#             # else retry

# def collect_metrics(page):
#     """Return a dict of metrics gathered from the page (JS perf API)."""
#     return page.evaluate("""() => {
#         const nav = performance.getEntriesByType('navigation')[0] || {};
#         const paints = performance.getEntriesByType('paint') || [];
#         const resources = performance.getEntriesByType('resource') || [];

#         const firstPaint = paints.find(e => e.name === 'first-paint')?.startTime || 0;
#         const firstContentfulPaint = paints.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

#         function safeNum(v){ return (typeof v === 'number' && !isNaN(v)) ? Math.round(v) : null; }

#         return {
#             // navigation timings: properties may be undefined in some browsers
#             startTime: safeNum(nav.startTime),
#             loadEventEnd: safeNum(nav.loadEventEnd),
#             domContentLoadedEventEnd: safeNum(nav.domContentLoadedEventEnd),
#             requestStart: safeNum(nav.requestStart),
#             responseStart: safeNum(nav.responseStart),
#             redirectStart: safeNum(nav.redirectStart),
#             redirectEnd: safeNum(nav.redirectEnd),
#             domainLookupStart: safeNum(nav.domainLookupStart),
#             domainLookupEnd: safeNum(nav.domainLookupEnd),
#             connectStart: safeNum(nav.connectStart),
#             connectEnd: safeNum(nav.connectEnd),

#             // paints & resources
#             firstPaint: safeNum(firstPaint),
#             firstContentfulPaint: safeNum(firstContentfulPaint),
#             resourceCount: resources.length
#         };
#     }""")

# def compute_derived(metrics_js):
#     """Compute derived metrics (loadTime, dcl, ttfb, redirect, dns, connect) from raw nav fields."""
#     # defensive getter
#     def g(k): 
#         v = metrics_js.get(k)
#         return v if isinstance(v, (int, float)) else None

#     start = g("startTime")
#     loadEnd = g("loadEventEnd")
#     dclEnd = g("domContentLoadedEventEnd")
#     reqStart = g("requestStart")
#     respStart = g("responseStart")
#     rStart = g("redirectStart")
#     rEnd = g("redirectEnd")
#     dnsStart = g("domainLookupStart")
#     dnsEnd = g("domainLookupEnd")
#     connStart = g("connectStart")
#     connEnd = g("connectEnd")

#     result = {}
#     # loadTime and dcl relative to startTime if available
#     result["loadTime"] = (loadEnd - start) if (loadEnd is not None and start is not None) else None
#     result["domContentLoaded"] = (dclEnd - start) if (dclEnd is not None and start is not None) else None
#     result["ttfb"] = (respStart - reqStart) if (respStart is not None and reqStart is not None) else None
#     result["redirectTime"] = (rEnd - rStart) if (rEnd is not None and rStart is not None) else None
#     result["dnsLookupTime"] = (dnsEnd - dnsStart) if (dnsEnd is not None and dnsStart is not None) else None
#     result["connectTime"] = (connEnd - connStart) if (connEnd is not None and connStart is not None) else None

#     # paints
#     result["firstPaint"] = g("firstPaint")
#     result["firstContentfulPaint"] = g("firstContentfulPaint")
#     result["resourceCount"] = metrics_js.get("resourceCount", None)

#     # differences
#     if result["firstPaint"] is not None and result["firstContentfulPaint"] is not None:
#         result["fp_fcp_diff"] = result["firstContentfulPaint"] - result["firstPaint"]
#     else:
#         result["fp_fcp_diff"] = None

#     if result["loadTime"] is not None and result["domContentLoaded"] is not None:
#         result["load_dcl_diff"] = result["loadTime"] - result["domContentLoaded"]
#     else:
#         result["load_dcl_diff"] = None

#     # round numeric values
#     for k,v in list(result.items()):
#         if isinstance(v, float):
#             result[k] = round(v)
#     return result

# def metric_status(value, threshold):
#     """Return PASS/FAIL/ERROR depending on value and threshold."""
#     if value is None:
#         return "ERROR"
#     try:
#         return "PASS" if value <= threshold else "FAIL"
#     except Exception:
#         return "ERROR"

# def simulate_user(user_id):
#     """Simulate one user, collect metrics and return row-ready data."""
#     try:
#         with sync_playwright() as p:
#             browser = p.chromium.launch(headless=True)
#             context = browser.new_context()
#             page = context.new_page()

#             ok = safe_goto(page, URL_TO_TEST, retries=RETRIES)
#             if not ok:
#                 browser.close()
#                 # return error row
#                 return {"user": f"User-{user_id}", "error": True}

#             raw = collect_metrics(page)
#             browser.close()

#             derived = compute_derived(raw)

#             # statuses for each metric (use thresholds if available)
#             statuses = {}
#             for mname, thresh in THRESHOLDS.items():
#                 statuses[mname] = metric_status(derived.get(mname), thresh)

#             row = {
#                 "user": f"User-{user_id}",
#                 # metrics (may be None)
#                 "loadTime": derived.get("loadTime"),
#                 "domContentLoaded": derived.get("domContentLoaded"),
#                 "firstPaint": derived.get("firstPaint"),
#                 "firstContentfulPaint": derived.get("firstContentfulPaint"),
#                 "ttfb": derived.get("ttfb"),
#                 "redirectTime": derived.get("redirectTime"),
#                 "dnsLookupTime": derived.get("dnsLookupTime"),
#                 "connectTime": derived.get("connectTime"),
#                 "resourceCount": derived.get("resourceCount"),
#                 "fp_fcp_diff": derived.get("fp_fcp_diff"),
#                 "load_dcl_diff": derived.get("load_dcl_diff"),
#                 "statuses": statuses,
#                 "error": False
#             }
#             return row
#     except Exception as e:
#         print(f"[simulate_user] Unexpected error for user {user_id}: {e}")
#         traceback.print_exc()
#         return {"user": f"User-{user_id}", "error": True}

# def run_parallel(users):
#     results = []
#     with ThreadPoolExecutor(max_workers=users) as ex:
#         futures = { ex.submit(simulate_user, i+1): i+1 for i in range(users) }
#         for fut in as_completed(futures):
#             results.append(fut.result())
#     # sort by user index for neatness
#     def keyfunc(r):
#         try:
#             return int(r.get("user","User-0").split("-")[1])
#         except:
#             return 0
#     results.sort(key=keyfunc)
#     return results

# def save_to_excel(results, output_file):
#     wb = Workbook()
#     ws = wb.active
#     ws.title = "Perf Metrics"

#     # header
#     headers = [
#         "User",
#         "LoadTime(ms)", "LoadTime_Status",
#         "DOMContentLoaded(ms)", "DCL_Status",
#         "FirstPaint(ms)", "FP_Status",
#         "FirstContentfulPaint(ms)", "FCP_Status",
#         "FP-FCP Diff(ms)", "FP-FCP_Status",
#         "Load-DCL Diff(ms)", "Load-DCL_Status",
#         "TTFB(ms)", "TTFB_Status",
#         "Redirect(ms)", "Redirect_Status",
#         "DNS(ms)", "DNS_Status",
#         "Connect(ms)", "Connect_Status",
#         "ResourceCount"
#     ]
#     ws.append(headers)
#     # header style bold
#     for c in ws[1]:
#         c.font = Font(bold=True)

#     for r in results:
#         if r.get("error"):
#             row = [r["user"]] + ["ERROR"] * (len(headers)-1)
#             ws.append(row)
#             # color error cells
#             for col in range(2, len(headers)+1):
#                 ws.cell(row=ws.max_row, column=col).fill = ERROR_FILL
#             continue

#         s = r["statuses"]
#         row_vals = [
#             r["user"],
#             r["loadTime"], s.get("loadTime", "N/A"),
#             r["domContentLoaded"], s.get("domContentLoaded", "N/A"),
#             r["firstPaint"], s.get("firstPaint", "N/A"),
#             r["firstContentfulPaint"], s.get("firstContentfulPaint", "N/A"),
#             r["fp_fcp_diff"], s.get("fp_fcp_diff", "N/A"),
#             r["load_dcl_diff"], s.get("load_dcl_diff", "N/A"),
#             r["ttfb"], s.get("ttfb", "N/A"),
#             r["redirectTime"], s.get("redirectTime", "N/A"),
#             r["dnsLookupTime"], s.get("dnsLookupTime", "N/A"),
#             r["connectTime"], s.get("connectTime", "N/A"),
#             r.get("resourceCount")
#         ]
#         ws.append(row_vals)

#         # color statuses
#         # mapping status column indices (1-based)
#         status_columns = {
#             "loadTime": 3,
#             "domContentLoaded": 5,
#             "firstPaint": 7,
#             "firstContentfulPaint": 9,
#             "fp_fcp_diff": 11,
#             "load_dcl_diff": 13,
#             "ttfb": 15,
#             "redirectTime": 17,
#             "dnsLookupTime": 19,
#             "connectTime": 21
#         }
#         for metric, col_idx in status_columns.items():
#             val = ws.cell(row=ws.max_row, column=col_idx).value
#             if val == "PASS":
#                 ws.cell(row=ws.max_row, column=col_idx).fill = PASS_FILL
#             elif val == "FAIL":
#                 ws.cell(row=ws.max_row, column=col_idx).fill = FAIL_FILL
#             elif val == "ERROR":
#                 ws.cell(row=ws.max_row, column=col_idx).fill = ERROR_FILL

#     # === Charts ===
#     # Chart 1: FP, FCP, DCL, LoadTime (columns 3..6? actual columns: LoadTime col2, DCL col4, FP col6, FCP col8)
#     chart1 = LineChart()
#     chart1.title = "FP / FCP / DCL / LoadTime per User"
#     chart1.y_axis.title = "ms"
#     chart1.x_axis.title = "User"

#     # data: include header row as titles_from_data will use them
#     # We want to include columns: FP (col6), FCP (col8), DCL (col4), LoadTime (col2)
#     # openpyxl requires consecutive columns or multiple add_data calls; easiest: add each series separately
#     nrows = ws.max_row

#     # categories (users)
#     cats = Reference(ws, min_col=1, min_row=2, max_row=nrows)

#     # LoadTime series
#     series_load = Reference(ws, min_col=2, min_row=1, max_row=nrows)   # includes header
#     chart1.add_data(series_load, titles_from_data=True)
#     # DCL series
#     series_dcl = Reference(ws, min_col=4, min_row=1, max_row=nrows)
#     chart1.add_data(series_dcl, titles_from_data=True)
#     # FP series
#     series_fp = Reference(ws, min_col=6, min_row=1, max_row=nrows)
#     chart1.add_data(series_fp, titles_from_data=True)
#     # FCP series
#     series_fcp = Reference(ws, min_col=8, min_row=1, max_row=nrows)
#     chart1.add_data(series_fcp, titles_from_data=True)

#     chart1.set_categories(cats)
#     ws.add_chart(chart1, "W2")

#     # Chart 2: Differences (FP-FCP col10, Load-DCL col12)
#     chart2 = LineChart()
#     chart2.title = "FP-FCP & Load-DCL Differences"
#     chart2.y_axis.title = "ms"
#     chart2.x_axis.title = "User"

#     series_fp_fcp = Reference(ws, min_col=10, min_row=1, max_row=nrows)
#     chart2.add_data(series_fp_fcp, titles_from_data=True)
#     series_load_dcl = Reference(ws, min_col=12, min_row=1, max_row=nrows)
#     chart2.add_data(series_load_dcl, titles_from_data=True)
#     chart2.set_categories(cats)
#     ws.add_chart(chart2, "W20")

#     # Save workbook
#     wb.save(output_file)
#     print(f"[save_to_excel] Saved: {output_file}")

# if __name__ == "__main__":
#     print(f"Starting {NUM_USERS} parallel users against: {URL_TO_TEST}")
#     results = run_parallel(NUM_USERS)
#     save_to_excel(results, OUTPUT_FILE)
#     print("Done.")

from playwright.sync_api import sync_playwright
from openpyxl import Workbook
from openpyxl.styles import PatternFill
import time

# -------------------------------
# Thresholds in milliseconds
# -------------------------------
thresholds = {
    "loadTime": 5000,
    "domContentLoaded": 2000,
    "firstPaint": 1500,
    "firstContentfulPaint": 2000
}

# -------------------------------
# Collect metrics function
# -------------------------------
def collect_metrics(page):
    return page.evaluate("""
        () => {
            const nav = performance.getEntriesByType('navigation')[0] || {};
            const timing = performance.timing || {};

            function getMetric(newVal, oldVal) {
                return (newVal && newVal > 0) 
                    ? newVal 
                    : (oldVal && oldVal > 0 ? oldVal : 0);
            }

            const loadTime = getMetric(
                nav.loadEventEnd - nav.startTime,
                timing.loadEventEnd - timing.navigationStart
            );

            const domContentLoaded = getMetric(
                nav.domContentLoadedEventEnd - nav.startTime,
                timing.domContentLoadedEventEnd - timing.navigationStart
            );

            const firstPaint = (() => {
                const paints = performance.getEntriesByType('paint');
                const fp = paints.find(e => e.name === 'first-paint');
                return fp ? fp.startTime : 0;
            })();

            const firstContentfulPaint = (() => {
                const paints = performance.getEntriesByType('paint');
                const fcp = paints.find(e => e.name === 'first-contentful-paint');
                return fcp ? fcp.startTime : 0;
            })();

            return {
                loadTime: Math.round(loadTime),
                domContentLoaded: Math.round(domContentLoaded),
                firstPaint: Math.round(firstPaint),
                firstContentfulPaint: Math.round(firstContentfulPaint)
            };
        }
    """)

# -------------------------------
# Pass/Fail Checker
# -------------------------------
def check_status(metric_name, value):
    if value == 0:
        return "NO DATA"
    return "PASS" if value <= thresholds[metric_name] else "FAIL"

# -------------------------------
# Color fill helper
# -------------------------------
def get_fill(status):
    if status == "PASS":
        return PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")  # Green
    elif status == "FAIL":
        return PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")  # Red
    else:  # NO DATA
        return PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")  # Gray

# -------------------------------
# Main Script
# -------------------------------
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    # You can replace this with 10 different URLs if you want
    url = "https://example.com"

    wb = Workbook()
    ws = wb.active
    ws.title = "Performance Results"

    # Excel header
    ws.append([
        "User",
        "LoadTime (ms)", "LoadTime Status",
        "DOM Content Loaded (ms)", "DCL Status",
        "First Paint (ms)", "FP Status",
        "First Contentful Paint (ms)", "FCP Status"
    ])

    for i in range(1, 11):  # 10 users
        page.goto(url + "?t=" + str(time.time()), wait_until="load")
        metrics = collect_metrics(page)

        row = [
            f"User-{i}",
            metrics["loadTime"], check_status("loadTime", metrics["loadTime"]),
            metrics["domContentLoaded"], check_status("domContentLoaded", metrics["domContentLoaded"]),
            metrics["firstPaint"], check_status("firstPaint", metrics["firstPaint"]),
            metrics["firstContentfulPaint"], check_status("firstContentfulPaint", metrics["firstContentfulPaint"])
        ]

        ws.append(row)

        # Apply colors to both metric value and status columns
        metric_status_pairs = [(2, 3, "loadTime"), (4, 5, "domContentLoaded"),
                               (6, 7, "firstPaint"), (8, 9, "firstContentfulPaint")]

        last_row = ws.max_row
        for metric_col, status_col, metric_name in metric_status_pairs:
            status_value = ws.cell(row=last_row, column=status_col).value
            fill_color = get_fill(status_value)
            # Apply color to metric value cell
            ws.cell(row=last_row, column=metric_col).fill = fill_color
            # Apply color to status cell
            ws.cell(row=last_row, column=status_col).fill = fill_color

    wb.save("performance_full_report_10_users.xlsx")
    browser.close()
