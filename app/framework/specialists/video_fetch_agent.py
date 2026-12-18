import re
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_text
import traceback

class VideoFetchAgent(BaseAgent):
    """
    Agent responsible for extracting YouTube video metadata and transcripts.
    Uses youtube-transcript-api to fetch actual transcripts from YouTube URLs.
    """

    def __init__(self, name="Video Fetch Agent", system_prompt=""):
        super().__init__(name=name)
        self.system_prompt = system_prompt or "Retrieve video metadata and transcript from the provided YouTube URL."

    async def plan(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        log_fn = input_data.get("log_fn")
        if log_fn: await log_fn("Analyzing input to identify YouTube URLs...")
        
        query = input_data.get("query", "")
        task_str = input_data.get("task", "")
        
        # Extract user prompt from upstream context if available
        upstream = input_data.get("upstream_results", {})
        user_prompt = upstream.get("prompt", "") if isinstance(upstream, dict) else ""
        
        combined = f"{query} {task_str} {user_prompt}"
        
        # Simple regex to find youtube URL
        yt_pattern = r"(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:[^\/\n\s]+\/\S+\/|(?:v|e(?:mbed)?)\/|\S*?[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})"
        matches = re.findall(yt_pattern, combined)
        
        if not matches:
            if log_fn: await log_fn("No YouTube URL found in the input. Will prompt the LLM to simulate one.")
            return {"task": "simulate", "query": combined, "log_fn": log_fn}

        video_id = matches[0]
        if log_fn: await log_fn(f"Found YouTube Video ID: {video_id}")
        
        return {
            "task": "fetch",
            "video_id": video_id,
            "query": combined,
            "log_fn": log_fn
        }

    async def execute(self, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        task = plan_data.get("task")
        log_fn = plan_data.get("log_fn")
        
        if task == "simulate":
            if log_fn: await log_fn("No valid URL provided. Falling back to LLM simulation.")
            prompt = f"The user asked to process a video but didn't provide a valid YouTube URL. Please simulate or generate a mock output matching this request:\n\n{plan_data.get('query')}"
            res = await generate_text(self.system_prompt, prompt)
            return {"error": "No URL found", "simulation": res}

        video_id = plan_data.get("video_id")
        if log_fn: await log_fn(f"Attempting to fetch transcript for video: {video_id}")
        
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
            t_list = YouTubeTranscriptApi().list(video_id)
            
            # Try to get english transcript first, fallback to any available
            try:
                transcript = t_list.find_transcript(['en'])
            except Exception:
                # Fallback to the first available transcript
                transcript = None
                for t in t_list:
                    transcript = t
                    break
                    
                if not transcript:
                    raise Exception("No transcripts available for this video.")
                
            transcript_data = transcript.fetch()
            
            # Combine transcript text robustly
            full_text = " ".join([item.text if hasattr(item, 'text') else item.get('text', '') for item in transcript_data])
            
            if log_fn: await log_fn(f"Successfully fetched transcript. Length: {len(full_text)} characters.")
            
            return {
                "title": f"YouTube Video {video_id}",
                "channel": "Unknown Channel",
                "duration": "Unknown",
                "transcript": full_text,
                "chapters": []
            }
        except Exception as e:
            err_str = str(e)
            if log_fn: await log_fn(f"Error fetching transcript: {err_str}")
            traceback.print_exc()
            
            return {
                "error": "Failed to fetch transcript. The video might be private, deleted, or have subtitles disabled.",
                "details": err_str
            }

    async def validate(self, result: Dict[str, Any]) -> bool:
        if "error" in result:
            return False
        return True

    async def report(self, execution_result: Dict[str, Any]) -> str:
        if "error" in execution_result and "simulation" not in execution_result:
            return f"**Video Fetch Error:** {execution_result['error']}\n\nDetails: {execution_result.get('details', '')}"
            
        if "simulation" in execution_result:
            return f"**Mock Video Data (No URL provided):**\n\n{execution_result['simulation']}"
            
        transcript = execution_result.get('transcript', '')
        preview = transcript[:500] + "..." if len(transcript) > 500 else transcript
        
        return f"### Video Fetched Successfully\n\n**Title:** {execution_result.get('title')}\n\n**Transcript Preview:**\n> {preview}\n\n(Full transcript passed to next agent)"
