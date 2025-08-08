from playwright.sync_api import sync_playwright
import json

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # Set to True for headless mode
    context = browser.new_context()
    page = context.new_page()

    # Visit first page
    page.goto("https://www.tommyjohn.com/collections/new-arrivals")
    page.wait_for_load_state("load")
    page.screenshot(path="example.png")

    # Extract performance metrics from the browser
    metrics = page.evaluate("""
        () => {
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
        }
    """)

    # Visit second page
    page.goto("https://www.tommyjohn.com/collections/sale-mens-womens")
    page.wait_for_load_state("load")

    # Get navigation performance entries
    entries = page.evaluate("""
        () => {
            return performance.getEntriesByType('navigation');
        }
    """)

    # Pretty print the result
    print("Navigation Performance Entries:")
    print(json.dumps(entries, indent=2))

    print("Performance Metrics:")
    print(json.dumps(metrics, indent=2))

    # Save to JSON files
    with open("metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    with open("metrics1.json", "w") as f:
        json.dump(entries, f, indent=2)

    browser.close()