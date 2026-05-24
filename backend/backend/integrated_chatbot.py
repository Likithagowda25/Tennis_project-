from pathlib import Path
import sys


BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = BASE_DIR / "backend"
DOCUMENTS_DIR = BACKEND_DIR / "documents"

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def answer_from_structured(question: str):
    try:
        from backend.structured.intent_router import detect_intent
        from backend.structured.query_builder import build_query
        from backend.structured.query_engine import (
            load_data,
            load_rankings_data,
            execute_query,
        )
        from backend.structured.response_generator import generate_response

        matches_df = load_data()
        rankings_df = load_rankings_data()

        intent = detect_intent(question)

        query = build_query(
            intent,
            question,
            matches_df,
        )

        if isinstance(query, dict) and "error" in query:
            return None, query["error"]

        dataset = query.get("dataset", "matches")

        selected_df = rankings_df if dataset == "rankings" else matches_df

        metrics, data = execute_query(
            selected_df,
            query,
        )

        answer = generate_response(
            question,
            metrics,
            data,
        )

        return answer, None

    except Exception as error:
        return None, str(error)


def answer_from_unstructured(question: str):
    try:
        # This keeps your original unstructured local imports working:
        # from hybrid_retrieve import ...
        # from reranker import ...
        if str(DOCUMENTS_DIR) not in sys.path:
            sys.path.append(str(DOCUMENTS_DIR))

        from backend.documents.generate_answer import generate_answer

        answer = generate_answer(question)

        return answer, None

    except Exception as error:
        return None, str(error)


def score_answer(answer):
    if not answer:
        return 0

    text = answer.lower().strip()

    weak_phrases = [
        "not enough information",
        "no relevant information",
        "could not answer",
        "not available",
        "relevant opponents found",
        "both pipelines could not",
        "this response focuses",
        "does not delve",
        "several factors",
        "may contribute",
    ]

    if any(phrase in text for phrase in weak_phrases):
        return 1

    strong_structured_phrases = [
        "current atp ranking",
        "best ranking achieved",
        "win rate",
        "wins",
        "losses",
        "ranking trend",
        "tournament performance",
        "current atp rank",
        "best recorded ranking",
        "lowest ranking",
        "rank of your player",
    ]

    if any(phrase in text for phrase in strong_structured_phrases):
        return 6

    if len(text) < 40:
        return 2

    return 4


def answer_question(question: str):
    question = question.strip()

    if not question:
        return {
            "success": False,
            "question": question,
            "route": "invalid",
            "answer": "Please enter a valid question.",
            "structured_answer": None,
            "unstructured_answer": None,
            "errors": ["Empty question"],
        }
    
    question_lower = question.lower()

    structured_keywords = [
        "ranking",
        "rank",
        "win rate",
        "wins",
        "losses",
        "matches",
        "match statistics",
        "statistics",
        "surface",
        "clay",
        "grass",
        "hard",
        "tournament",
        "opponent",
        "relevant opponents",
        "opponents found",
    ]

    unstructured_keywords = [
        "research",
        "study",
        "monitoring",
        "wearable",
        "technology",
        "gps",
        "injury",
        "injuries",
        "loading",
        "training",
        "biomechanics",
        "fatigue",
        "recovery",
        "serve volume",
        "serve",
        "volume",
    ]

    structured_match = any(word in question_lower for word in structured_keywords)
    unstructured_match = any(word in question_lower for word in unstructured_keywords)

    structured_answer = None
    structured_error = None

    unstructured_answer = None
    unstructured_error = None

    if structured_match:
        print("CALLING STRUCTURED MATCH LOOP..!")
        structured_answer, structured_error = answer_from_structured(question)

    if unstructured_match:
        print("CALLING UN-STRUCTURED MATCH LOOP..!")
        unstructured_answer, unstructured_error = answer_from_unstructured(question)

    # fallback
    if not structured_match and not unstructured_match:
        print("CALLING BOTH STRUCTURED and UN-STRUCTURED MATCH LOOP(FALLBACK)...!")
        structured_answer, structured_error = answer_from_structured(question)
        unstructured_answer, unstructured_error = answer_from_unstructured(question)

    structured_score = score_answer(structured_answer)
    unstructured_score = score_answer(unstructured_answer)

    if structured_score >= 5 and structured_score > unstructured_score:
        route = "structured"
        answer = structured_answer

    elif unstructured_score >= 5 and unstructured_score > structured_score:
        route = "unstructured"
        answer = unstructured_answer

    elif structured_score >= 4 and unstructured_score >= 4:
        route = "hybrid"
        answer = (
            "Structured data insight:\n"
            + structured_answer
            + "\n\nDocument-based insight:\n"
            + unstructured_answer
        )

    elif structured_score > unstructured_score:
        route = "structured"
        answer = structured_answer

    elif unstructured_score > structured_score:
        route = "unstructured"
        answer = unstructured_answer

    else:
        route = "none"
        answer = "Both pipelines could not answer this question."

    # selected_errors = []

    selected_errors = []

    if structured_error:
        selected_errors.append("Structured pipeline: " + structured_error)

    if unstructured_error:
        selected_errors.append("Unstructured pipeline: " + unstructured_error)

    if route == "structured":
        if structured_error:
            selected_errors.append("Structured pipeline: " + structured_error)

    elif route == "unstructured":
        if unstructured_error:
            selected_errors.append("Unstructured pipeline: " + unstructured_error)

    elif route == "hybrid":
        if structured_error:
            selected_errors.append("Structured pipeline: " + structured_error)
        if unstructured_error:
            selected_errors.append("Unstructured pipeline: " + unstructured_error)

    return {
        "success": route != "none",
        "question": question,
        "route": route,
        "answer": answer,
        "structured_answer": structured_answer,
        "unstructured_answer": unstructured_answer,
        "structured_score": structured_score,
        "unstructured_score": unstructured_score,
        "errors": selected_errors,
    }


def main():
    print("\nTennis Chatbot")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Ask: ").strip()

        if question.lower() in ["exit", "quit"]:
            break

        response = answer_question(question)

        print("\nRoute:", response["route"])
        
        print("\nAnswer:")
        print(response["answer"])

        if response["errors"]:
            print("\nErrors:")
            for error in response["errors"]:
                print("-", error)

        print("-" * 50)


if __name__ == "__main__":
    main()