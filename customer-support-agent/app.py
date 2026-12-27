from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_FILE = BASE_DIR / "knowledge.txt"

FALLBACK = (
    "I don't have verified information about that in the store guide. "
    "A human support representative will need to help with this question."
)

HANDOFF_WORDS = (
    "my order", "where is my order", "track", "tracking", "payment",
    "paid", "refund", "complaint", "damaged", "broken", "cancel my",
    "change my address", "speak to a person", "human", "representative"
)


def load_knowledge():
    """Read the store's approved information from knowledge.txt."""
    if not KNOWLEDGE_FILE.exists():
        raise FileNotFoundError(
            f"Could not find {KNOWLEDGE_FILE.name}. "
            "Keep knowledge.txt in the same folder as app.py."
        )
    return KNOWLEDGE_FILE.read_text(encoding="utf-8")


def split_into_sections(text):
    """Split the knowledge file into named sections."""
    sections = {}
    current_title = "GENERAL"
    current_lines = []

    for line in text.splitlines():
        stripped = line.strip()
        if stripped and stripped.isupper() and len(stripped) < 50:
            if current_lines:
                sections[current_title] = "\n".join(current_lines).strip()
            current_title = stripped
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections[current_title] = "\n".join(current_lines).strip()

    return sections


def find_relevant_sections(question, sections):
    """Rank sections by simple word overlap; this is not an LLM."""
    words = set(re.findall(r"[a-z0-9]+", question.lower()))
    ignored = {
        "the", "and", "for", "you", "are", "what", "how", "can",
        "does", "this", "that", "with", "from", "have", "tell",
        "please", "price", "cost", "much", "about", "is", "a",
        "an", "i", "my", "your", "do", "it", "to", "of"
    }
    words -= ignored

    ranked = []
    for title, content in sections.items():
        searchable = (title + " " + content).lower()
        score = sum(1 for word in words if word in searchable)
        if score:
            ranked.append((score, title, content))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked


def answer_question(question, sections):
    """Respond from approved store information and avoid guessing."""
    normalized = question.lower().strip()

    if not normalized:
        return "Please type a question so I can help."

    if any(term in normalized for term in HANDOFF_WORDS):
        return (
            "This request needs access to a human support representative. "
            "I can't look up orders, payments, or refunds in this demo. "
            "Please contact the store's support team for secure assistance."
        )

    matches = find_relevant_sections(question, sections)
    if not matches:
        return FALLBACK

    best_score, best_title, best_content = matches[0]
    if best_score < 1:
        return FALLBACK

    # Return the relevant approved section, not invented details.
    return f"According to the NovaStore guide ({best_title}):\n{best_content}"


def main():
    knowledge = load_knowledge()
    sections = split_into_sections(knowledge)

    print("=" * 58)
    print("NOVASTORE | CUSTOMER SUPPORT AGENT")
    print("=" * 58)
    print("Knowledge loaded. Ask about products, delivery or returns.")
    print("Type 'exit' to close the agent.\n")

    while True:
        question = input("Customer: ").strip()

        if question.lower() in {"exit", "quit", "bye"}:
            print("\nAgent: Thank you for visiting NovaStore. Goodbye!")
            break

        response = answer_question(question, sections)
        print(f"\nAgent: {response}\n")


if __name__ == "__main__":
    main()
