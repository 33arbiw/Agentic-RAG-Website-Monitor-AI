
from rag.retriever import retrieve_solution


def generate_recommendations(issues):

    recommendations = []

    for issue in issues:

        results = retrieve_solution(
            str(issue),
            top_k=3
        )

        if results:

            best_match = results[0]

            recommendations.append({
                "issue": issue,
                "matched_issue": best_match["issue"],
                "problem": best_match["problem"],
                "solution": best_match["solution"],
                "score": best_match["score"],
                "source": best_match["source"]
            })

        else:

            recommendations.append({
                "issue": issue,
                "matched_issue": "No matching issue",
                "problem": "No relevant information found.",
                "solution": (
                    "No matching solution found "
                    "in the knowledge base."
                ),
                "score": 0.0,
                "source": "Not available"
            })

    return recommendations
