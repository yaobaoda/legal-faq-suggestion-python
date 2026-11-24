import sys

from faq_suggester import SuggestRequest, suggest
from infrai_gateway import InfraiGateway


def main() -> None:
    question = " ".join(sys.argv[1:]) or "How do I follow up on a filing deadline?"
    result = suggest(SuggestRequest(question=question, matter_type="matter intake", deadline_days=3), InfraiGateway())
    if result is None:
        print("No closely related FAQ found.")
        return
    print(f"{result.question}\n{result.answer}\nscore={result.score:.2f}")


if __name__ == "__main__":
    main()
