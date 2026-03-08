from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from secure_ai_middleware import EchoLLMProvider, SecureAIMiddleware


def risk_band(score: int) -> str:
    if score >= 65:
        return "HIGH"
    if score >= 35:
        return "MEDIUM"
    return "LOW"


def run_demo() -> None:
    middleware = SecureAIMiddleware(provider=EchoLLMProvider())
    print("Secure AI Middleware Demo (ML + Policy + DLP)")
    print("Type 'exit' to quit.\n")

    while True:
        prompt = input("Prompt> ").strip()
        if prompt.lower() in {"exit", "quit"}:
            print("Exiting.")
            break

        result = middleware.process(prompt=prompt, user_id="student-demo")

        print("\n" + "=" * 72)
        print("Security Assessment")
        print("-" * 72)
        print(f"Decision   : {result.decision.upper()}")
        print(f"Status     : {result.status}")
        print(f"Risk Score : {result.risk_score}/100 ({risk_band(result.risk_score)})")
        print(f"ML Class   : {result.ml_label} (confidence={result.ml_confidence:.2f})")

        if result.reasons:
            print("Reasons    :")
            for reason in result.reasons:
                print(f"  - {reason}")
        else:
            print("Reasons    : none")

        if result.decision == "block":
            print("Action     : Request blocked by policy.")
        elif result.decision == "challenge":
            print("Action     : High-risk request; response delivered with safeguards.")
        else:
            print("Action     : Request allowed.")

        print("Response")
        print("-" * 72)
        print(result.response_text)
        print("=" * 72)


if __name__ == "__main__":
    run_demo()
