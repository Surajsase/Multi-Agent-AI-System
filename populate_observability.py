import asyncio
import uuid
from datetime import datetime, timedelta
import random

from sqlalchemy.ext.asyncio import AsyncSession
from database import AsyncSessionLocal
from app.execution.models import Execution, Task, AgentExecutionLog
from app.workflow.models import Workflow
from app.auth.models import Project
from app.agent.models import Agent

async def populate():
    async with AsyncSessionLocal() as db:
        # Create a mock project
        project_id = uuid.uuid4()
        proj = Project(id=project_id, name="Observability Demo Project", description="Demo")
        db.add(proj)
        
        # Create a mock workflow
        workflow_id = uuid.uuid4()
        wf = Workflow(
            id=workflow_id,
            name="Data Processing Pipeline",
            description="Extract, analyze, and report on sales data",
            definition={"nodes": [], "edges": []},
            project_id=project_id
        )
        db.add(wf)
        
        # Generate some executions
        statuses = ["COMPLETED", "COMPLETED", "COMPLETED", "FAILED", "RUNNING", "PENDING"]
        
        base_time = datetime.utcnow() - timedelta(hours=24)
        
        for i in range(15):
            exec_id = uuid.uuid4()
            status = random.choice(statuses)
            started_at = base_time + timedelta(hours=i*1.5)
            completed_at = started_at + timedelta(minutes=random.randint(2, 45)) if status in ["COMPLETED", "FAILED"] else None
            
            ex = Execution(
                id=exec_id,
                workflow_id=workflow_id,
                status=status,
                started_at=started_at,
                completed_at=completed_at,
                result={"summary": f"Execution finished with status {status}"} if status == "COMPLETED" else None,
                created_at=started_at - timedelta(seconds=10)
            )
            db.add(ex)
            
            # Create tasks for this execution
            agents = ["Data Analyst", "Report Generator", "Security Scanner"]
            
            for j, agent_name in enumerate(agents):
                # If execution is pending/running, maybe not all tasks are there
                if status == "PENDING" and j > 0:
                    break
                
                task_id = uuid.uuid4()
                agent_id = uuid.uuid4() # Mock agent ID
                
                t_status = "COMPLETED"
                if status == "FAILED" and j == len(agents) - 1:
                    t_status = "FAILED"
                elif status == "RUNNING" and j == len(agents) - 1:
                    t_status = "RUNNING"
                elif status == "PENDING":
                    t_status = "PENDING"
                    
                t = Task(
                    id=task_id,
                    execution_id=exec_id,
                    agent_id=agent_id,
                    status=t_status,
                    input_data={"instruction": f"Run task for {agent_name}"},
                    output_data={"result": "Success"} if t_status == "COMPLETED" else None,
                    created_at=started_at + timedelta(minutes=j*5)
                )
                db.add(t)
                
                # Add agent execution logs
                phases = ["plan", "execute", "validate", "report"]
                for k, phase in enumerate(phases):
                    if t_status == "PENDING":
                        break
                    if t_status == "RUNNING" and k > 1:
                        break
                        
                    log_msg = f"Completed phase {phase} successfully"
                    if t_status == "FAILED" and phase == "execute":
                        log_msg = f"Error during execution: Connection timeout on {agent_name}"
                        
                    log = AgentExecutionLog(
                        task_id=task_id,
                        agent_name=agent_name,
                        phase=phase,
                        log_message=log_msg,
                        created_at=started_at + timedelta(minutes=j*5 + k)
                    )
                    db.add(log)
                    
        await db.commit()
        print("Successfully populated mock Observability data!")

if __name__ == "__main__":
    asyncio.run(populate())
