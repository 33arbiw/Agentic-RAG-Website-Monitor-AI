from agent.monitor_agent import run_monitoring_agent

url = "https://example.com"
results = run_monitoring_agent(url, scan_mode="accessibility")

if results:

    print("\n===== AGENT FINAL REPORT =====")

    print("Website:", results["website"]["url"])

    print("\nTotal Issues Detected:")
    print(len(results["all_issues"]))

    # Issue Priority Report
    print("\n===== ISSUE PRIORITY REPORT =====")

    for item in results["priorities"]:

        print("Issue:", item["issue"])

        print("Priority:", item["priority"])

        print("-" * 40)

    # AI Recommendations
    print("\n===== AI RECOMMENDATIONS =====")

    for item in results["recommendations"]:

        print("\nDetected Issue:")
        print(item["issue"])

        print("\nRecommended Solution:")
        print(item["solution"])

        print("-" * 50)

else:

    print("Agent could not scan the website.")