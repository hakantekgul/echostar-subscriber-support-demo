"""EchoStar subscriber support entry point."""

from agents.coordinator import route_request
from agents.specialist import run_specialist


def handle_subscriber_request(question: str) -> str:
    decision = route_request(question)
    specialist = decision["target_specialist"]
    brand = decision.get("brand", "unknown")
    result = run_specialist(specialist, question, brand)
    return result.get("answer", "")


if __name__ == "__main__":
    import sys
    question = " ".join(sys.argv[1:]) or "My Sling TV keeps buffering."
    print(handle_subscriber_request(question))
