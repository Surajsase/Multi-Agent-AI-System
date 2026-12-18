import asyncio
import json
from app.framework.specialists.orchestrator_agent import OrchestratorAgent
from app.framework.specialists.strategy_agent import StrategyAgent

async def run_autonomous_factory():
    print("==================================================")
    print(">>> LAUNCHING AUTONOMOUS SAAS FACTORY V2 <<<")
    print("==================================================\n")
    
    raw_task = "Build a scalable microservices architecture for an E-Commerce platform using Python and FastAPI."
    
    print("[StrategyAgent] Booting up to retrieve historical lessons...")
    strategy = StrategyAgent()
    strategy_result = await strategy.run({"task": raw_task})
    
    optimized_task = strategy_result.get("optimized_task", raw_task)
    lessons = strategy_result.get("applied_lessons", [])
    
    if lessons:
        print("\n[StrategyAgent] Applied the following historical lessons:")
        for l in lessons:
            print(f"  - {l}")
    else:
        print("\n[StrategyAgent] No historical lessons found in memory. Proceeding with raw task.")
        
    print(f"\n[Optimized Task]: {optimized_task}\n")
    
    print("OrchestratorAgent is generating the massive end-to-end workflow DAG...")
    orchestrator = OrchestratorAgent()
    saas_dag = await orchestrator.plan({"task": f"Create an entire SaaS startup end-to-end: {optimized_task}"})
    
    if "error" in saas_dag:
        print(f"Failed to generate plan: {saas_dag['error']}")
        return
        
    saas_dag["original_task"] = optimized_task
    saas_dag["meta_learning"] = True
    
    print(f"Generated DAG with {len(saas_dag.get('subtasks', {}))} subtasks.")
    
    print("Initiating Execution Loop with Advanced Coordination (Critic/Reflection)...\n")
    result = await orchestrator.execute(saas_dag)
    
    print("\n==================================================")
    print(">>> EXECUTION COMPLETE <<<")
    print("==================================================\n")
    
    report = await orchestrator.report(result)
    print(report)

if __name__ == "__main__":
    # Workaround for Windows asyncio Event Loop Policy
    import sys
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    asyncio.run(run_autonomous_factory())
