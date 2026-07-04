from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

policy_file = BASE_DIR / "data" / "company_policy.txt"

with open(policy_file, "r", encoding="utf-8") as f:
    DOCUMENT = f.read()


def retrieve_context(question: str):
    """
    Very simple retrieval:
    Returns paragraphs that contain words from the question.
    """

    paragraphs = DOCUMENT.split("\n\n")

    keywords = question.lower().split()

    matches = []

    for para in paragraphs:
        if any(word in para.lower() for word in keywords):
            matches.append(para)

    return "\n\n".join(matches[:3])