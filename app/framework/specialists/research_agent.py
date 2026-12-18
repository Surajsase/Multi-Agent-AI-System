import asyncio
import json
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json
from app.framework.tools.search import search_tavily, search_brave, search_google

class ResearchAgent(BaseAgent):
    """
    Specialist agent for gathering information via Web Search and internal RAG Memory.
    """
    def __init__(self, name: str = "ResearchAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Generate optimized search queries based on the task."""
        topic = task_input.get("task", task_input.get("topic", "General Research"))
        
        system_prompt = '''
        You are a Research Assistant. Analyze the user's topic and generate 2 highly specific search queries to find the most relevant information.
        Output JSON: {"queries": ["query1", "query2"]}
        '''
        res = await generate_json(system_prompt, f"Topic: {topic}")
        queries = res.get("queries", [topic])
        
        return {"original_topic": topic, "queries": queries}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Perform RAG and Web Search concurrently, then extract and rank facts."""
        topic = plan["original_topic"]
        queries = plan["queries"]
        
        all_context = []
        
        # 1. Gather Context (RAG + Web Search)
        async def fetch_rag(q: str):
            try:
                res = await self.memory.retrieve(q, memory_type="long", n_results=2)
                if res and res['documents'] and res['documents'][0]:
                    return [{"source": "Internal RAG DB", "content": doc} for doc in res['documents'][0]]
            except Exception as e:
                # ChromaDB might be empty or unavailable
                pass
            return []

        # Run all searches concurrently for all queries
        tasks = []
        for q in queries:
            tasks.append(fetch_rag(q))
            tasks.append(search_tavily(q, max_results=2))
            tasks.append(search_brave(q, count=2))
            tasks.append(search_google(q, count=2))
            
        results = await asyncio.gather(*tasks)
        
        # Flatten results
        for r_list in results:
            all_context.extend(r_list)
            
        # Deduplicate sources simply
        seen_sources = set()
        unique_context = []
        for item in all_context:
            src = item["source"]
            if src not in seen_sources:
                seen_sources.add(src)
                unique_context.append(item)

        # 2. Extract, Validate, and Rank using LLM
        system_prompt = '''
        You are an expert Intelligence Analyst. Review the provided search contexts.
        Extract the most important facts. Validate the credibility of the sources. Rank the relevance of the findings.
        You MUST output strict JSON matching exactly this schema:
        {
            "findings": ["fact 1", "fact 2"],
            "sources": ["url1", "url2"],
            "confidenceScore": 85
        }
        The confidenceScore must be an integer between 0 and 100 representing how confident you are in the completeness and accuracy of the answer based on the provided context.
        '''
        
        context_str = json.dumps(unique_context)[:30000] # Truncate to safely fit within Groq's 12K TPM limit
        llm_response = await generate_json(system_prompt, f"Topic: {topic}\nContext: {context_str}")
        
        return llm_response

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Validate the findings meet a minimum confidence threshold."""
        score = result.get("confidenceScore", 0)
        return isinstance(score, int) and score >= 50

    async def report(self, result: Dict[str, Any]) -> str:
        """Format the findings and save them to long-term memory."""
        findings = result.get("findings", [])
        sources = result.get("sources", [])
        score = result.get("confidenceScore", 0)
        
        report_str = f"Research Report (Confidence: {score}%)\n"
        report_str += "Findings:\n" + "\n".join(f"- {f}" for f in findings)
        report_str += "\nSources:\n" + "\n".join(f"- {s}" for s in sources)
        
        # Save to RAG memory so future agents can find this
        await self.memory.save(
            key=f"research_{hash(str(findings))}",
            data={"content": report_str, "metadata": {"type": "research_report"}},
            memory_type="long"
        )
        
        return report_str
