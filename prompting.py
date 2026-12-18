
import pandas as pd
import ollama

MODEL = "qwen2.5:3b"

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# STEP 1: Load student CSV
df = pd.read_csv("students.csv")

# STEP 2: Get Roll Number from user
roll_number = input("Enter your Roll Number: ").strip()

# STEP 3: Search student
student_data = df[
    df["Roll_Number"].astype(str).str.strip() == roll_number
]

if student_data.empty:
    print("Student not found!")
else:

    student = student_data.iloc[0]

    print("\nStudent Found!")
    print("Name:", student["Name"])

    # STEP 4: Gate 1 - Fee Verification
    if str(student["Fees_Status"]).strip().lower() != "paid":

        print("\nGate 1 Failed: Fees not paid.")
        print("Hall Ticket Cannot Be Generated.")

    else:

        print("\nGate 1 Passed: Fees Paid.")

        # STEP 5: Gate 2 - Attendance Verification
        attendance = float(student["Attendance"])

        if attendance < 75:

            print("Gate 2 Failed: Attendance below 75%.")
            print("Hall Ticket Cannot Be Generated.")

        else:

            print("Gate 2 Passed: Attendance Eligible.")

            # STEP 6: Generate Hall Ticket PDF
            filename = f"Hall_Ticket_{roll_number}.pdf"

            pdf = SimpleDocTemplate(
                filename,
                pagesize=A4
            )

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "HallTitle",
                parent=styles["Title"],
                alignment=1,
                textColor=colors.darkblue
            )

            story = []

            story.append(
                Paragraph(
                    "STUDENT EXAMINATION HALL TICKET",
                    title_style
                )
            )

            story.append(Spacer(1, 40))

            details = [
                ("Roll Number", student["Roll_Number"]),
                ("Name", student["Name"]),
                ("Department", student["Dept"]),
                ("Year", student["Year"]),
                ("Hall Number", student["Hall_Number"])
            ]

            for label, value in details:
                story.append(
                    Paragraph(
                        f"<b>{label}:</b> {value}",
                        styles["Heading2"]
                    )
                )
                story.append(Spacer(1, 20))

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "ELIGIBILITY STATUS: APPROVED",
                    styles["Heading2"]
                )
            )

            pdf.build(story)

            print("\nBoth Gates Passed!")

            # STEP 7: Qwen AI response
            response = ollama.chat(
                model="qwen2.5:3b",
                messages=[
                    {
                        "role": "user",
                        "content": (
                            f"Generate a short confirmation for "
                            f"{student['Name']}. Their fees are paid, "
                            f"attendance is {attendance}%, and their "
                            f"hall ticket has been generated as "
                            f"{filename}. "
                        )
                    }
                ]
            )

            print("\nAI Agent Response:")
            print(response["message"]["content"])

            print("\nHall Ticket Generated:", filename)
