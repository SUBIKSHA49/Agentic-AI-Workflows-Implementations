
import pandas as pd
import ollama
import json
from datetime import date

# ==========================================
# STEP 1: LOAD CSV DATASETS
# ==========================================

placements = pd.read_csv("placement_companies.csv")
internships = pd.read_csv("internship_companies.csv")
achievements = pd.read_csv("student_achievements.csv")
rules = pd.read_csv("placement_rules_100.csv")

MODEL = "qwen2.5:3b"


# ==========================================
# STEP 2: SPECIALIZED PROMPTS
# ==========================================

prompts = {

    "first_year": """
    You are a First Year Student Assistant.

    Help students with:
    - College rules and regulations
    - Attendance reminders
    - Basic academic doubts
    - Beginner coding practice
    - Exam preparation
    - Study plans

    Explain concepts in a simple manner.
    """,

    "third_year": """
    You are a Third Year Internship Assistant.

    Help students with:
    - Internship opportunities
    - Company eligibility
    - CGPA requirements
    - Backlog requirements
    - Internship selection rounds
    - Internship preparation
    - Details of seniors who secured internships

    Use the supplied database information.
    Never invent company criteria or student achievements.
    """,

    "prefinal_year": """
    You are a Pre-Final Year Placement Preparation Assistant.

    Help students with:
    - Upcoming placement companies
    - Placement eligibility
    - Aptitude preparation
    - Coding preparation
    - Resume building
    - Mock interviews
    - Technical interview preparation

    Use the supplied database information for company details.
    """,

    "final_year": """
    You are a Final Year Placement Assistant.

    Help students with:
    - Current and upcoming company drives
    - Company eligibility criteria
    - Placement rules
    - Number of recruitment rounds
    - Interview preparation
    - Selection procedures
    - Offer and joining information

    Use only the supplied database information.
    Never invent official company rules.
    """
}


# ==========================================
# STEP 3: QWEN ROUTER
# ==========================================

def route_query(year, query):

    router_prompt = f"""
    You are a student query classification router.

    Student academic year: {year}

    Student query: {query}

    Classify the query into exactly one category:

    academics
    internship_opportunities
    internship_eligibility
    internship_achievements
    upcoming_placements
    placement_eligibility
    placement_rules
    placement_preparation
    general

    Return only the category name.
    Do not explain.
    """

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "user", "content": router_prompt}
        ]
    )

    category = response["message"]["content"].strip().lower()

    valid_categories = [
        "academics",
        "internship_opportunities",
        "internship_eligibility",
        "internship_achievements",
        "upcoming_placements",
        "placement_eligibility",
        "placement_rules",
        "placement_preparation",
        "general"
    ]

    if category not in valid_categories:
        return "general"

    return category


# ==========================================
# STEP 4: HELPER FUNCTIONS
# ==========================================

def get_company(query, dataframe):

    query_lower = query.lower()

    for company in dataframe["Company"].dropna().unique():

        if str(company).lower() in query_lower:
            return company

    return None


def get_context(data):

    if data is None or len(data) == 0:
        return "No matching records found in the database."

    return data.to_string(index=False)


# ==========================================
# STEP 5: INTERNSHIP RETRIEVAL
# ==========================================

def internship_opportunities(query):

    department = input("Enter your department: ").strip()

    year = input("Enter your academic year: ").strip()

    data = internships[
        internships["Eligible_Departments"].str.contains(
            department, case=False, na=False
        )
        &
        internships["Eligible_Year"].str.contains(
            "3rd year", case=False, na=False
        )
    ]

    return get_context(data)


# ==========================================
# STEP 6: INTERNSHIP ELIGIBILITY
# ==========================================

def internship_eligibility(query):

    company = get_company(query, internships)

    if company is None:
        company = input("Enter company name: ").strip()

    data = internships[
        internships["Company"].str.lower() == company.lower()
    ]

    if data.empty:
        return "Company not found in internship database."

    company_data = data.iloc[0]

    cgpa = float(input("Enter your CGPA: "))
    backlogs = int(input("Enter current backlogs: "))
    department = input("Enter your department: ").strip()
    year = input("Enter your academic year: ").strip()

    min_cgpa = float(company_data["Minimum_CGPA_Sample"])
    max_backlogs = int(
        company_data["Maximum_Active_Backlogs_Sample"]
    )

    dept_eligible = department.lower() in (
        str(company_data["Eligible_Departments"]).lower()
    )

    year_eligible = year.lower() in (
        str(company_data["Eligible_Year"]).lower()
    )

    cgpa_eligible = cgpa >= min_cgpa
    backlog_eligible = backlogs <= max_backlogs

    result = f"""
    Company: {company}
    Your CGPA: {cgpa}
    Required CGPA: {min_cgpa}

    Your Backlogs: {backlogs}
    Allowed Backlogs: {max_backlogs}

    Department Eligible: {dept_eligible}
    Year Eligible: {year_eligible}
    CGPA Eligible: {cgpa_eligible}
    Backlog Eligible: {backlog_eligible}

    Final Eligibility:
    {"ELIGIBLE" if all([
        dept_eligible, year_eligible,
        cgpa_eligible, backlog_eligible
    ]) else "NOT ELIGIBLE"}
    """

    return result


# ==========================================
# STEP 7: STUDENT ACHIEVEMENTS
# ==========================================

def internship_achievements(query):

    company = get_company(query, achievements)

    if company:

        data = achievements[
            achievements["Company"].str.lower()
            == company.lower()
        ]

    else:
        data = achievements

    return get_context(data)


# ==========================================
# STEP 8: UPCOMING PLACEMENTS
# ==========================================

def upcoming_placements(query):

    today = pd.Timestamp(date.today())

    data = placements.copy()

    data["Drive_Date_Sample"] = pd.to_datetime(
        data["Drive_Date_Sample"],
        errors="coerce"
    )

    # Only upcoming records
    data = data[
        data["Drive_Date_Sample"] >= today
    ]

    company = get_company(query, placements)

    if company:
        data = data[
            data["Company"].str.lower() == company.lower()
        ]

    return get_context(data)


# ==========================================
# STEP 9: PLACEMENT ELIGIBILITY
# ==========================================

def placement_eligibility(query):

    company = get_company(query, placements)

    if company is None:
        company = input("Enter company name: ").strip()

    data = placements[
        placements["Company"].str.lower() == company.lower()
    ]

    if data.empty:
        return "Company not found in placement database."

    company_data = data.iloc[0]

    cgpa = float(input("Enter your CGPA: "))
    backlogs = int(input("Enter current backlogs: "))
    department = input("Enter your department: ").strip()

    min_cgpa = float(company_data["Minimum_CGPA_Sample"])

    max_backlogs = int(
        company_data["Maximum_Backlogs_Sample"]
    )

    dept_eligible = department.lower() in (
        str(company_data["Eligible_Departments"]).lower()
    )

    cgpa_eligible = cgpa >= min_cgpa
    backlog_eligible = backlogs <= max_backlogs

    result = f"""
    Company: {company}

    Your CGPA: {cgpa}
    Required CGPA: {min_cgpa}

    Current Backlogs: {backlogs}
    Allowed Backlogs: {max_backlogs}

    Department Eligible: {dept_eligible}
    CGPA Eligible: {cgpa_eligible}
    Backlog Eligible: {backlog_eligible}

    Final Result:
    {"ELIGIBLE" if all([
        dept_eligible,
        cgpa_eligible,
        backlog_eligible
    ]) else "NOT ELIGIBLE"}
    """

    return result


# ==========================================
# STEP 10: PLACEMENT RULES
# ==========================================

def placement_rules(query):

    keywords = [
        "cgpa", "backlog", "round", "interview",
        "resume", "attendance", "offer", "test",
        "aptitude", "registration", "eligibility",
        "placement", "selection"
    ]

    matched = rules[
        rules["Rule_Title"].str.contains(
            "|".join(keywords),
            case=False,
            na=False
        )
        |
        rules["Guideline"].str.contains(
            "|".join(keywords),
            case=False,
            na=False
        )
    ]

    return get_context(matched)


# ==========================================
# STEP 11: QWEN RESPONSE GENERATOR
# ==========================================

def generate_response(year, query, category, context):

    prompt = f"""
    Student Academic Year: {year}

    Student Question: {query}

    Query Category: {category}

    Retrieved Database Information:
    {context}

    Instructions:
    1. Answer the student's question clearly.
    2. Use the retrieved information.
    3. Do not invent company criteria.
    4. Do not invent placement dates.
    5. If information is unavailable, say so.
    6. Explain eligibility requirements separately.
    7. Be student-friendly and concise.
    """

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": prompts[year]
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]


# ==========================================
# STEP 12: MAIN STUDENT AGENT
# ==========================================

def student_agent():

    print("\n================================")
    print(" COLLEGE STUDENT GUIDANCE AGENT")
    print("================================")

    print("""
    1. First Year
    2. Third Year
    3. Pre-Final Year
    4. Final Year
    """)

    choice = input("Select your academic year: ").strip()

    year_mapping = {
        "1": "first_year",
        "2": "third_year",
        "3": "prefinal_year",
        "4": "final_year"
    }

    if choice not in year_mapping:
        print("Invalid year selection.")
        return

    year = year_mapping[choice]

    query = input("\nEnter your question: ")

    # LLM Router
    category = route_query(year, query)

    print("\nSelected Route:", category)

    # Route to the relevant data source
    if category == "internship_opportunities":
        context = internship_opportunities(query)

    elif category == "internship_eligibility":
        context = internship_eligibility(query)

    elif category == "internship_achievements":
        context = internship_achievements(query)

    elif category == "upcoming_placements":
        context = upcoming_placements(query)

    elif category == "placement_eligibility":
        context = placement_eligibility(query)

    elif category == "placement_rules":
        context = placement_rules(query)

    elif category == "placement_preparation":
        context = get_context(rules)

    else:
        context = "No specific database information required."

    # Specialized LLM response
    answer = generate_response(
        year, query, category, context
    )

    print("\n================================")
    print("       AGENT RESPONSE")
    print("================================")

    print(answer)


# ==========================================
# STEP 13: EXECUTE
# ==========================================

if __name__ == "__main__":
    student_agent()
