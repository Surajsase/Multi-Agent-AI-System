import json
import uuid
import chromadb
from typing import Dict, Any, List, Optional
from redis_client import get_redis_client

class MemoryManager:
    """
    Unified memory layer abstracting short-term (Redis) and long-term (ChromaDB) storage.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MemoryManager, cls).__new__(cls)
            cls._instance._init_connections()
        return cls._instance

    def _init_connections(self):
        # Initialize long-term memory (ChromaDB)
        # Using PersistentClient so vectors survive restarts
        self.chroma_client = chromadb.PersistentClient(
            path="./chroma_data",
            settings=chromadb.Settings(anonymized_telemetry=False)
        )
        # Default collection for agent knowledge and logs
        self.collection = self.chroma_client.get_or_create_collection(name="agent_memory")

    async def save(self, key: str, data: Dict[str, Any], memory_type: str = "short") -> bool:
        """Save data to the specified memory layer."""
        if memory_type == "short":
            redis = get_redis_client()
            await redis.set(key, json.dumps(data))
            return True
        elif memory_type == "long":
            # ChromaDB requires string documents for embedding
            text_content = data.get("content", json.dumps(data))
            metadata = data.get("metadata", {"source_key": key})
            
            # Using uuid as vector ID
            doc_id = str(uuid.uuid4())
            self.collection.add(
                documents=[text_content],
                metadatas=[metadata],
                ids=[doc_id]
            )
            return True
        else:
            raise ValueError(f"Unknown memory_type: {memory_type}")

    async def retrieve(self, query_or_key: str, memory_type: str = "short", n_results: int = 5) -> Any:
        """Retrieve exact key from Redis, or semantic search from ChromaDB."""
        if memory_type == "short":
            redis = get_redis_client()
            res = await redis.get(query_or_key)
            return json.loads(res) if res else None
        elif memory_type == "long":
            results = self.collection.query(
                query_texts=[query_or_key],
                n_results=n_results
            )
            return results
        else:
            raise ValueError(f"Unknown memory_type: {memory_type}")

    async def list_all(self, memory_type: str = "short") -> List[Dict[str, Any]]:
        """List all entries from the specified memory layer."""
        if memory_type == "short":
            redis = get_redis_client()
            keys = await redis.keys('*')
            results = []
            for k in keys:
                # keys might be bytes depending on redis client config
                key_str = k.decode('utf-8') if isinstance(k, bytes) else k
                val = await redis.get(key_str)
                results.append({
                    "id": key_str,
                    "content": json.loads(val) if val else None
                })
            return results
        elif memory_type == "long":
            res = self.collection.get()
            results = []
            for i in range(len(res['ids'])):
                results.append({
                    "id": res['ids'][i],
                    "content": res['documents'][i],
                    "metadata": res['metadatas'][i] if res['metadatas'] else {}
                })
            return results
        else:
            raise ValueError(f"Unknown memory_type: {memory_type}")

    async def update(self, key: str, data: Dict[str, Any], memory_type: str = "short") -> bool:
        """Update existing memory."""
        if memory_type == "short":
            return await self.save(key, data, memory_type="short")
        elif memory_type == "long":
            # For ChromaDB, use the id to update
            text_content = data.get("content", json.dumps(data))
            metadata = data.get("metadata", {"source_key": key})
            self.collection.update(
                ids=[key],
                documents=[text_content],
                metadatas=[metadata]
            )
            return True
        else:
            raise ValueError(f"Unknown memory_type: {memory_type}")

    async def delete(self, key: str, memory_type: str = "short") -> bool:
        """Delete memory."""
        if memory_type == "short":
            redis = get_redis_client()
            await redis.delete(key)
            return True
        elif memory_type == "long":
            # ChromaDB allows delete by metadata filter
            self.collection.delete(where={"source_key": key})
            return True

class ConversationTracker:
    """
    Utility class to manage conversation history utilizing the MemoryManager.
    """
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.memory = MemoryManager()
        self.redis_key = f"chat_history:{self.session_id}"

    async def add_message(self, role: str, content: str):
        # Fetch current history from short-term
        history = await self.memory.retrieve(self.redis_key, memory_type="short") or []
        history.append({"role": role, "content": content})
        await self.memory.save(self.redis_key, history, memory_type="short")
        
        # Optionally, periodically flush to long term or index important messages
        await self.memory.save(
            key=f"{self.session_id}_msg_{len(history)}", 
            data={"content": content, "metadata": {"role": role, "session_id": self.session_id}},
            memory_type="long"
        )

    async def get_history(self) -> List[Dict[str, str]]:
        return await self.memory.retrieve(self.redis_key, memory_type="short") or []
