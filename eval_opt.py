import requests

# LLM CONNECTION
def llm(prompt):

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False
        }
    )

    response.raise_for_status()
    return response.json()["response"]


# GENERATOR AGENT
def generator(question, feedback=""):

    prompt = f"""
    You are a Python coding expert.

    Solve the following coding problem.

    Question: {question}

    Previous evaluator feedback:
    {feedback}

    Provide:
    1. Python code
    2. Explanation
    3. Time complexity
    4. Space complexity

    If feedback is provided, improve your previous solution.
    """

    return llm(prompt)


# EVALUATOR AGENT
def evaluator(question, solution):

    prompt = f"""
    You are a coding evaluator.

    Question: {question}

    Generated Solution:
    {solution}

    Evaluate:
    1. Logical correctness
    2. Edge cases
    3. Time complexity
    4. Space complexity
    5. Code optimization

    Give feedback.

    At the end write exactly one status:
    STATUS: APPROVED
    or
    STATUS: NEEDS IMPROVEMENT

    Approve only if the solution is logically correct
    and reasonably efficient.
    """

    return llm(prompt)


# MAIN WORKFLOW

question = input("Enter your coding question: ")

feedback = ""
final_solution = ""

for i in range(3):

    print(f"\n========== ITERATION {i+1} ==========")

    # Generate solution
    solution = generator(question, feedback)

    print("\nGENERATED CODE:")
    print(solution)

    # Evaluate solution
    feedback = evaluator(question, solution)

    print("\nEVALUATOR FEEDBACK:")
    print(feedback)

    final_solution = solution

    # Check approval status
    status = [
        line.strip()
        for line in feedback.splitlines()
        if line.strip().startswith("STATUS:")
    ]

    if status and status[-1] == "STATUS: APPROVED":
        print("\nSolution Approved!")
        break

    print("\nImproving the solution...")

print("\n========== FINAL OPTIMIZED SOLUTION ==========")
print(final_solution)