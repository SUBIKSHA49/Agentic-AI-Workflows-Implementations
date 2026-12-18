
import ollama
import json

MODEL = "qwen2.5:3b"  # Change this to your installed Qwen model


# External tool
def calculator(attended, total):
    return (attended / total) * 100


def augmented_llm(question):

    # Step 1: Ask Qwen to understand the question
    response = ollama.chat(
        model=MODEL,
        format="json",
        messages=[
            {
                "role": "system",
                "content": """
                You are an intelligent assistant.

                You can answer normal questions directly.
                If the user asks an attendance percentage question,
                use the calculator tool.

                Return JSON in this format:

                For calculator:
                {
                    "action": "calculate",
                    "attended": 45,
                    "total": 50
                }

                For normal questions:
                {
                    "action": "answer",
                    "answer": "Your answer here"
                }

                Extract the actual numbers from the user's question.
                Do not invent missing numbers.
                """
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    # Step 2: Read Qwen's decision
    decision = json.loads(response["message"]["content"])

    # Step 3: Check whether an external tool is required
    if decision["action"] == "calculate":

        attended = decision["attended"]
        total = decision["total"]

        # Execute the Python calculator
        result = calculator(attended, total)

        # Step 4: Send the tool result back to Qwen
        final_response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": f"""
                    The user asked: {question}

                    The calculator returned:
                    Attendance percentage = {result:.2f}%

                    Explain this result clearly to the user.
                    """
                }
            ]
        )

        return final_response["message"]["content"]

    # Normal question: Qwen answers directly
    else:
        return decision["answer"]


# Main program
while True:

    question = input("\nYou: ")

    if question.lower() == "exit":
        break

    answer = augmented_llm(question)

    print("\nQwen:", answer)
