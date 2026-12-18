
import requests
import json
from pypdf import PdfReader
from concurrent.futures import ThreadPoolExecutor


# ==========================================
# LLM CONNECTION
# ==========================================

def llm(prompt):

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    response.raise_for_status()

    return response.json()["response"]


# ==========================================
# RESUME UPLOAD
# ==========================================

def upload_resume(path):

    reader = PdfReader(path)

    resume = ""

    for page in reader.pages:
        resume += page.extract_text() or ""

    return resume


# ==========================================
# AGENT 1: RESUME ANALYZER
# ==========================================

def resume_analyzer(resume):

    prompt = f"""
    Analyze the candidate resume.

    Extract:
    1. Skills
    2. Projects
    3. Education
    4. Experience
    5. Technologies

    Resume:
    {resume}
    """

    return llm(prompt)


# ==========================================
# AGENT 2: QUESTION GENERATOR
# ==========================================

def question_generator(analysis):

    prompt = f"""
    You are an experienced technical interviewer.

    Based on the resume, generate exactly 5 interview questions.

    Include:
    1. Technical question
    2. Project discussion question
    3. Coding question
    4. Problem solving question
    5. HR question

    Return ONLY valid JSON in this format:

    {{
        "questions": [
            {{
                "round": "Technical Round",
                "question": "Your question here"
            }}
        ]
    }}

    Candidate Resume Analysis:
    {analysis}
    """

    result = llm(prompt)

    try:
        start = result.index("{")
        end = result.rindex("}") + 1

        data = json.loads(result[start:end])

        return data["questions"]

    except (ValueError, json.JSONDecodeError, KeyError):
        print("Question generation failed. Please try again.")
        return []


# ==========================================
# AGENT 3: INTERVIEW PLANNER
# ==========================================

def interview_planner(analysis):

    prompt = f"""
    Create an interview preparation plan based on this resume.

    Include:
    1. Technical Round
    2. Project Discussion
    3. Coding Round
    4. HR Round

    Mention important topics for each round.

    Resume:
    {analysis}
    """

    return llm(prompt)


# ==========================================
# AGENT 4: ANSWER EVALUATOR
# ==========================================

def answer_evaluator(question, answer):

    prompt = f"""
    You are a technical interview evaluator.

    Evaluate the candidate answer.

    Question:
    {question}

    Candidate Answer:
    {answer}

    Provide:
    1. Score out of 10
    2. Technical correctness
    3. Missing concepts
    4. Accuracy of answer

    Be fair and do not give high marks without justification.
    """

    return llm(prompt)


# ==========================================
# AGENT 5: FEEDBACK AGENT
# ==========================================

def feedback_agent(question, answer):

    prompt = f"""
    You are an interview communication coach.

    Review the candidate answer.

    Question:
    {question}

    Candidate Answer:
    {answer}

    Provide:
    1. Strengths
    2. Weaknesses
    3. Communication feedback
    4. Suggestions for improvement
    5. How to improve the answer

    Focus on clarity and completeness.
    """

    return llm(prompt)


# ==========================================
# AGENT 6: AGGREGATOR
# ==========================================

def aggregator(results):

    prompt = f"""
    You are the final interview report generator.

    Combine all the interview evaluations and feedback.

    Interview Results:
    {json.dumps(results, indent=2)}

    Generate a final report with:

    1. Overall interview performance
    2. Average score out of 10
    3. Strong areas
    4. Weak areas
    5. Technical knowledge assessment
    6. Communication assessment
    7. Improvement suggestions
    8. Preparation roadmap

    Do not invent scores. Use the individual evaluation results.
    """

    return llm(prompt)


# ==========================================
# MAIN PROGRAM
# ==========================================

print("\n===================================")
print("      AI MOCK INTERVIEW SYSTEM")
print("===================================")


# STEP 1: Upload Resume

resume_path = input("\nEnter your resume PDF path: ")

try:
    resume = upload_resume(resume_path)

    if not resume.strip():
        print("No readable text found in the PDF.")
        raise SystemExit

except Exception as e:
    print("Resume upload error:", e)
    raise SystemExit


# STEP 2: Resume Analysis

print("\nAnalyzing Resume...")

analysis = resume_analyzer(resume)

print("\nRESUME ANALYSIS")
print(analysis)


# STEP 3: Parallel Question Generation and Planning

print("\nPreparing Interview...")

with ThreadPoolExecutor(max_workers=2) as executor:

    q_task = executor.submit(question_generator, analysis)

    p_task = executor.submit(interview_planner, analysis)

    questions = q_task.result()
    plan = p_task.result()


print("\nINTERVIEW PLAN")
print(plan)


if not questions:
    print("\nNo questions generated. Please run again.")
    raise SystemExit


# STEP 4: Ask Questions One by One

results = []

for i, item in enumerate(questions, start=1):

    question = item["question"]
    round_name = item["round"]

    print("\n===================================")
    print(f"       {round_name}")
    print(f"       QUESTION {i}/{len(questions)}")
    print("===================================")

    print("\nQuestion:", question)

    answer = input("\nYour Answer: ")

    if not answer.strip():
        answer = "No answer provided."


    # STEP 5: Parallel Answer Evaluation and Feedback

    print("\nEvaluating your answer...")

    with ThreadPoolExecutor(max_workers=2) as executor:

        e_task = executor.submit(
            answer_evaluator, question, answer
        )

        f_task = executor.submit(
            feedback_agent, question, answer
        )

        evaluation = e_task.result()
        feedback = f_task.result()


    # STEP 6: Display Results

    print("\n========== EVALUATION ==========")
    print(evaluation)

    print("\n========== FEEDBACK ==========")
    print(feedback)


    # Store results for aggregator

    results.append({
        "round": round_name,
        "question": question,
        "answer": answer,
        "evaluation": evaluation,
        "feedback": feedback
    })


    # Move to next question

    if i < len(questions):

        input("\nPress Enter to continue to the next question...")


# STEP 7: Final Aggregation

print("\n===================================")
print("       FINAL INTERVIEW REPORT")
print("===================================")

print("\nGenerating overall performance report...")

final_report = aggregator(results)

print("\n", final_report)

print("\n===================================")
print("       INTERVIEW COMPLETED")
print("===================================")
