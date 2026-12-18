
import requests
import json
from concurrent.futures import ThreadPoolExecutor

# LLM CALL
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

# ORCHESTRATOR
def orchestrator(task):

    prompt = f"""
    You are an orchestrator.

    Divide this task into exactly 3 independent subtasks.

    Task: {task}

    Return only JSON:
    {{
        "tasks": [
            "task 1",
            "task 2",
            "task 3"
        ]
    }}
    """

    result = llm(prompt)

    start = result.find("{")
    end = result.rfind("}") + 1

    return json.loads(result[start:end])["tasks"]

# WORKER LLM CALLS
def worker(task):

    prompt = f"""
    Complete the following subtask:

    {task}

    Give a clear result.
    """

    return llm(prompt)

# SYNTHESIZER
def synthesizer(task, results):

    prompt = f"""
    Original task:
    {task}

    Worker results:
    {json.dumps(results, indent=2)}

    Combine all results into one final answer.
    """

    return llm(prompt)

# MAIN PROGRAM
task = input("Enter your task: ")

# Step 1: Orchestrator
print("\nOrchestrator dividing the task...")

tasks = orchestrator(task)

# Step 2: Three parallel LLM calls
print("\nWorkers executing simultaneously...")

with ThreadPoolExecutor(max_workers=3) as executor:

    results = list(executor.map(worker, tasks))

# Step 3: Synthesizer
print("\nSynthesizing results...")

final_output = synthesizer(task, results)

# Step 4: Output
print("\n========== FINAL OUTPUT ==========")
print(final_output)