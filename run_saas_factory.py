import asyncio
import os
import json
from app.framework.specialists.orchestrator_agent import OrchestratorAgent

async def run_factory():
    print("==================================================")
    print(">>> LAUNCHING AUTONOMOUS SAAS FACTORY <<<")
    print("==================================================\n")
    
    # Define the massive 8-step hardcoded DAG for the "Fitness Tracking SaaS"
    saas_dag = {
        "original_task": "Build a Fitness Tracking SaaS",
        "subtasks": {
            "pm_1": {
                "id": "pm_1",
                "description": "Create Business Requirements Document (BRD) and User Stories for a Fitness Tracking SaaS.",
                "assigned_agent": "ProductManagerAgent",
                "dependencies": [],
                "retries": 1,
                "timeout_seconds": 120,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "research_2": {
                "id": "research_2",
                "description": "Research top competitors in the Fitness Tracking SaaS space and extract key features.",
                "assigned_agent": "ResearchAgent",
                "dependencies": ["pm_1"],
                "retries": 1,
                "timeout_seconds": 120,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "ui_3": {
                "id": "ui_3",
                "description": "Design the HTML/Tailwind CSS screens for the Dashboard and Profile pages based on the BRD.",
                "assigned_agent": "UIAgent",
                "dependencies": ["pm_1"],
                "retries": 1,
                "timeout_seconds": 180,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "coder_4": {
                "id": "coder_4",
                "description": "Write the core Python architecture, API endpoints, and data models based on the BRD and competitor research.",
                "assigned_agent": "CoderAgent",
                "dependencies": ["research_2", "ui_3"],
                "retries": 2,
                "timeout_seconds": 180,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "qa_5": {
                "id": "qa_5",
                "description": "Generate comprehensive Test Plans and Edge Case scenarios for the generated architecture.",
                "assigned_agent": "QAAgent",
                "dependencies": ["coder_4"],
                "retries": 1,
                "timeout_seconds": 120,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "sec_6": {
                "id": "sec_6",
                "description": "Perform Threat Modeling and OWASP Top 10 vulnerability scanning on the generated architecture.",
                "assigned_agent": "SecurityAgent",
                "dependencies": ["coder_4"],
                "retries": 1,
                "timeout_seconds": 120,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "devops_7": {
                "id": "devops_7",
                "description": "Generate Dockerfile, docker-compose.yml, and GitHub Actions CI pipeline.",
                "assigned_agent": "DevOpsAgent",
                "dependencies": ["qa_5", "sec_6"],
                "retries": 1,
                "timeout_seconds": 120,
                "continue_on_fail": False,
                "status": "PENDING"
            },
            "marketing_8": {
                "id": "marketing_8",
                "description": "Generate Go-To-Market strategy, landing page copy, and social media posts based on the final product features.",
                "assigned_agent": "MarketingAgent",
                "dependencies": ["qa_5", "sec_6"],
                "retries": 1,
                "timeout_seconds": 120,
                "continue_on_fail": False,
                "status": "PENDING"
            }
        }
    }
    
    orchestrator = OrchestratorAgent()
    
    print("Initiating Execution Loop...")
    result = await orchestrator.execute(saas_dag)
    
    print("\n==================================================")
    print(">>> EXECUTION COMPLETE <<<")
    print("==================================================\n")
    
    report = await orchestrator.report(result)
    print(report)
    
    print("\nCheck the ./outputs/ folder for the generated artifacts!")

if __name__ == "__main__":
    asyncio.run(run_factory())
