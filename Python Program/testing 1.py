from playwright.sync_api import sync_playwright
import json

# Set performance thresholds in ms
thresholds1 = {
    "domContentLoaded": 3000,
    "loadTime": 5150,
    "responseTime": 1500,
    "firstPaint": 2500,
    "firstContentfulPaint": 5000
}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto("https://www.tommyjohn.com/collections/new-arrivals")
    page.wait_for_load_state("load")

    # Get performance metrics from browser
    metrics = page.evaluate("""() => {
        const timing = performance.timing;
        const paints = performance.getEntriesByType('paint');
        const firstPaint = paints.find(e => e.name === 'first-paint')?.startTime || 0;
        const fcp = paints.find(e => e.name === 'first-contentful-paint')?.startTime || 0;

        return {
            domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
            loadTime: timing.loadEventEnd - timing.navigationStart,
            responseTime: timing.responseEnd - timing.requestStart,
            firstPaint: firstPaint,
            firstContentfulPaint: fcp
        };
    }""")

    print("Performance Metrics:")
    for metric, value in metrics.items():
        status = "✅ PASS" if value <= thresholds1.get(metric, float('inf')) else "❌ FAIL"
        print(f"{metric}: {value:.2f} ms (Threshold: {thresholds1.get(metric)} ms) => {status}")


    browser.close()
