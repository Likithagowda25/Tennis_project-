from backend.structured.intent_router import (
    detect_intent
)

from backend.structured.query_builder import (
    build_query
)

from backend.structured.query_engine import (
    load_data,
    load_rankings_data,
    execute_query
)

from backend.structured.response_generator import (
    generate_response
)
from backend.structured.logger import log_chat

# ----------------------------
# LOAD DATA
# ----------------------------
matches_df = load_data()

rankings_df = load_rankings_data()


# ----------------------------
# MAIN
# ----------------------------
def main():

    print("\n🎾 Tennis Australia AI Chatbot")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("Ask: ").strip()

        if not question:
            continue

        if question.lower() == "exit":
            print("\nGoodbye.")
            break

        # ----------------------------
        # DETECT INTENT
        # ----------------------------
        intent = detect_intent(question)

        # ----------------------------
        # BUILD QUERY
        # ----------------------------
        query = build_query(
            intent,
            question,
            matches_df
        )
        # ----------------------------
        # HANDLE ERRORS
        # ----------------------------
        if "error" in query:

            if query["error"] == "multiple_opponents":

                print("\n⚠️ Multiple opponents found:")

                for m in query["matches"]:
                    print(f"- {m.title()}")

                print("\nPlease type a more specific name.")

            elif query["error"] == "no_opponent_found":

                print("\n❌ No opponent found.")
                print("Please check the name.")

            elif query["error"] == "comparison_requires_two":

                print("\n⚠️ Please compare at least two surfaces.")
                print("Example: compare hard vs clay")

            elif query["error"] == "tournament_not_found":

                print("\n❌ Tournament not found in dataset.")

            elif query["error"] == "unsupported_question":

                print(
                    "\n⚠️ I could not understand that question."
                )

                print(
                    "Please ask about rankings, surfaces, "
                    "opponents, tournaments, or match statistics."
                )

            print("\n-------------------------")

            continue

        # ----------------------------
        # SELECT DATASET
        # ----------------------------
        dataset = query.get(
            "dataset",
            "matches"
        )

        if dataset == "rankings":
            selected_df = rankings_df
        else:
            selected_df = matches_df

        # ----------------------------
        # EXECUTE QUERY
        # ----------------------------
        metrics, data = execute_query(
            selected_df,
            query
        )
        # ----------------------------
        # GENERATE RESPONSE
        # ----------------------------
        response = generate_response(
            question,
            metrics,
            data
        )
        # ----------------------------
        # SAVE LOG
        # ----------------------------
        log_chat(
            question,
            intent,
            query,
            response
        )
        
        print("\n=== ANSWER ===")
        print(response)

        print("\n-------------------------")


if __name__ == "__main__":
    main()