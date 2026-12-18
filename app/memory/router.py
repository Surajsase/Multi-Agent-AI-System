from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.auth.models import User
from app.common.dependencies import get_current_user
from app.memory.core import MemoryManager, ConversationTracker

router = APIRouter(prefix="/memory", tags=["Memory Layer"])

def get_memory_manager():
    return MemoryManager()

@router.post("/save")
async def save_memory(
    key: str,
    data: Dict[str, Any],
    memory_type: str = "short",
    memory: MemoryManager = Depends(get_memory_manager),
    current_user: User = Depends(get_current_user)
):
    """Save data to short-term (Redis) or long-term (ChromaDB) memory."""
    try:
        await memory.save(key, data, memory_type)
        return {"status": "success", "message": f"Saved to {memory_type} memory"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/update")
async def update_memory(
    key: str,
    data: Dict[str, Any],
    memory_type: str = "short",
    memory: MemoryManager = Depends(get_memory_manager),
    current_user: User = Depends(get_current_user)
):
    try:
        await memory.update(key, data, memory_type)
        return {"status": "success", "message": f"Updated in {memory_type} memory"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/list")
async def list_memory(
    memory_type: str = "short",
    memory: MemoryManager = Depends(get_memory_manager),
    current_user: User = Depends(get_current_user)
):
    try:
        res = await memory.list_all(memory_type)
        return {"results": res}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/retrieve")
async def retrieve_memory(
    query_or_key: str,
    memory_type: str = "short",
    n_results: int = 5,
    memory: MemoryManager = Depends(get_memory_manager),
    current_user: User = Depends(get_current_user)
):
    """Retrieve by key (short-term) or semantic search (long-term)."""
    try:
        res = await memory.retrieve(query_or_key, memory_type, n_results)
        return {"results": res}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/delete")
async def delete_memory(
    key: str,
    memory_type: str = "short",
    memory: MemoryManager = Depends(get_memory_manager),
    current_user: User = Depends(get_current_user)
):
    try:
        await memory.delete(key, memory_type)
        return {"status": "success", "message": "Memory deleted"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/chat/{session_id}")
async def add_chat_message(
    session_id: str,
    role: str,
    content: str,
    current_user: User = Depends(get_current_user)
):
    """Add a message to the conversation history of a specific session."""
    tracker = ConversationTracker(session_id)
    await tracker.add_message(role, content)
    return {"status": "success"}

@router.get("/chat/{session_id}")
async def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    """Retrieve full conversation history from short-term memory."""
    tracker = ConversationTracker(session_id)
    history = await tracker.get_history()
    return {"history": history}

@router.post("/upload")
async def upload_knowledge(
    file: UploadFile = File(...),
    memory: MemoryManager = Depends(get_memory_manager),
    current_user: User = Depends(get_current_user)
):
    """Upload a file, chunk it, and save it to Long-Term Memory (ChromaDB)."""
    import io
    import textwrap
    
    filename = file.filename.lower()
    content = await file.read()
    
    extracted_text = ""
    
    try:
        if filename.endswith(".pdf"):
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(content))
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    extracted_text += f"\n--- Page {i+1} ---\n{page_text}"
        elif filename.endswith(".csv"):
            import pandas as pd
            df = pd.read_csv(io.BytesIO(content))
            extracted_text = df.to_string()
        else:
            extracted_text = content.decode("utf-8", errors="ignore")
            
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from file.")
            
        # Chunking strategy: 1500 chars with 200 overlap
        chunk_size = 1500
        overlap = 200
        chunks = []
        
        start = 0
        text_len = len(extracted_text)
        while start < text_len:
            end = start + chunk_size
            chunk = extracted_text[start:end]
            chunks.append(chunk)
            start += chunk_size - overlap
            
        # Save chunks to memory
        saved_count = 0
        import time
        base_id = f"file_{int(time.time())}_{filename}"
        
        for i, chunk in enumerate(chunks):
            chunk_metadata = {
                "source_key": f"{base_id}_chunk_{i}",
                "filename": filename,
                "chunk_index": i,
                "total_chunks": len(chunks)
            }
            await memory.save(
                key=chunk_metadata["source_key"], 
                data={"content": chunk, "metadata": chunk_metadata}, 
                memory_type="long"
            )
            saved_count += 1
            
        return {"status": "success", "message": f"Successfully ingested {saved_count} chunks from {filename} into Long-Term Memory."}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
