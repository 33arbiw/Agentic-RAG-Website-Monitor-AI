
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

KNOWLEDGE_FILE = (
    ROOT / "knowledge_base" / "website_issues.txt"
)


def clean_text(text):

    return set(
        re.findall(r"\b[a-z0-9]+\b", text.lower())
    )


from pathlib import Path
import re
import math
from collections import Counter

# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

KNOWLEDGE_FILE = (
    ROOT / "knowledge_base" / "website_issues.txt"
)

# --------------------------------------------------
# TEXT PROCESSING
# --------------------------------------------------

STOP_WORDS = {
    "the", "is", "a", "an", "of", "to", "and",
    "for", "in", "on", "has", "with", "this",
    "that", "it", "may", "be", "can", "not",
    "your", "website", "webpage", "page",
    "problem", "issue", "inside", "from",
    "does", "have", "doesnt", "their"
}


def tokenize(text):
    words = re.findall(r"\b[a-z0-9]+\b", text.lower())

    return [
        word for word in words
        if word not in STOP_WORDS
    ]


# --------------------------------------------------
# KNOWLEDGE BASE LOADING
# --------------------------------------------------

def load_knowledge_base():

    if not KNOWLEDGE_FILE.exists():
        print("Knowledge base file not found.")
        return []

    content = KNOWLEDGE_FILE.read_text(
        encoding="utf-8"
    )

    sections = re.split(
        r"(?=ISSUE\s*:)",
        content,
        flags=re.IGNORECASE
    )

    knowledge = []

    for section in sections:

        if not section.strip():
            continue

        issue_match = re.search(
            r"ISSUE\s*:\s*(.*?)(?=\n|$)",
            section,
            re.IGNORECASE
        )

        problem_match = re.search(
            r"PROBLEM\s*:\s*(.*?)(?=\n\s*SOLUTION\s*:)",
            section,
            re.IGNORECASE | re.DOTALL
        )

        solution_match = re.search(
            r"SOLUTION\s*:\s*(.*)",
            section,
            re.IGNORECASE | re.DOTALL
        )

        if not issue_match:
            continue

        issue = issue_match.group(1).strip()

        problem = (
            problem_match.group(1).strip()
            if problem_match else ""
        )

        solution = (
            solution_match.group(1).strip()
            if solution_match else ""
        )

        document_text = (
            issue + " " + problem + " " + solution
        )

        knowledge.append({
            "issue": issue,
            "problem": problem,
            "solution": solution,
            "text": document_text
        })

    return knowledge


# --------------------------------------------------
# TF-IDF CALCULATION
# --------------------------------------------------

def calculate_idf(documents):

    total_documents = len(documents)

    document_frequency = Counter()

    for document in documents:

        unique_words = set(tokenize(document))

        for word in unique_words:
            document_frequency[word] += 1

    idf = {}

    for word, frequency in document_frequency.items():

        idf[word] = (
            math.log(
                (total_documents + 1) /
                (frequency + 1)
            ) + 1
        )

    return idf


def create_vector(text, idf):

    words = tokenize(text)

    if not words:
        return {}

    counts = Counter(words)
    total_words = len(words)

    vector = {}

    for word, count in counts.items():

        if word in idf:

            term_frequency = count / total_words

            vector[word] = (
                term_frequency * idf[word]
            )

    return vector


# --------------------------------------------------
# COSINE SIMILARITY
# --------------------------------------------------

def cosine_similarity(vector_a, vector_b):

    if not vector_a or not vector_b:
        return 0.0

    common_words = (
        set(vector_a) & set(vector_b)
    )

    dot_product = sum(
        vector_a[word] * vector_b[word]
        for word in common_words
    )

    magnitude_a = math.sqrt(
        sum(value ** 2 for value in vector_a.values())
    )

    magnitude_b = math.sqrt(
        sum(value ** 2 for value in vector_b.values())
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (
        magnitude_a * magnitude_b
    )


# --------------------------------------------------
# RETRIEVE RELEVANT SOLUTIONS
# --------------------------------------------------

def retrieve_solution(
    query,
    top_k=3,
    threshold=0.08
):

    knowledge = load_knowledge_base()

    if not knowledge:
        return []

    if not query or not query.strip():
        return []

    documents = [
        item["text"]
        for item in knowledge
    ]

    idf = calculate_idf(documents)

    query_vector = create_vector(
        query,
        idf
    )

    if not query_vector:
        return []

    results = []

    for item in knowledge:

        document_vector = create_vector(
            item["text"],
            idf
        )

        score = cosine_similarity(
            query_vector,
            document_vector
        )

        if score >= threshold:

            results.append({
                "issue": item["issue"],
                "problem": item["problem"],
                "solution": item["solution"],
                "score": round(score, 4),
                "source": "knowledge_base/website_issues.txt"
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


# --------------------------------------------------
# STANDALONE TEST
# --------------------------------------------------

if __name__ == "__main__":

    question = input(
        "Enter a website problem: "
    )

    answers = retrieve_solution(question)

    print("\n===== RAG RETRIEVAL RESULTS =====")

    if answers:

        for index, answer in enumerate(
            answers, start=1
        ):

            print(f"\nMatch {index}")
            print("Issue:", answer["issue"])
            print("Problem:", answer["problem"])
            print("Solution:", answer["solution"])
            print("Relevance Score:", answer["score"])
            print("Source:", answer["source"])

    else:

        print("No relevant solution found.")


        for answer in answers:
            print("\n", answer)

else:
        print("No matching information found.")
