import logging
import uuid
import asyncio
# pyrefly: ignore [missing-import]
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.future import select

from database import AsyncSessionLocal
from app.workflow.models import Workflow
from app.execution import service as exec_service
from app.execution.schemas import ExecutionCreate
from app.execution import worker

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

def log_to_file(msg):
    with open('scheduler_debug.log', 'a') as f:
        f.write(msg + '\n')

async def run_scheduled_workflow(workflow_id: uuid.UUID):
    log_to_file(f"Triggering scheduled workflow {workflow_id}")
    logger.info(f"Triggering scheduled workflow {workflow_id}")
    try:
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
            workflow = result.scalars().first()
            
            if not workflow or not workflow.is_scheduled:
                logger.warning(f"Workflow {workflow_id} not found or no longer scheduled.")
                return

            workflow_name = workflow.name

            # Resolve the project owner's login email automatically
            owner_email = None
            try:
                from app.auth.models import Project, User
                proj_res = await db.execute(
                    select(Project).where(Project.id == workflow.project_id)
                )
                project = proj_res.scalars().first()
                if project:
                    user_res = await db.execute(
                        select(User).where(User.id == project.owner_id)
                    )
                    user = user_res.scalars().first()
                    if user:
                        owner_email = user.email
                        log_to_file(f"Will email results to project owner: {owner_email}")
            except Exception as e:
                log_to_file(f"Could not resolve owner email: {e}")

            # Create execution
            execution_in = ExecutionCreate(
                workflow_id=workflow_id,
                input_data={}
            )
            execution = await exec_service.create_execution(db, execution_in)
            execution_id = execution.id
            
            # Run the workflow and wait for completion
            log_to_file(f"Creating task for execution {execution_id}")
            await worker.run_workflow_execution(execution_id)

            # After execution completes, email the owner
            if owner_email:
                try:
                    async with AsyncSessionLocal() as db2:
                        from app.execution.models import Execution
                        exec_res = await db2.execute(
                            select(Execution).where(Execution.id == execution_id)
                        )
                        finished = exec_res.scalars().first()
                        if finished and finished.result:
                            result_data = finished.result if isinstance(finished.result, dict) else {}
                            
                            # Collect any PDF paths from the result
                            pdf_paths = []
                            def find_pdfs(obj):
                                if isinstance(obj, dict):
                                    if "pdf_path" in obj and obj["pdf_path"]:
                                        pdf_paths.append(obj["pdf_path"])
                                    for v in obj.values():
                                        find_pdfs(v)
                                elif isinstance(obj, list):
                                    for item in obj:
                                        find_pdfs(item)
                            find_pdfs(result_data)

                            from app.workflow.email_service import send_workflow_completion_email
                            await send_workflow_completion_email(
                                to_email=owner_email,
                                workflow_name=workflow_name,
                                execution_result=result_data,
                                pdf_paths=pdf_paths
                            )
                except Exception as email_err:
                    log_to_file(f"Email send failed: {email_err}")
                    logger.error(f"Email notification failed: {email_err}")

    except Exception as e:
        import traceback
        log_to_file(f"Error in run_scheduled_workflow: {traceback.format_exc()}")



def schedule_workflow_job(workflow_id: uuid.UUID, cron_str: str):
    job_id = f"workflow_{workflow_id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
        
    if not cron_str:
        return
        
    try:
        trigger = CronTrigger.from_crontab(cron_str)
        scheduler.add_job(
            run_scheduled_workflow,
            trigger=trigger,
            args=[workflow_id],
            id=job_id,
            replace_existing=True
        )
        log_to_file(f"Scheduled workflow {workflow_id} with cron {cron_str}")
        logger.info(f"Scheduled workflow {workflow_id} with cron {cron_str}")
    except Exception as e:
        import traceback
        log_to_file(f"Failed to schedule workflow {workflow_id}: {traceback.format_exc()}")
        logger.error(f"Failed to schedule workflow {workflow_id}: {e}")

def remove_workflow_job(workflow_id: uuid.UUID):
    job_id = f"workflow_{workflow_id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
        logger.info(f"Removed scheduled job for workflow {workflow_id}")

async def init_scheduler():
    log_to_file("init_scheduler called")
    scheduler.start()
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Workflow).where(Workflow.is_scheduled == True))
        workflows = result.scalars().all()
        log_to_file(f"Found {len(workflows)} scheduled workflows")
        for w in workflows:
            if w.cron_schedule:
                schedule_workflow_job(w.id, w.cron_schedule)
