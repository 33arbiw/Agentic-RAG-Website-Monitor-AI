
from crawler.crawler import scan_website
from checks.seo_checker import check_html
from checks.broken_link_checker import check_broken_links
from checks.outdated_content_checker import check_outdated_content
from checks.performance_checker import check_performance
from checks.accessibility_checker import check_accessibility
from rag.recommendation import generate_recommendations



def main():

    print("=" * 40)
    print(" WEBSITE MONITOR AI")
    print("=" * 40)

    url = input("Enter website URL: ").strip()

    if not url:
        print("Please enter a website URL.")
        return

    print("\nScanning website...")

    data = scan_website(url)

    all_issues = []

    if data is None:
        print("Scan failed.")
        return

    print("\n===== WEBSITE SCAN REPORT =====")

    print("Website:", data["url"])
    print("HTTP Status:", data["status_code"])
    print("Page Title:", data["title"])
    print("Links Found:", data["links_count"])
    print("Images Found:", data["images_count"])
    print("Headings Found:", data["headings_count"])

    print("\n===== SEO CHECK RESULTS =====")

    issues = check_html(data["soup"])

    all_issues.extend(issues)

    if issues:
        for issue in issues:
            print("-", issue)
    else:
        print("No SEO issues found.")

    # ADD BROKEN LINK CODE HERE

    print("\n===== BROKEN LINK CHECK RESULTS =====")

    broken_links = check_broken_links(
        data["soup"],
        data["url"]
    )

    for item in broken_links:
        all_issues.append("Broken link detected: " + item["url"])

    if broken_links:
        for item in broken_links:
            print("URL:", item["url"])
            print("Status:", item["status"])
            print("--------------------------")
    else:
        print("No broken links detected.")

        
    print("\n===== RAG-BASED RECOMMENDATIONS =====")

    recommendations = generate_recommendations(all_issues)

    if recommendations:

        for item in recommendations:

            print("\nDetected Issue:")
            print(item["issue"])

            print("\nRecommended Solution:")
            print(item["solution"])

            print("-" * 40)

    else:
        print("No website issues detected.")


    print("\nScan completed successfully!")

    print("\n===== ACCESSIBILITY CHECK RESULTS =====")

    accessibility_issues = check_accessibility(data["soup"])

    all_issues.extend(accessibility_issues)

    if accessibility_issues:

        for issue in accessibility_issues:
            print("-", issue)

    else:
        print("No accessibility issues found.")

    print("\n===== OUTDATED CONTENT RESULTS =====")

    outdated_issues = check_outdated_content(
        data["soup"]
    )

    all_issues.extend(outdated_issues)

    if outdated_issues:

        for issue in outdated_issues:
            print("-", issue)

    else:

        print("No outdated content indicators detected.")

        print("\n===== WEBSITE PERFORMANCE RESULTS =====")

    performance = check_performance(data["url"])

    if performance and performance["performance"] == "Slow":
        all_issues.append("Slow website performance")

    if performance:

        print("HTTP Status:", performance["status_code"])

        print(
            "Response Time:",
            performance["response_time_ms"],
            "ms"
        )

        print(
            "Page Size:",
            performance["page_size_kb"],
            "KB"
        )

        print(
            "Performance:",
            performance["performance"]
        )

    else:

        print("Performance check failed.")


if __name__ == "__main__":
    main()
