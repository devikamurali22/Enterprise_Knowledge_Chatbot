from src.answer_engine import generate_answer

if __name__ == "__main__":
    print("Type 'exit' to quit.")
    while True:
        q = input("Question: ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        result = generate_answer(q)
        print("\nAnswer:\n" + result["answer"])
        if result["citations"]:
            print("\nCitations: " + ", ".join(result["citations"]))
        print()
