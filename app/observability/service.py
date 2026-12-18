from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, or_
from datetime import datetime
from uuid import UUID

from app.execution.models import Execution, Task, AgentExecutionLog
from app.observability import schemas

async def get_metrics(db: AsyncSession) -> schemas.MetricsResponse:
    # Get total executions and executions by status
    executions_query = await db.execute(select(Execution.status, func.count(Execution.id)).group_by(Execution.status))
    status_counts = {row[0]: row[1] for row in executions_query.all()}
    
    total_executions = sum(status_counts.values())
    total_errors = status_counts.get("FAILED", 0)
    
    # Calculate success rate
    success_rate = 0.0
    if total_executions > 0:
        success_rate = (status_counts.get("COMPLETED", 0) / total_executions) * 100
        
    # Calculate avg execution time for completed ones
    time_query = await db.execute(
        select(func.avg(func.extract('epoch', Execution.completed_at) - func.extract('epoch', Execution.started_at)))
        .where(Execution.status == 'COMPLETED', Execution.started_at.isnot(None), Execution.completed_at.isnot(None))
    )
    avg_time = time_query.scalar()

    return schemas.MetricsResponse(
        total_executions=total_executions,
        success_rate=success_rate,
        total_errors=total_errors,
        executions_by_status=status_counts,
        avg_execution_time_seconds=float(avg_time) if avg_time else None
    )

async def get_logs(
    db: AsyncSession,
    page: int = 1,
    size: int = 50,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    agent_id: Optional[UUID] = None,
    workflow_id: Optional[UUID] = None,
    status: Optional[str] = None
) -> schemas.PaginatedLogsResponse:
    logs: List[schemas.LogEntry] = []
    
    # 1. Fetch Executions (Workflow logs)
    if not agent_id: # Executions don't have agent_id directly
        exec_stmt = select(Execution)
        if date_from: exec_stmt = exec_stmt.where(Execution.created_at >= date_from)
        if date_to: exec_stmt = exec_stmt.where(Execution.created_at <= date_to)
        if workflow_id: exec_stmt = exec_stmt.where(Execution.workflow_id == workflow_id)
        if status: exec_stmt = exec_stmt.where(Execution.status == status)
        
        exec_stmt = exec_stmt.order_by(desc(Execution.created_at)).limit(size * page)
        executions = (await db.execute(exec_stmt)).scalars().all()
        
        for e in executions:
            msg = f"Workflow Execution {e.status}"
            logs.append(schemas.LogEntry(
                id=e.id,
                log_type="execution",
                workflow_id=e.workflow_id,
                status=e.status,
                message=msg,
                created_at=e.created_at,
                metadata={"result": e.result} if e.result else None
            ))

    # 2. Fetch Tasks (Agent tasks)
    task_stmt = select(Task)
    if date_from: task_stmt = task_stmt.where(Task.created_at >= date_from)
    if date_to: task_stmt = task_stmt.where(Task.created_at <= date_to)
    if agent_id: task_stmt = task_stmt.where(Task.agent_id == agent_id)
    if status: task_stmt = task_stmt.where(Task.status == status)
    
    task_stmt = task_stmt.order_by(desc(Task.created_at)).limit(size * page)
    tasks = (await db.execute(task_stmt)).scalars().all()
    
    for t in tasks:
        logs.append(schemas.LogEntry(
            id=t.id,
            log_type="task",
            agent_id=t.agent_id,
            task_id=t.id,
            status=t.status,
            message=f"Agent Task {t.status}",
            created_at=t.created_at,
            metadata={"input": t.input_data, "output": t.output_data}
        ))

    # 3. Fetch Agent Execution Logs (detailed steps)
    if not status or status == 'FAILED': # agent logs don't have direct status, map to errors if requested
        agent_log_stmt = select(AgentExecutionLog)
        if date_from: agent_log_stmt = agent_log_stmt.where(AgentExecutionLog.created_at >= date_from)
        if date_to: agent_log_stmt = agent_log_stmt.where(AgentExecutionLog.created_at <= date_to)
        
        # If agent_id or workflow_id provided, we'd need a join with Task. Doing a basic filter here.
        if agent_id or workflow_id:
            agent_log_stmt = agent_log_stmt.join(Task)
            if agent_id:
                agent_log_stmt = agent_log_stmt.where(Task.agent_id == agent_id)
            if workflow_id:
                agent_log_stmt = agent_log_stmt.join(Execution).where(Execution.workflow_id == workflow_id)
                
        agent_log_stmt = agent_log_stmt.order_by(desc(AgentExecutionLog.created_at)).limit(size * page)
        agent_logs = (await db.execute(agent_log_stmt)).scalars().all()
        
        for al in agent_logs:
            # simple heuristic for error status in logs
            log_status = "FAILED" if "error" in (al.log_message or "").lower() or "exception" in (al.log_message or "").lower() else "INFO"
            if status and status != log_status:
                continue
                
            logs.append(schemas.LogEntry(
                id=al.id,
                log_type="agent",
                task_id=al.task_id,
                status=log_status,
                message=al.log_message or f"Phase: {al.phase}",
                created_at=al.created_at,
                metadata={"agent_name": al.agent_name, "phase": al.phase}
            ))

    # Sort all merged logs by created_at desc
    logs.sort(key=lambda x: x.created_at, reverse=True)
    
    # Paginate
    total_found = len(logs)
    start_idx = (page - 1) * size
    end_idx = start_idx + size
    paginated_logs = logs[start_idx:end_idx]
    
    return schemas.PaginatedLogsResponse(
        total=total_found, # Approximate total based on limit
        items=paginated_logs,
        page=page,
        size=size
    )

async def get_token_analytics(db: AsyncSession) -> schemas.TokenAnalyticsResponse:
    """Aggregate token/cost/latency data from agent_execution_logs.token_metrics."""
    from sqlalchemy import text
    
    result = await db.execute(
        select(AgentExecutionLog)
        .where(AgentExecutionLog.phase == 'metrics')
        .where(AgentExecutionLog.token_metrics.isnot(None))
        .order_by(AgentExecutionLog.created_at.asc())
    )
    logs = result.scalars().all()
    
    total_tokens = 0
    total_prompt = 0
    total_completion = 0
    total_cost = 0.0
    by_agent: Dict[str, Any] = {}
    by_model: Dict[str, Any] = {}
    daily: Dict[str, Any] = {}
    
    for log in logs:
        m = log.token_metrics or {}
        pt = m.get("prompt_tokens", 0)
        ct = m.get("completion_tokens", 0)
        tt = m.get("total_tokens", 0)
        cost = m.get("estimated_cost_usd", 0.0)
        lat = m.get("latency_ms", 0)
        model = m.get("model_used", "unknown")
        agent = log.agent_name
        day = log.created_at.strftime("%Y-%m-%d") if log.created_at else "unknown"
        
        total_tokens += tt
        total_prompt += pt
        total_completion += ct
        total_cost += cost
        
        # By agent
        if agent not in by_agent:
            by_agent[agent] = {"total_tokens": 0, "prompt_tokens": 0, "completion_tokens": 0, "latency_ms": 0, "estimated_cost_usd": 0.0, "model_used": model, "execution_count": 0}
        by_agent[agent]["total_tokens"] += tt
        by_agent[agent]["prompt_tokens"] += pt
        by_agent[agent]["completion_tokens"] += ct
        by_agent[agent]["latency_ms"] += lat
        by_agent[agent]["estimated_cost_usd"] += cost
        by_agent[agent]["execution_count"] += 1
        
        # By model
        if model not in by_model:
            by_model[model] = {"total_tokens": 0, "total_cost_usd": 0.0, "call_count": 0}
        by_model[model]["total_tokens"] += tt
        by_model[model]["total_cost_usd"] += cost
        by_model[model]["call_count"] += 1
        
        # Daily
        if day not in daily:
            daily[day] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "estimated_cost_usd": 0.0}
        daily[day]["prompt_tokens"] += pt
        daily[day]["completion_tokens"] += ct
        daily[day]["total_tokens"] += tt
        daily[day]["estimated_cost_usd"] += cost
    
    by_agent_list = [
        schemas.NodeTokenMetrics(
            agent_name=k,
            total_tokens=v["total_tokens"],
            prompt_tokens=v["prompt_tokens"],
            completion_tokens=v["completion_tokens"],
            latency_ms=v["latency_ms"],
            estimated_cost_usd=round(v["estimated_cost_usd"], 6),
            model_used=v["model_used"],
            execution_count=v["execution_count"]
        )
        for k, v in sorted(by_agent.items(), key=lambda x: x[1]["total_tokens"], reverse=True)
    ]
    
    daily_list = [
        schemas.DailyTokenUsage(
            date=day,
            prompt_tokens=v["prompt_tokens"],
            completion_tokens=v["completion_tokens"],
            total_tokens=v["total_tokens"],
            estimated_cost_usd=round(v["estimated_cost_usd"], 6)
        )
        for day, v in sorted(daily.items())
    ]
    
    return schemas.TokenAnalyticsResponse(
        total_tokens=total_tokens,
        total_prompt_tokens=total_prompt,
        total_completion_tokens=total_completion,
        total_cost_usd=round(total_cost, 6),
        by_agent=by_agent_list,
        by_model=by_model,
        daily_usage=daily_list
    )
