import asyncio
import json
import time
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.registry import AgentRegistry
from app.framework.llm import generate_json
from redis_client import get_redis_client
from app.enterprise.kafka_client import event_bus

class OrchestratorAgent(BaseAgent):
    """
    Enterprise-Grade Workflow Engine that orchestrates other agents using a DAG execution model.
    Supports retries, timeouts, conditional failure recovery, and branch cancellation.
    """
    def __init__(self, name: str = "OrchestratorAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Use an LLM to break down the task into an advanced DAG of subtasks."""
        original_task = task_input.get("task", "Unknown Task")
        
        system_prompt = '''
        You are an Enterprise Workflow Orchestrator. Break down the user's task into a detailed Directed Acyclic Graph (DAG) of subtasks.
        Available agents: ResearchAgent, WriterAgent, AnalystAgent, AggregatorAgent, CriticAgent, ReflectionAgent, ProductManagerAgent, UIUXDesignerAgent, SoftwareArchitectAgent, FrontendDeveloperAgent, BackendDeveloperAgent, DatabaseArchitectAgent, QAAgent, SecurityAgent, DevOpsAgent, GitHubAgent, DeploymentAgent, MonitoringAgent, MarketingAgent, SalesAgent.
        
        CRITICAL INSTRUCTION: For large "SaaS Generation" tasks, you MUST automatically generate an end-to-end workflow sequence involving these agents in logical order:
        1. ProductManagerAgent (Requirements)
        2. ResearchAgent (Market Research)
        3. UIUXDesignerAgent (Design & Figma)
        4. SoftwareArchitectAgent (Architecture)
        5. FrontendDeveloperAgent (React/Next.js code)
        6. BackendDeveloperAgent (FastAPI/Spring Boot code)
        7. DatabaseArchitectAgent (Schemas)
        8. QAAgent (Test Plans & Scripts)
        9. SecurityAgent (Threat Model & Scanning)
        10. GitHubAgent (Repo & Push)
        11. DevOpsAgent (Docker/K8s)
        12. DeploymentAgent (IaC/Terraform)
        13. MonitoringAgent (Prometheus/Grafana)
        14. MarketingAgent (Go-To-Market)
        15. SalesAgent (Outreach/Sales Scripts)
        16. CriticAgent (Review)
        17. ReflectionAgent (Self-Improvement)
        
        Use the AggregatorAgent as the final node when multiple disparate outputs need to be compiled.
        
        Output JSON matching this schema:
        {
          "original_task": "string",
          "subtasks": {
            "task_id_1": {
              "id": "task_id_1",
              "description": "string",
              "assigned_agent": "ResearchAgent",
              "dependencies": [], // Array of prerequisite task IDs
              "retries": 2, // Number of times to retry on failure
              "timeout_seconds": 60, // Maximum execution time allowed
              "continue_on_fail": false // If true, downstream tasks will still run even if this fails
            },
            ...
          }
        }
        '''

        # Call LLM
        llm_res = await generate_json(system_prompt, f"Break down this task: {original_task}")
        
        if "error" in llm_res:
            return {"error": llm_res["error"], "subtasks": {}}
            
        # Initialize execution state
        for key, subtask in llm_res.get("subtasks", {}).items():
            subtask["status"] = "PENDING"
            subtask["attempts"] = 0
            # Ensure defaults
            subtask["retries"] = subtask.get("retries", 1)
            subtask["timeout_seconds"] = subtask.get("timeout_seconds", 600)
            subtask["continue_on_fail"] = subtask.get("continue_on_fail", False)
            
        return llm_res

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the DAG of subtasks with retries, timeouts, and failure recovery."""
        redis = get_redis_client()
        execution_session_id = f"orchestrator_{id(self)}_{int(time.time())}"
        execution_id = plan.get("execution_id")
        
        subtasks = plan.get("subtasks", {})
        if not subtasks:
            return {"final_state": {}}
            
        for key, subtask in subtasks.items():
            if "status" not in subtask:
                subtask["status"] = "PENDING"
            if "attempts" not in subtask:
                subtask["attempts"] = 0
                
        await event_bus.connect()
        await event_bus.emit_event("workflow.events", "workflow.started", {"session_id": execution_session_id, "tasks_count": len(subtasks)})
            
        await redis.set(execution_session_id, json.dumps(subtasks))
        
        def cancel_downstream(failed_task_id: str):
            """Recursively cancel tasks that depend on a failed task."""
            for tid, t in subtasks.items():
                if t["status"] == "PENDING" and failed_task_id in t.get("dependencies", []):
                    t["status"] = "CANCELED_DUE_TO_UPSTREAM_FAILURE"
                    t["result"] = {"error": f"Canceled because upstream task {failed_task_id} failed."}
                    cancel_downstream(tid)

        async def run_subtask(task_id: str):
            task_info = subtasks[task_id]
            task_info["status"] = "RUNNING"
            await redis.set(execution_session_id, json.dumps(subtasks))
            
            agent_class = task_info.get("assigned_agent")
            agent = AgentRegistry.load_dynamically(agent_class)
            
            if execution_id:
                try:
                    from app.common.socket import sio
                    await sio.emit('log', {
                        'agent_name': agent_class,
                        'phase': 'execute',
                        'message': f"Starting {task_info['description']}..."
                    }, room=execution_id)
                except Exception:
                    pass
            
            if not agent:
                task_info["status"] = "FAILED"
                task_info["result"] = {"error": f"Agent {agent_class} not found"}
                if not task_info["continue_on_fail"]:
                    cancel_downstream(task_id)
                await redis.set(execution_session_id, json.dumps(subtasks))
                return

            max_attempts = task_info["retries"] + 1
            timeout = task_info["timeout_seconds"]
            
            # Retry Loop
            for attempt in range(1, max_attempts + 1):
                task_info["attempts"] = attempt
                try:
                    # Gather upstream results
                    upstream_results = {}
                    for dep_id in task_info.get("dependencies", []):
                        if dep_id in subtasks and "result" in subtasks[dep_id]:
                            upstream_results[dep_id] = subtasks[dep_id]["result"]
                            
                    payload = {"task": task_info["description"]}
                    if upstream_results:
                        payload["upstream_results"] = upstream_results
                    if execution_id:
                        payload["execution_id"] = execution_id
                        
                    # Execute with Timeout
                    res = await asyncio.wait_for(agent.run(payload), timeout=timeout)
                    
                    # Success check
                    task_info["result"] = res
                    if isinstance(res, dict) and "error" in res:
                        raise Exception(res["error"])
                    
                    if execution_id:
                        try:
                            from app.common.socket import sio
                            await sio.emit('log', {
                                'agent_name': agent_class,
                                'phase': 'report',
                                'message': json.dumps(res, indent=2) if isinstance(res, dict) else str(res)
                            }, room=execution_id)
                        except Exception:
                            pass
                    
                    # Advanced Coordination: Self-Correction Loop
                    if task_info.get("self_correction"):
                        from app.framework.specialists.critic_agent import CriticAgent
                        from app.framework.specialists.reflection_agent import ReflectionAgent
                        critic = CriticAgent()
                        reflector = ReflectionAgent()
                        
                        for _ in range(2): # Max 2 self-correction loops
                            critique_res = await critic.run({
                                "task": task_info["description"],
                                "agent_output": task_info["result"]
                            })
                            if not critique_res.get("is_flawed", False):
                                break # It's perfect!
                                
                            reflection_res = await reflector.run({
                                "task": task_info["description"],
                                "agent_output": task_info["result"],
                                "critique": critique_res.get("critique"),
                                "expected_schema": "Same schema as original task"
                            })
                            task_info["result"] = reflection_res
                            
                    task_info["status"] = "COMPLETED"
                    break # exit retry loop
                    
                except asyncio.TimeoutError:
                    task_info["result"] = {"error": f"Task timed out after {timeout} seconds on attempt {attempt}."}
                except Exception as e:
                    task_info["result"] = {"error": f"Execution failed on attempt {attempt}: {str(e)}"}
                    print(f"Error in task {task_id}: {str(e)}")
                    
            # Check final status after retries
            if task_info["status"] != "COMPLETED":
                task_info["status"] = "FAILED"
                await event_bus.emit_event("workflow.events", "task.failed", {"task_id": task_id, "error": task_info.get("result", {})})
                if not task_info["continue_on_fail"]:
                    cancel_downstream(task_id)
            else:
                await event_bus.emit_event("workflow.events", "task.completed", {"task_id": task_id})
            
            await redis.set(execution_session_id, json.dumps(subtasks))
        
        # Main Event Loop
        while True:
            pending_tasks = [tid for tid, t in subtasks.items() if t["status"] == "PENDING"]
            running_tasks = [tid for tid, t in subtasks.items() if t["status"] == "RUNNING"]
            
            if not pending_tasks and not running_tasks:
                break # All done, failed, or canceled
                
            ready_tasks = []
            for tid in pending_tasks:
                deps = subtasks[tid].get("dependencies", [])
                
                # Check if all dependencies are "COMPLETED" or allowed to fail
                can_run = True
                for d in deps:
                    dep_status = subtasks[d]["status"]
                    if dep_status == "COMPLETED":
                        continue
                    elif dep_status == "FAILED" and subtasks[d].get("continue_on_fail"):
                        continue
                    else:
                        can_run = False
                        break
                        
                if can_run:
                    ready_tasks.append(tid)
            
            if not ready_tasks and not running_tasks:
                break # Deadlock
                
            if ready_tasks:
                await asyncio.gather(*(run_subtask(tid) for tid in ready_tasks))
            else:
                await asyncio.sleep(0.5)

        # Determine global status
        any_failed = any(t["status"] == "FAILED" for t in subtasks.values())
        any_success = any(t["status"] == "COMPLETED" for t in subtasks.values())
        
        if any_failed and any_success:
            final_status = "PARTIAL_SUCCESS"
        elif any_failed:
            final_status = "FAILED"
        else:
            final_status = "COMPLETED"

        # Log to Database History
        try:
            from database import AsyncSessionLocal
            from app.workflow.service import record_workflow_execution
                
            async with AsyncSessionLocal() as db:
                await record_workflow_execution(
                    db=db,
                    session_id=execution_session_id,
                    original_task=plan.get("original_task", "Unknown"),
                    final_status=final_status,
                    dag_state=subtasks
                )
        except Exception as e:
            print(f"Error recording workflow execution: {e}")

        # Advanced Coordination: Meta-Learning
        if plan.get("meta_learning", True):
            try:
                from app.framework.specialists.learning_agent import LearningAgent
                learner = LearningAgent()
                await learner.run({"workflow_state": subtasks})
            except Exception as e:
                print(f"LearningAgent failed to extract lessons: {e}")

        await event_bus.emit_event("workflow.events", "workflow.finished", {"session_id": execution_session_id, "status": final_status})
        await event_bus.disconnect()

        return {"final_state": subtasks, "session_id": execution_session_id}

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Valid as long as there is a final state."""
        return "final_state" in result

    async def report(self, result: Dict[str, Any]) -> str:
        subtasks = result.get("final_state", {})
        session_id = result.get("session_id", "unknown")
        
        report_lines = [f"Workflow Engine Report (Session: {session_id}):"]
        for tid, t in subtasks.items():
            status_symbol = "[OK]" if t['status'] == 'COMPLETED' else "[FAIL]" if t['status'] == 'FAILED' else "[SKIP]"
            report_lines.append(f"{status_symbol} [{t.get('status')}] {t.get('description')} (Attempts: {t.get('attempts')})")
        return "\n".join(report_lines)
