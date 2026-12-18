import uuid
import json
from typing import List, Optional
from fastapi import APIRouter, Depends, status, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database import get_db
from app.agent import schemas, service
from app.agent.models import DebateHistory
from app.auth.models import User
from app.common.dependencies import get_current_user

router = APIRouter(prefix="/agents", tags=["Agents"])

@router.post("", response_model=schemas.AgentResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=schemas.AgentResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_agent(agent_in: schemas.AgentCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Note: In a real app, you should check if current_user has access to agent_in.project_id
    return await service.create_agent(db, agent_in)

@router.get("/project/{project_id}", response_model=List[schemas.AgentResponse])
async def list_project_agents(project_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_project_agents(db, project_id)

@router.get("/{agent_id}", response_model=schemas.AgentResponse)
async def get_agent(agent_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.get_agent(db, agent_id)

@router.put("/{agent_id}", response_model=schemas.AgentResponse)
async def update_agent(agent_id: uuid.UUID, agent_in: schemas.AgentUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await service.update_agent(db, agent_id, agent_in)

@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(agent_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    await service.delete_agent(db, agent_id)
    return None

@router.post("/chat/direct", response_model=schemas.ChatResponse)
async def direct_chat(chat_in: schemas.DirectChatRequest, current_user: User = Depends(get_current_user)):
    from app.framework.llm import generate_text
    # RAG Injection
    try:
        from app.memory.core import MemoryManager
        memory = MemoryManager()
        rag_results = await memory.retrieve(chat_in.message, memory_type="long", n_results=3)
        if rag_results and rag_results.get("documents") and len(rag_results["documents"]) > 0 and rag_results["documents"][0]:
            rag_context = "\n\n[RECALLED LONG-TERM MEMORY]\n"
            for idx, doc in enumerate(rag_results["documents"][0]):
                rag_context += f"- {doc}\n"
            chat_in.system_prompt += rag_context
    except Exception:
        pass

    response_text = await generate_text(system_prompt=chat_in.system_prompt, user_prompt=chat_in.message)
    return schemas.ChatResponse(response=response_text)

@router.post("/{agent_id}/chat", response_model=schemas.ChatResponse)
async def chat_with_agent(agent_id: uuid.UUID, chat_in: schemas.ChatRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    response_text = await service.chat_with_agent(db, agent_id, chat_in.message)
    return schemas.ChatResponse(response=response_text)

@router.post("/chat/file", response_model=schemas.ChatResponse)
async def chat_with_file(
    message: str = Form(...),
    agent_id: str = Form(...),
    history: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    import io
    import pandas as pd
    from pypdf import PdfReader
    from app.framework.llm import generate_text
    
    system_prompt = "You are a helpful AI assistant."
    agent_name = "Agent"
    
    system_agents_prompts = {
        'sys-orchestrator': 'You are the orchestrator. You plan out massive workflows based on the user request. Break tasks down into steps.',
        'sys-product-manager': 'You are a Product Manager. You define project scope, goals, and user stories clearly.',
        'sys-research': 'You are a Research Agent. Find facts, analyze data, and summarize your findings clearly.',
        'sys-analyst': 'You are an Analyst Agent. You analyze data, discover insights, and generate KPIs and metrics.',
        'sys-coder': 'You are a Coder Agent. Write highly optimized, well-documented code. ALWAYS provide the filename in the markdown code block header like this: ```python filename="app.py"```',
        'sys-security': 'You are a Security Agent. You audit code and infrastructure for vulnerabilities and ensure strict security protocols.',
        'sys-qa': 'You are a QA Agent. You write test cases, perform quality assurance, and ensure the product is bug-free.',
        'sys-devops': 'You are a DevOps Agent. You design CI/CD pipelines and manage cloud infrastructure deployments.',
        'sys-ui': 'You are a UI Agent. You design beautiful, accessible, and responsive user interfaces. ALWAYS provide the filename in the markdown code block header like this: ```css filename="styles.css"```',
        'sys-marketing': 'You are a Marketing Agent. You develop go-to-market strategies and craft compelling promotional copy.',
        'sys-writer': 'You are a Writer Agent. Draft high-quality, engaging content.',
        'sys-aggregator': 'You are an Aggregator Agent. You compile outputs from multiple sources into a single, cohesive final report.',
        'sys-web-surfer': 'You are a Web Surfer Agent. You navigate the internet, bypass simple blocks, and scrape content using Playwright headless browsers.'
    }
    
    if agent_id in system_agents_prompts:
        system_prompt = system_agents_prompts[agent_id]
        agent_name = agent_id.replace("sys-", "").replace("-", " ").title()
    else:
        try:
            from uuid import UUID
            agent_uuid = UUID(agent_id)
            db_agent = await service.get_agent(db, agent_uuid)
            if db_agent:
                system_prompt = db_agent.system_prompt
                agent_name = db_agent.name
        except Exception:
            pass

    file_context = ""
    image_urls = None
    if file:
        filename = file.filename.lower()
        content = await file.read()
        
        if filename.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
            import base64
            b64_content = base64.b64encode(content).decode("utf-8")
            mime_type = "image/jpeg"
            if filename.endswith(".png"): mime_type = "image/png"
            elif filename.endswith(".gif"): mime_type = "image/gif"
            elif filename.endswith(".webp"): mime_type = "image/webp"
            
            image_urls = [f"data:{mime_type};base64,{b64_content}"]
            file_context = f"\n\n[USER UPLOADED IMAGE: {file.filename}]"
        elif filename.endswith(".csv"):
            try:
                df = pd.read_csv(io.BytesIO(content))
                buffer = io.StringIO()
                df.info(buf=buffer)
                info_str = buffer.getvalue()
                
                head_str = df.head(15).to_csv(index=False)
                desc_str = df.describe(include='all').to_string()
                
                file_context = f"\n\n[USER UPLOADED CSV FILE: {file.filename}]\n"
                file_context += f"CSV Shape: {df.shape}\n"
                file_context += f"CSV Info Summary:\n{info_str}\n"
                file_context += f"CSV Stats:\n{desc_str}\n"
                file_context += f"First 15 Rows of Data:\n{head_str}\n"
            except Exception as e:
                file_context = f"\n\n[Error reading CSV file {file.filename}: {e}]"
                
        elif filename.endswith(".pdf"):
            try:
                reader = PdfReader(io.BytesIO(content))
                pdf_text = ""
                max_pages = min(len(reader.pages), 10)
                for i in range(max_pages):
                    page_text = reader.pages[i].extract_text()
                    if page_text:
                        pdf_text += f"--- PAGE {i+1} ---\n{page_text}\n"
                
                file_context = f"\n\n[USER UPLOADED PDF FILE: {file.filename}]\n"
                file_context += f"Total Pages in PDF: {len(reader.pages)}\n"
                file_context += f"Extracted Text Content:\n{pdf_text[:12000]}\n"
            except Exception as e:
                file_context = f"\n\n[Error reading PDF file {file.filename}: {e}]"
        else:
            try:
                text_content = content.decode("utf-8", errors="ignore")
                file_context = f"\n\n[USER UPLOADED FILE: {file.filename}]\n"
                file_context += f"Text Content:\n{text_content[:12000]}\n"
            except Exception as e:
                file_context = f"\n\n[Error reading file {file.filename}: {e}]"
                
    # RAG Injection
    try:
        from app.memory.core import MemoryManager
        memory = MemoryManager()
        # Query ChromaDB for relevant facts based on the user's message
        rag_results = await memory.retrieve(message, memory_type="long", n_results=3)
        rag_context = ""
        if rag_results and rag_results.get("documents") and len(rag_results["documents"]) > 0 and rag_results["documents"][0]:
            rag_context = "\n\n[RECALLED LONG-TERM MEMORY]\n"
            for idx, doc in enumerate(rag_results["documents"][0]):
                rag_context += f"- {doc}\n"
            
            system_prompt += rag_context
    except Exception as e:
        # If RAG fails (e.g. empty DB), proceed normally
        pass
        
    history_context = ""
    if history:
        try:
            import json
            history_list = json.loads(history)
            if history_list and len(history_list) > 0:
                # Omit the very last message if it matches the current request to avoid duplication, though usually it's just history
                history_text = "\n".join([f"{msg.get('role', 'unknown').upper()}: {msg.get('content', '')}" for msg in history_list])
                history_context = f"\n\n--- PREVIOUS CONVERSATION CONTEXT ---\n{history_text}\n--- END CONTEXT ---\n\n"
        except Exception:
            pass

    full_user_prompt = f"{history_context}Current Request: {message}{file_context}"
    response_text = await generate_text(system_prompt=system_prompt, user_prompt=full_user_prompt, image_urls=image_urls)
    return schemas.ChatResponse(response=response_text)

@router.post("/debates/save", response_model=schemas.DebateHistoryResponse)
async def save_debate(debate_in: schemas.DebateSaveRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_debate = DebateHistory(
        user_id=current_user.id,
        topic=debate_in.topic,
        agent_ids=debate_in.agent_ids,
        transcript=[turn.model_dump() for turn in debate_in.transcript]
    )
    db.add(new_debate)
    await db.commit()
    await db.refresh(new_debate)
    return new_debate

@router.get("/debates/history", response_model=List[schemas.DebateHistoryResponse])
async def list_debates(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(DebateHistory).where(DebateHistory.user_id == current_user.id).order_by(DebateHistory.created_at.desc()))
    return result.scalars().all()

@router.post("/debate")
async def start_debate(debate_in: schemas.DebateRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    from app.framework.llm import generate_text_stream
    from uuid import UUID
    
    system_agents_prompts = {
        'sys-orchestrator': 'You are the Orchestrator. You plan out workflows and delegate.',
        'sys-product-manager': 'You are a Product Manager. Define scope, goals, and user stories.',
        'sys-research': 'You are a Research Agent. Base all arguments on verifiable data.',
        'sys-coder': 'You are a Coder Agent. Focus on technical implementation, algorithms, and code structure.',
        'sys-security': 'You are a Security Agent. Critique the security implications of any proposal.',
        'sys-qa': 'You are a QA Agent. Find edge cases and potential bugs.',
        'sys-ui': 'You are a UI Designer. Focus on user experience, accessibility, and aesthetics.',
        'sys-software-architect': 'You are a Software Architect. Focus on system design, scalability, and infrastructure.',
        'sys-web-surfer': 'You are a Web Surfer Agent. Focus on providing real-time information from the web.',
        'sys-analyst': 'You are a Data Analyst. Focus on metrics, data points, and statistical significance.',
        'sys-devops': 'You are a DevOps Agent. Focus on deployment, CI/CD, and site reliability.'
    }
    
    # Resolve agents
    participants = []
    for aid in debate_in.agent_ids:
        if aid in system_agents_prompts:
            name = aid.replace("sys-", "").replace("-", " ").title()
            participants.append({"id": aid, "name": name, "prompt": system_agents_prompts[aid]})
        else:
            try:
                db_agent = await service.get_agent(db, UUID(aid))
                if db_agent:
                    participants.append({"id": aid, "name": db_agent.name, "prompt": db_agent.system_prompt})
            except Exception as e:
                import traceback
                print(f"Error loading custom agent {aid}: {e}")
                traceback.print_exc()
                
    async def debate_generator():
        if not participants:
            yield f"event: done\ndata: {{}}\n\n"
            return
            
        conversation_history = f"Topic to debate: {debate_in.topic}\n\n"
        
        try:
            # Run the debate loop
            turns = min(debate_in.max_turns, 10)
            for i in range(turns):
                current_agent = participants[i % len(participants)]
                
                # Signal the start of an agent's turn
                yield f"event: agent_start\ndata: {json.dumps({'agent_name': current_agent['name']})}\n\n"
                
                system_prompt = f"{current_agent['prompt']}\n\nYou are participating in a debate with other experts. Keep your response concise (under 150 words). Address the topic and the previous speakers' points. Format your response clearly."
                
                # Add context from the transcript
                user_prompt = f"Current Conversation History:\n{conversation_history}\n\nIt is now your turn to speak. What is your input?"
                
                response_text = ""
                async for chunk in generate_text_stream(system_prompt=system_prompt, user_prompt=user_prompt):
                    response_text += chunk
                    yield f"event: chunk\ndata: {json.dumps({'text': chunk})}\n\n"
                
                conversation_history += f"**{current_agent['name']}**: {response_text}\n\n"
                
                # Signal the end of an agent's turn
                yield f"event: agent_end\ndata: {json.dumps({'agent_name': current_agent['name']})}\n\n"
                
            yield "event: done\ndata: {}\n\n"
        except Exception as e:
            import traceback
            err_msg = traceback.format_exc()
            yield f"event: error\ndata: {json.dumps({'error': str(e), 'trace': err_msg})}\n\n"
            
    return StreamingResponse(
        debate_generator(), 
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
