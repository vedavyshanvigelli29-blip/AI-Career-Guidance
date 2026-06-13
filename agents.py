import os

from crewai import Agent
from crewai import Task
from crewai import Crew
from crewai import LLM
from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


llm = LLM(
    model="gemini/gemini-2.5-flash",
    temperature=0.4
)

assessmentAgent = Agent(

    role="Assessment Generator",

    goal="""
    Generate assessment questions
    based on student profile
    """,

    backstory="""
    You are an expert career
    assessment specialist.
    """,

    verbose=True,

    llm=llm
)
evaluationAgent = Agent(

    role="Assessment Evaluator",

    goal="""
    Analyze assessment results
    and evaluate student skills.
    """,

    backstory="""
    You are an expert career
    evaluation specialist.
    """,

    verbose=True,

    llm=llm
)
careerAgent = Agent(

    role="Career Recommendation Specialist",

    goal="""
    Recommend suitable careers
    based on student assessment results.
    """,

    backstory="""
    You are an expert career counselor.
    You analyze student performance,
    strengths and weaknesses and
    recommend suitable careers.
    """,

    verbose=True,

    llm=llm
)
roadmapAgent = Agent(

    role="Learning Roadmap Planner",

    goal="""
    Create a personalized learning roadmap
    based on career recommendation.
    """,

    backstory="""
    You are an expert career mentor
    and learning planner.
    You create structured roadmaps
    for students.
    """,

    verbose=True,

    llm=llm
)

import json

def run_assessment(profile):

    assessmentTask = Task(

        description=f"""

                Skills:
                {profile.skills}

                Interests:
                {profile.interests}

                Goal:
                {profile.goal}

                Generate EXACTLY 10 MCQ questions.

                Return ONLY valid JSON.

                Format:

                [
                {{
                    "question":"Question text",
                    "options":[
                    "Option A",
                    "Option B",
                    "Option C",
                    "Option D"
                    ],
                    "answer":"Correct Option"
                }}
                ]

                No markdown.
                No explanations.
                Only JSON.

                """,

        expected_output="Valid JSON",

        agent=assessmentAgent
    )

    crew = Crew(
        agents=[assessmentAgent],
        tasks=[assessmentTask],
        verbose=True
    )

    result = crew.kickoff()

    return str(result)
    crew = Crew(

        agents=[assessmentAgent],

        tasks=[assessmentTask],

        verbose=True
    )

    return crew.kickoff()    
def evaluate_assessment(profile, score):

    evaluationTask = Task(

        description=f"""
Student Profile

Skills: {profile.skills}

Interests: {profile.interests}

Goal: {profile.goal}

Assessment Score: {score}/10

Return ONLY this format:

Skill Level:
<one line>

Strengths:
- point 1
- point 2
- point 3

Weaknesses:
- point 1
- point 2
- point 3

Do not write:
Evaluation Report
Student Profile
Assessment Score
Analysis

Do not use ** or markdown.
Keep response short and simple.
""",
        expected_output="""
Detailed evaluation report
""",

        agent=evaluationAgent
    )

    crew = Crew(

        agents=[evaluationAgent],

        tasks=[evaluationTask],

        verbose=True
    )

    return crew.kickoff()
def recommend_career(profile, score, report):

    careerTask = Task(

        description=f"""

Student Details

Skills:
{profile.skills}

Interests:
{profile.interests}

Goal:
{profile.goal}

Assessment Score:
{score}/10

Assessment Report:
{report}

Recommend:

1. Best Career
2. Why this career suits student
3. Required Skills
4. Future Scope
5. Salary Range

Do not use ** or markdown.
Keep response short and simple.

""",

        expected_output="""
Career recommendation report
""",

        agent=careerAgent
    )

    crew = Crew(

        agents=[careerAgent],

        tasks=[careerTask],

        verbose=True
    )

    return crew.kickoff()
def generate_roadmap(profile, career_report):

    roadmapTask = Task(

        description=f"""

Student Profile

Skills:
{profile.skills}

Interests:
{profile.interests}

Goal:
{profile.goal}

Career Recommendation:
{career_report}

Create:

Month 1
Month 2
Month 3
Month 4
Month 5
Month 6

For each month provide:

- Skills to learn
- Projects to build

Keep roadmap simple.

Do not use ** or markdown.
Keep response short and simple.

""",

        expected_output="""
6 month learning roadmap
""",

        agent=roadmapAgent
    )

    crew = Crew(

        agents=[roadmapAgent],

        tasks=[roadmapTask],

        verbose=True
    )

    return crew.kickoff()
resumeAgent = Agent(

    role="Resume Analyzer",

    goal="""
    Analyze student resume and
    identify missing skills.
    """,

    backstory="""
    You are an expert HR recruiter
    and ATS specialist.
    """,

    verbose=True,

    llm=llm
)

def analyze_resume(
    profile,
    career_report,
    roadmap_report,
    resume_text
):

    resumeTask = Task(

        description=f"""

Student Skills:
{profile.skills}

Career Recommendation:
{career_report}

Roadmap:
{roadmap_report}

Resume Content:
{resume_text}

Analyze:

1. Resume Score out of 10
2. Strengths
3. Missing Skills
4. Weaknesses
5. ATS Compatibility
6. Suggestions

Keep response short.
Keep response short and simple.


""",

        expected_output="""
Resume Analysis Report
""",

        agent=resumeAgent
    )

    crew = Crew(

        agents=[resumeAgent],

        tasks=[resumeTask],

        verbose=True
    )

    return crew.kickoff()