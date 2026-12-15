
import requests
import time


def check_performance(url):

    results = {}

    try:

        start_time = time.perf_counter()

        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": "WebsiteMonitorAI/1.0"
            }
        )

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000,
            2
        )

        page_size = len(response.content) / 1024

        results["response_time_ms"] = response_time
        results["page_size_kb"] = round(page_size, 2)
        results["status_code"] = response.status_code

        if response_time < 1000:
            results["performance"] = "Good"

        elif response_time < 3000:
            results["performance"] = "Average"

        else:
            results["performance"] = "Slow"

        return results

    except requests.RequestException as error:

        print("Performance check failed:", error)

        return None
