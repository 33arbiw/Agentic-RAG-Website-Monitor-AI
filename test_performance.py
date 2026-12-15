
from checks.performance_checker import check_performance

url = "https://www.python.org/"

results = check_performance(url)

print("\n===== WEBSITE PERFORMANCE RESULTS =====")

if results:

    print("HTTP Status:", results["status_code"])

    print(
        "Response Time:",
        results["response_time_ms"],
        "ms"
    )

    print(
        "Page Size:",
        results["page_size_kb"],
        "KB"
    )

    print(
        "Performance:",
        results["performance"]
    )

else:

    print("Performance test failed.")
