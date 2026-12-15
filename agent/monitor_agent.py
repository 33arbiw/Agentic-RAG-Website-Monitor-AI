
from crawler.crawler import scan_website

from checks.seo_checker import check_html
from checks.broken_link_checker import check_broken_links
from checks.outdated_content_checker import check_outdated_content
from checks.performance_checker import check_performance
from checks.accessibility_checker import check_accessibility

from rag.recommendation import generate_recommendations
from checks.html_change_checker import check_html_change


# ==================================================
# STEP 1: ISSUE PRIORITY CLASSIFICATION
# ==================================================

def classify_priority(issue):

    issue = str(issue).lower().strip()

    high_priority_keywords = [
        "broken link",
        "server error",
        "slow website performance",
        "slow performance",
        "missing form labels",
        "form field is missing",
        "missing accessible label",
        "form label"
    ]

    for keyword in high_priority_keywords:
        if keyword in issue:
            return "High"

    medium_priority_keywords = [
        "missing h1",
        "missing meta description",
        "missing image alt text",
        "image missing alt",
        "missing alt attribute",
        "image is missing alt",
        "missing page title",
        "missing html language",
        "missing html lang",
        "accessibility"
    ]

    for keyword in medium_priority_keywords:
        if keyword in issue:
            return "Medium"

    low_priority_keywords = [
        "outdated",
        "old content",
        "expired content",
        "copyright year",
        "copyright"
    ]

    for keyword in low_priority_keywords:
        if keyword in issue:
            return "Low"

    return "Unclassified"


# ==================================================
# STEP 2: CHECKER SELECTION
# ==================================================

def select_checkers(scan_mode):

    checker_options = {

        "full": [
            "seo",
            "broken_links",
            "outdated",
            "performance",
            "accessibility"
        ],

        "seo": ["seo"],

        "broken_links": ["broken_links"],

        "outdated": ["outdated"],

        "performance": ["performance"],

        "accessibility": ["accessibility"]
    }

    mode = str(scan_mode).lower().strip()

    selected = checker_options.get(
        mode,
        checker_options["full"]
    )

    print("\n===== AGENT CHECKER SELECTION =====")

    print("Monitoring Mode:", mode)
    print("Selected Checkers:", selected)

    return selected


# ==================================================
# STEP 3: EXPLAIN CHECKER DECISIONS
# ==================================================

def explain_checker_selection(scan_mode, selected_checkers):

    reasons = {

        "seo": (
            "Selected to examine page titles, headings "
            "and search engine optimization."
        ),

        "broken_links": (
            "Selected to identify links that cannot "
            "reach their intended destinations."
        ),

        "outdated": (
            "Selected to examine potentially outdated "
            "website content."
        ),

        "performance": (
            "Selected to evaluate website response "
            "and loading performance."
        ),

        "accessibility": (
            "Selected to identify accessibility "
            "problems affecting website users."
        )
    }

    decisions = []

    for checker in selected_checkers:

        decisions.append({
            "checker": checker,
            "reason": reasons.get(
                checker,
                "Selected for website monitoring."
            )
        })

    print("\n===== AGENT DECISION LOG =====")

    print("Requested Scan Mode:", scan_mode)

    for decision in decisions:

        print(
            decision["checker"],
            "->",
            decision["reason"]
        )

    return decisions


# ==================================================
# STEP 4: REMOVE DUPLICATE ISSUES
# ==================================================

def remove_duplicate_issues(issues):

    print("\n===== DUPLICATE ISSUE REMOVAL =====")

    unique_issues = []
    seen_issues = set()

    for issue in issues:

        issue_lower = str(issue).lower().strip()

        if (
            "alt" in issue_lower
            and "image" in issue_lower
        ):

            issue_key = "missing image alt text"

        elif (
            "form" in issue_lower
            and (
                "label" in issue_lower
                or "accessible" in issue_lower
            )
        ):

            issue_key = "missing form labels"

        else:

            # Keep different broken-link URLs separate.
            issue_key = issue_lower

        if issue_key not in seen_issues:

            seen_issues.add(issue_key)
            unique_issues.append(issue)

        else:

            print("Duplicate removed:", issue)

    print("Original Issues:", len(issues))
    print("Unique Issues:", len(unique_issues))

    return unique_issues


# ==================================================
# STEP 5: ANALYZE DETECTED ISSUES
# ==================================================

def analyze_issues(issues):

    analysis = {
        "total_issues": len(issues),
        "high": 0,
        "medium": 0,
        "low": 0,
        "unclassified": 0,
        "categories": {
            "seo": 0,
            "broken_links": 0,
            "performance": 0,
            "accessibility": 0,
            "outdated_content": 0,
            "other": 0
        }
    }

    for issue in issues:

        issue_text = str(issue).lower()

        priority = classify_priority(issue)

        if priority == "High":
            analysis["high"] += 1

        elif priority == "Medium":
            analysis["medium"] += 1

        elif priority == "Low":
            analysis["low"] += 1

        else:
            analysis["unclassified"] += 1

        # Categorize each detected issue.

        if "broken link" in issue_text or "server error" in issue_text:

            analysis["categories"]["broken_links"] += 1

        elif "performance" in issue_text:

            analysis["categories"]["performance"] += 1

        elif (
            "form" in issue_text
            or "accessib" in issue_text
            or "image alt" in issue_text
            or "missing alt" in issue_text
        ):

            analysis["categories"]["accessibility"] += 1

        elif (
            "copyright" in issue_text
            or "outdated" in issue_text
            or "expired" in issue_text
        ):

            analysis["categories"]["outdated_content"] += 1

        elif any(
            keyword in issue_text
            for keyword in [
                "meta description",
                "h1",
                "page title",
                "html language",
                "html lang"
            ]
        ):

            analysis["categories"]["seo"] += 1

        else:

            analysis["categories"]["other"] += 1

    print("\n===== AGENT ISSUE ANALYSIS =====")

    print("Total Issues:", analysis["total_issues"])
    print("High Priority:", analysis["high"])
    print("Medium Priority:", analysis["medium"])
    print("Low Priority:", analysis["low"])
    print("Unclassified:", analysis["unclassified"])

    print("\nIssue Categories:")

    for category, count in analysis["categories"].items():

        print(category, ":", count)

    return analysis


# ==================================================
# STEP 6: GENERATE PRIORITIZED ACTION PLAN
# ==================================================

def generate_action_plan(priorities, recommendations):

    print("\n===== GENERATING ACTION PLAN =====")

    recommendation_lookup = {}

    for recommendation in recommendations:

        issue = recommendation.get("issue", "")

        recommendation_lookup[issue] = recommendation

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3,
        "Unclassified": 4
    }

    sorted_priorities = sorted(
        priorities,
        key=lambda item: priority_order.get(
            item["priority"],
            4
        )
    )

    action_plan = []

    for index, item in enumerate(
        sorted_priorities,
        start=1
    ):

        issue = item["issue"]

        recommendation = recommendation_lookup.get(
            issue,
            {}
        )

        action = {
            "step": index,
            "issue": issue,
            "priority": item["priority"],
            "matched_issue": recommendation.get(
                "matched_issue",
                "No matching issue"
            ),
            "solution": recommendation.get(
                "solution",
                "Review this issue manually."
            ),
            "score": recommendation.get(
                "score",
                0.0
            ),
            "source": recommendation.get(
                "source",
                "Not available"
            )
        }

        action_plan.append(action)

        print(
            f"Step {index}: "
            f"[{item['priority']}] {issue}"
        )

    return action_plan


# ==================================================
# STEP 7: GENERATE AGENT SUMMARY
# ==================================================

def generate_agent_summary(analysis, html_change):

    total = analysis["total_issues"]

    if total == 0:

        summary = (
            "The monitoring agent did not detect "
            "any issues in the selected checks."
        )

    else:

        summary = (
            f"The monitoring agent detected {total} "
            f"unique issue(s). "
            f"{analysis['high']} High, "
            f"{analysis['medium']} Medium, "
            f"{analysis['low']} Low priority."
        )

    summary += (
        " HTML change status: "
        + str(html_change.get("message", "Not available"))
    )

    print("\n===== AGENT SUMMARY =====")
    print(summary)

    return summary


# ==================================================
# STEP 8: MAIN WEBSITE MONITORING AGENT
# ==================================================

def run_monitoring_agent(url, scan_mode="full"):

    print("\n===== WEBSITE MONITORING AGENT STARTED =====")

    # --------------------------------------------------
    # A. SCAN WEBSITE
    # --------------------------------------------------

    print("\n===== WEBSITE SCANNING =====")

    data = scan_website(url)

    if data is None:

        print("Website scanning failed.")

        return None

    # --------------------------------------------------
    # B. HTML CHANGE DETECTION
    # --------------------------------------------------

    print("\n===== HTML CHANGE DETECTION =====")

    html_change = check_html_change(
        data["url"],
        data["html_hash"]
    )

    print("HTML Change:", html_change["message"])

    # --------------------------------------------------
    # C. SELECT CHECKERS
    # --------------------------------------------------

    selected_checkers = select_checkers(scan_mode)

    decision_log = explain_checker_selection(
        scan_mode,
        selected_checkers
    )

    all_issues = []

    # Initialize checker results.

    seo_issues = []
    broken_links = []
    outdated_issues = []
    performance = None
    accessibility_issues = []

    # --------------------------------------------------
    # D. SEO CHECKER
    # --------------------------------------------------

    if "seo" in selected_checkers:

        print("\nRunning SEO Checker...")

        seo_issues = check_html(data["soup"])

        all_issues.extend(seo_issues)

    # --------------------------------------------------
    # E. BROKEN LINK CHECKER
    # --------------------------------------------------

    if "broken_links" in selected_checkers:

        print("\nRunning Broken Link Checker...")

        broken_links = check_broken_links(
            data["soup"],
            data["url"]
        )

        for item in broken_links:

            item_type = item.get("type", "")
            item_url = item.get("url", "")

            if item_type == "Broken Link":

                all_issues.append(
                    "Broken link detected: " + item_url
                )

            elif item_type == "Server Error":

                all_issues.append(
                    "Server error: " + item_url
                )

            elif item_type == "Access Restricted":

                print("Access restricted:", item_url)

            elif item_type in [
                "Connection Timeout",
                "Connection Error",
                "Request Error"
            ]:

                print(
                    "Link could not be verified:",
                    item_url
                )

            else:

                print(
                    "Temporary HTTP issue:",
                    item_url
                )

    # --------------------------------------------------
    # F. OUTDATED CONTENT CHECKER
    # --------------------------------------------------

    if "outdated" in selected_checkers:

        print("\nRunning Outdated Content Checker...")

        outdated_issues = check_outdated_content(
            data["soup"]
        )

        all_issues.extend(outdated_issues)

    # --------------------------------------------------
    # G. PERFORMANCE CHECKER
    # --------------------------------------------------

    if "performance" in selected_checkers:

        print("\nRunning Performance Checker...")

        performance = check_performance(data["url"])

        if performance:

            if performance.get("performance") == "Slow":

                all_issues.append(
                    "Slow website performance"
                )

    # --------------------------------------------------
    # H. ACCESSIBILITY CHECKER
    # --------------------------------------------------

    if "accessibility" in selected_checkers:

        print("\nRunning Accessibility Checker...")

        accessibility_issues = check_accessibility(
            data["soup"]
        )

        all_issues.extend(accessibility_issues)

    # --------------------------------------------------
    # I. CAPTURE ORIGINAL ISSUES
    # --------------------------------------------------

    # Preserve the checker results before duplicate removal.

    original_issues = list(all_issues)

    original_issue_count = len(original_issues)

    print("\n===== ORIGINAL ISSUE SUMMARY =====")

    print("Original Issues:", original_issue_count)

    # --------------------------------------------------
    # J. REMOVE DUPLICATES
    # --------------------------------------------------

    all_issues = remove_duplicate_issues(
        original_issues
    )

    unique_issue_count = len(all_issues)

    print("\n===== ISSUE COUNT SUMMARY =====")

    print("Original Issues:", original_issue_count)
    print("Unique Issues:", unique_issue_count)
    print(
        "Duplicate Issues Removed:",
        original_issue_count - unique_issue_count
    )

    # --------------------------------------------------
    # K. PRIORITY CLASSIFICATION
    # --------------------------------------------------

    print("\n===== ISSUE PRIORITY CLASSIFICATION =====")

    priorities = []

    for issue in all_issues:

        priority = classify_priority(issue)

        priorities.append({
            "issue": issue,
            "priority": priority
        })

        print("Issue:", issue)
        print("Priority:", priority)
        print("-" * 40)

    # --------------------------------------------------
    # L. ISSUE ANALYSIS
    # --------------------------------------------------

    analysis = analyze_issues(all_issues)

    # --------------------------------------------------
    # M. AGENT DECISION-MAKING
    # --------------------------------------------------

    print("\n===== AGENT DECISION-MAKING =====")

    if all_issues:

        print("Decision: Website issues detected.")

        print(
            "Action: Retrieving relevant solutions "
            "from the RAG knowledge base."
        )

        recommendations = generate_recommendations(
            all_issues
        )

    else:

        print("Decision: No website issues detected.")

        print("Action: No recommendations required.")

        recommendations = []

    # --------------------------------------------------
    # N. PRIORITIZE RECOMMENDATIONS
    # --------------------------------------------------

    print("\n===== PRIORITISING RECOMMENDATIONS =====")

    priority_lookup = {
        item["issue"]: item["priority"]
        for item in priorities
    }

    recommendations.sort(
        key=lambda item: (
            {
                "High": 1,
                "Medium": 2,
                "Low": 3,
                "Unclassified": 4
            }.get(
                priority_lookup.get(
                    item.get("issue", ""),
                    "Unclassified"
                ),
                4
            ),
            -item.get("score", 0.0)
        )
    )

    print("Recommendations sorted by priority and relevance.")

    # --------------------------------------------------
    # O. GENERATE ACTION PLAN
    # --------------------------------------------------

    action_plan = generate_action_plan(
        priorities,
        recommendations
    )

    # --------------------------------------------------
    # P. GENERATE AGENT SUMMARY
    # --------------------------------------------------

    agent_summary = generate_agent_summary(
        analysis,
        html_change
    )

    print("\n===== AGENT MONITORING COMPLETED =====")

    # --------------------------------------------------
    # Q. RETURN FINAL RESULTS
    # --------------------------------------------------

    return {

        # Existing fields - preserved

        "website": data,

        "html_change": html_change,

        "seo_issues": seo_issues,

        "broken_links": broken_links,

        "outdated_issues": outdated_issues,

        "performance": performance,

        "accessibility_issues": accessibility_issues,

        "all_issues": all_issues,

        "priorities": priorities,

        "recommendations": recommendations,

        # Original and unique issue information

        "original_issues": original_issues,

        "original_issue_count": original_issue_count,

        "unique_issue_count": unique_issue_count,

        "duplicate_issues_removed": (
            original_issue_count - unique_issue_count
        ),

        # New Agentic AI fields

        "selected_checkers": selected_checkers,

        "decision_log": decision_log,

        "analysis": analysis,

        "action_plan": action_plan,

        "agent_summary": agent_summary
    }
