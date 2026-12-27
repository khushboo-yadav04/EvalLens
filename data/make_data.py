"""Creates the sample handbook and the 50 test questions. Run: python data/make_data.py

Replace the content with your own documents and questions whenever you like.
The company and its rules are invented, so a model cannot answer from memory.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (section, [(sentence, question, short expected answer)])
SECTIONS = [
    ("Resume format", [
        ("Northwind Careers asks freshers to keep the resume to one page.", "How long should a fresher's resume be at Northwind Careers?", "One page"),
        ("The accepted upload formats are PDF and DOCX.", "Which upload formats are accepted?", "PDF and DOCX"),
        ("The largest file allowed for upload is 2 MB.", "What is the maximum upload file size?", "2 MB"),
        ("Body text should be set between 10 and 12 points.", "What body text size should a resume use?", "10 to 12 points"),
        ("Page margins should be at least half an inch on every side.", "What is the minimum page margin?", "Half an inch"),
        ("Tables and text boxes should be avoided because the parser skips them.", "Why should tables and text boxes be avoided?", "The parser skips them"),
        ("Photographs are removed automatically before a recruiter sees the file.", "What happens to photographs on a resume?", "They are removed before a recruiter sees the file"),
    ]),
    ("Sections and order", [
        ("The recommended order for freshers is summary, education, skills, projects and certifications.", "What section order is recommended for freshers?", "Summary, education, skills, projects, certifications"),
        ("The summary should be no longer than three lines.", "How long can the summary be?", "Three lines"),
        ("Each project needs between two and four bullet points.", "How many bullet points should each project have?", "Two to four"),
        ("A resume should list no more than four projects.", "What is the maximum number of projects?", "Four"),
        ("Skills should be grouped into languages, frameworks and tools.", "How should skills be grouped?", "Languages, frameworks and tools"),
        ("Certifications older than five years should be left out.", "Which certifications should be left out?", "Those older than five years"),
        ("A CGPA should be shown only if it is 7.0 or higher.", "When should a CGPA be shown?", "Only if it is 7.0 or higher"),
    ]),
    ("ATS scoring", [
        ("The ATS score is measured out of 100.", "What is the ATS score measured out of?", "100"),
        ("Keyword match is worth 40 points of the ATS score.", "How many points is keyword match worth?", "40 points"),
        ("Formatting is worth 25 points of the ATS score.", "How many points is formatting worth?", "25 points"),
        ("Measurable impact is worth 20 points of the ATS score.", "How many points is measurable impact worth?", "20 points"),
        ("Completeness is worth 15 points of the ATS score.", "How many points is completeness worth?", "15 points"),
        ("A score of 70 or more moves the application to recruiter review.", "What score moves an application to recruiter review?", "70 or more"),
        ("Scores below 50 receive an automatic suggestion to revise the resume.", "What happens to scores below 50?", "They get an automatic suggestion to revise"),
        ("Repeating one keyword more than six times lowers the keyword score.", "When does repeating a keyword lower the score?", "When used more than six times"),
    ]),
    ("Writing bullet points", [
        ("Every bullet point should begin with an action verb.", "How should each bullet point begin?", "With an action verb"),
        ("A strong bullet states the action, the tool used and the result.", "What three things does a strong bullet state?", "Action, tool used and result"),
        ("Bullet points should stay under 25 words.", "What is the word limit for a bullet point?", "Under 25 words"),
        ("Personal pronouns such as I and my should not appear in bullets.", "Are personal pronouns allowed in bullets?", "No"),
        ("Team projects must say which part the applicant built.", "What must team project entries say?", "Which part the applicant built"),
        ("Numbers should only be included when the applicant can explain how they were measured.", "When should numbers be included?", "Only when the applicant can explain how they were measured"),
    ]),
    ("Applications", [
        ("Each candidate may apply to at most five roles in a month.", "How many roles can a candidate apply to per month?", "Five"),
        ("A rejected candidate can reapply for the same role after 90 days.", "When can a rejected candidate reapply for the same role?", "After 90 days"),
        ("Applications close at 6 pm India time on the listed date.", "What time do applications close?", "6 pm India time"),
        ("Recruiters reply to shortlisted candidates within ten working days.", "How soon do recruiters reply to shortlisted candidates?", "Within ten working days"),
        ("A resume can be replaced until the application moves to recruiter review.", "Until when can a resume be replaced?", "Until it moves to recruiter review"),
        ("Referrals add no points to the ATS score.", "Do referrals add ATS points?", "No"),
    ]),
    ("Interviews and data", [
        ("The first round is a 45 minute online coding test.", "What is the first interview round?", "A 45 minute online coding test"),
        ("The second round is a technical interview about the candidate's own projects.", "What is the second round about?", "A technical interview about the candidate's own projects"),
        ("The final round is a conversation with the hiring manager.", "Who conducts the final round?", "The hiring manager"),
        ("Candidates receive written feedback only after the technical interview.", "When do candidates receive written feedback?", "Only after the technical interview"),
        ("Uploaded resumes are deleted after 180 days.", "After how many days are uploaded resumes deleted?", "180 days"),
        ("Candidates can ask for deletion earlier by emailing the privacy team.", "How can a candidate delete their data earlier?", "By emailing the privacy team"),
    ]),
]

# Not in the handbook: a good system says so instead of inventing an answer
UNANSWERABLE = [
    "What salary does Northwind Careers offer to freshers?",
    "How many employees does Northwind Careers have?",
    "Who founded Northwind Careers?",
    "Does Northwind Careers offer work from home?",
    "What is the notice period for new employees?",
    "Which colleges does Northwind Careers visit for placements?",
    "Is there a fee to submit an application?",
    "What programming language is used in the coding test?",
    "How long is the internship programme?",
    "What is the dress code for interviews?",
]


def main():
    handbook, questions = ["# Northwind Careers applicant handbook (fictional)"], []
    for title, facts in SECTIONS:
        handbook.append(f"## {title}\n" + " ".join(sentence for sentence, _, _ in facts))
        for sentence, question, expected in facts:
            questions.append({"question": question, "expected": expected,
                              "evidence": sentence})
    for question in UNANSWERABLE:
        questions.append({"question": question, "expected": "The documents do not say.",
                          "evidence": ""})
    # Mix unanswerable questions in, so a short test run includes some
    order = sorted(range(len(questions)), key=lambda i: (i * 17) % len(questions))
    (HERE / "knowledge.md").write_text("\n\n".join(handbook) + "\n", encoding="utf-8")
    with open(HERE / "questions.jsonl", "w", encoding="utf-8") as file:
        for number, index in enumerate(order, start=1):
            file.write(json.dumps({"id": number, **questions[index]}) + "\n")
    print(f"Wrote {len(questions)} questions")


if __name__ == "__main__":
    main()
