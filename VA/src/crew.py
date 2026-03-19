from crewai import Agent, Task, Crew, Process
from src.llm import get_google_llm
from src.tools import CodeScannerTool, DockerSandboxTool
from src.config import settings

def create_crew(api_key: str):
    llm = get_google_llm(api_key, settings.MODEL_NAME)
    scanner_tool = CodeScannerTool()
    sandbox_tool = DockerSandboxTool()

    auditor = Agent(
        role="Security Auditor",
        goal="Identify static vulnerabilities and security flaws in Python code",
        backstory="Expert in Python security standards and OWASP top 10.",
        llm=llm,
        tools=[scanner_tool],
        verbose=settings.VERBOSE,
        allow_delegation=False
    )

    simulator = Agent(
        role="Dynamic Analysis Simulator",
        goal="Execute code in sandbox to detect runtime anomalies",
        backstory="Specializes in safe code execution and behavior analysis.",
        llm=llm,
        tools=[sandbox_tool],
        verbose=settings.VERBOSE,
        allow_delegation=False
    )

    mentor = Agent(
        role="Code Mentor",
        goal="Teach developers how to fix found vulnerabilities with clear examples",
        backstory="Senior Engineer focused on education and best practices.",
        llm=llm,
        verbose=settings.VERBOSE,
        allow_delegation=False
    )

    task_audit = Task(
        description="Scan the provided code path: {code_path} for vulnerabilities using bandit. Report all findings with severity levels.",
        expected_output="List of static vulnerabilities found with severity (HIGH/MEDIUM/LOW) or 'No vulnerabilities found'.",
        agent=auditor
    )

    task_simulate = Task(
        description="Run the code content in sandbox: {code_content}. Observe runtime behavior, errors, and potential security issues.",
        expected_output="Runtime behavior report including any errors, exceptions, or suspicious behavior.",
        agent=simulator
    )

    task_teach = Task(
        description="Combine audit and simulation results. Create a comprehensive security report with vulnerabilities, risks, severity, and corrected code examples.",
        expected_output="Markdown report with: 1) Executive Summary, 2) Static Findings, 3) Dynamic Findings, 4) Vulnerability Details with Fixes, 5) Recommendations.",
        agent=mentor
    )

    crew = Crew(
        agents=[auditor, simulator, mentor],
        tasks=[task_audit, task_simulate, task_teach],
        process=Process.sequential,
        verbose=settings.VERBOSE,
        memory=False
    )
    return crew