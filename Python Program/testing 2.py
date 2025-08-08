from playwright.sync_api import sync_playwright
import json

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    page.goto("https://www.tommyjohn.com/collections/sale-mens-womens")

    page.wait_for_load_state("load")

    # Get navigation performance entries
    entries = page.evaluate("""() => {
        return performance.getEntriesByType('navigation');
    }""")

    # Pretty print the result
    print("Navigation Performance Entries:")
    print(json.dumps(entries, indent=2))

    with open("metrics1.json", "w") as f:
        json.dump(entries, f, indent=2)

    browser.close()
