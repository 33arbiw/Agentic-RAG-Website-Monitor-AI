
from rag.recommendation import generate_recommendations

# Simulate multiple website problems
issues = [
    "Missing meta description",
    "Website has a security certificate problem",
    "Slow website performance"
]
recommendations = generate_recommendations(issues)

print("\n===== MULTIPLE ISSUE RECOMMENDATIONS =====")

for item in recommendations:

    print("\nDetected Issue:")
    print(item["issue"])

    print("\nRecommended Solution:")
    print(item["solution"])

    print("-" * 50)
