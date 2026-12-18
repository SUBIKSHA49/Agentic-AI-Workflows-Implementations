
# Agentic AI Workflow Implementations

A hands-on project exploring six Agentic AI workflow patterns using Python and Large Language Models (LLMs). Each workflow is implemented through a practical use case to understand how LLMs can interact with external tools, process information, delegate tasks, collaborate, and improve generated outputs.

## Project Structure

```text
Agentic-AI-Workflows-Implementations/
│
├── evaluator_optimizer_workflow/
│
├── orchestrator_workflow/
│
├── parallelization_workflow/
│
├── prompt_workflow/
│
├── Routing_workflow/
│   ├── data/
│   │   ├── internship_companies.csv
│   │   ├── placement_companies.csv
│   │   ├── placement_rules_100.csv
│   │   └── student_achievements.csv
│   │
│   └── route.py
│
├── augmented_flow.py
├── requirements.txt
└── README.md
```

## 1. Augmented LLM – Attendance Percentage Calculator

Implemented an Augmented LLM that combines Qwen 2.5 with an external Python calculation tool.

- Uses the LLM to understand user queries and identify attendance-related calculations.
- Extracts attended classes and total classes from the user's query.
- Dynamically decides whether an external calculator is required.
- Executes the Python calculator to calculate attendance percentage.
- Passes the calculated result back to the LLM to generate a natural-language response.
- Handles general questions directly through the LLM without invoking the calculator.

**Workflow:** User Query → LLM Decision → External Calculator (if required) → LLM Response.

## 2. Prompt Chaining – Student Fee and Attendance Verification

Developed a sequential workflow to automate student examination eligibility verification and hall-ticket generation.

- Retrieves student records from a CSV dataset using the roll number.
- Implements sequential eligibility checks through two verification gates.
- Gate 1 verifies whether the student's fees are paid.
- Gate 2 checks whether attendance meets the minimum 75% requirement.
- Generates a personalized examination hall-ticket PDF using ReportLab only when both conditions are satisfied.
- Uses Qwen 2.5 to generate a hall-ticket confirmation message.

**Workflow:** Student Details → Fee Verification → Attendance Verification → Hall Ticket Generation → AI Confirmation.

## 3. Routing – College Student Guidance Agent

Built an LLM-based student guidance system that classifies queries and routes them to specialized handlers based on student academic year and query intent.

- Uses Qwen 2.5 as a query classification router.
- Supports four academic-year profiles: First Year, Third Year, Pre-Final Year, and Final Year.
- Classifies queries into nine categories:
  - Academics
  - Internship Opportunities
  - Internship Eligibility
  - Internship Achievements
  - Upcoming Placements
  - Placement Eligibility
  - Placement Rules
  - Placement Preparation
  - General Queries
- Integrates four CSV datasets containing internship companies, placement companies, placement rules, and student achievements.
- Performs eligibility checks using CGPA, backlog count, department, and academic year.
- Retrieves relevant company and placement information before generating student-specific responses.

**Workflow:** Student Query → LLM Router → Specialized Handler → CSV Data Retrieval / Eligibility Check → LLM Response.

**Dataset Note:** The CSV files contain synthetic sample data created exclusively for development, testing, and demonstration purposes. They do not represent actual student or organizational records.

## 4. Parallelization – Resume-Based AI Mock Interview

Implemented a multi-agent mock interview system that uses parallel execution to conduct and evaluate interview responses.

- Extracts candidate skills, projects, education, experience, and technologies from an uploaded PDF resume.
- Uses a Question Generator Agent to create five resume-based questions covering technical, project, coding, problem-solving, and HR rounds.
- Uses an Interview Planner Agent to prepare a round-wise interview roadmap.
- Presents questions interactively, one at a time.
- Executes the Answer Evaluator Agent and Feedback Agent simultaneously for each submitted answer.
- Evaluates technical correctness, missing concepts, answer accuracy, communication, strengths, and weaknesses.
- Uses an Aggregator Agent to combine the individual evaluations and generate a final interview performance report.

**Workflow:** Resume Analysis → Parallel Question Generation and Interview Planning → Interactive Interview → Parallel Answer Evaluation and Feedback → Aggregated Report.

## 5. Orchestrator-Workers – Dynamic Task Delegation

Implemented an LLM-driven task delegation system in which a central orchestrator dynamically breaks down user requests into independent subtasks.

- Accepts complex tasks from the user.
- Uses an Orchestrator LLM to identify and generate three independent subtasks in JSON format.
- Dynamically assigns the generated subtasks to worker LLM calls.
- Executes the three workers simultaneously using Python ThreadPoolExecutor.
- Collects individual worker outputs.
- Uses a Synthesizer LLM to combine all worker results into a unified response.

**Example:** A Python interview preparation request is divided into identifying important topics, preparing a coding practice schedule, and suggesting mock interview preparation strategies.

**Workflow:** User Task → Orchestrator → Dynamic Task Decomposition → Parallel Workers → Synthesizer → Final Output.

## 6. Evaluator-Optimizer – Coding Solution Optimization

Developed an iterative LLM-based coding solution improvement system using Generator and Evaluator agents.

- Accepts a coding problem directly from the user.
- Uses a Generator Agent to produce a Python solution with an explanation and time and space complexity.
- Uses an Evaluator Agent to assess logical correctness, edge cases, time complexity, space complexity, and optimization.
- Generates structured feedback with an approval status.
- Passes evaluator feedback back to the Generator Agent to refine the previous solution.
- Repeats the generation and evaluation process for a maximum of three iterations.
- Displays the final generated solution.

**Workflow:** Coding Problem → Generator → Evaluator → Feedback → Optimized Solution → Final Output.

**Note:** Evaluation is currently LLM-based; generated code is not automatically executed against test cases.

## Technologies Used

- Python
- Ollama
- Qwen 2.5 (3B)
- Prompt Engineering
- Pandas
- PyPDF
- ReportLab
- Requests
- JSON
- ThreadPoolExecutor
- CSV Data Processing

## Key Learning Outcomes

- Practical implementation of six Agentic AI workflow patterns.
- LLM integration with external Python tools.
- Sequential prompt execution and conditional routing.
- Parallel LLM execution and multi-agent collaboration.
- Dynamic task decomposition and delegation.
- Iterative response generation and evaluation.
- Building practical AI-powered automation systems.

## Project Objective

To gain hands-on experience in Agentic AI system design by implementing different LLM orchestration patterns and applying them to practical problems involving student administration, placement guidance, interview preparation, dynamic task delegation, and coding solution optimization.
