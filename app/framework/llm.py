import json
import contextvars
from openai import AsyncOpenAI
from config import settings

_api_keys = [k.strip() for k in settings.GROQ_API_KEYS.split(",") if k.strip()]
_current_key_idx = 0

def get_client() -> AsyncOpenAI:
    global _current_key_idx
    if not _api_keys:
        raise ValueError("No GROQ_API_KEYS configured")
    
    key = _api_keys[_current_key_idx]
    _current_key_idx = (_current_key_idx + 1) % len(_api_keys)
    
    return AsyncOpenAI(
        api_key=key,
        base_url="https://api.groq.com/openai/v1"
    )
# ContextVar to track token usage across multiple LLM calls in a single execution flow
token_usage_var = contextvars.ContextVar("token_usage", default=None)
model_used_var = contextvars.ContextVar("model_used", default=None)

def _update_token_usage(usage, model: str = None):
    if usage is None:
        return
    usage_dict = token_usage_var.get()
    if usage_dict is not None:
        usage_dict["prompt_tokens"] += getattr(usage, "prompt_tokens", 0)
        usage_dict["completion_tokens"] += getattr(usage, "completion_tokens", 0)
        usage_dict["total_tokens"] += getattr(usage, "total_tokens", 0)
    if model:
        model_used_var.set(model)

def init_token_tracking():
    """Initialize a fresh token tracking context. Call before each agent node."""
    token_usage_var.set({"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    model_used_var.set(None)

def get_token_snapshot() -> dict:
    """Return a copy of the current token usage counts + model used."""
    usage = token_usage_var.get()
    model = model_used_var.get()
    if usage is None:
        return {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "model_used": model}
    return {**usage, "model_used": model}

async def generate_json(system_prompt: str, user_prompt: str) -> dict:
    """
    Calls the LLM and enforces JSON output.
    """
    if not _api_keys:
        return {"error": "GROQ_API_KEYS not set"}

    client = get_client()
    models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
    
    last_error = None
    for model in models:
        try:
            # Truncate user prompt to avoid TPM rate limits
            truncated_user_prompt = user_prompt
            if len(user_prompt) > 4000:
                truncated_user_prompt = user_prompt[:2000] + "\n...[TRUNCATED]...\n" + user_prompt[-2000:]
                
            # Truncate system prompt to avoid TPM rate limits (just in case generic agent passes huge context here)
            truncated_system_prompt = system_prompt
            if len(system_prompt) > 4000:
                truncated_system_prompt = system_prompt[:2000] + "\n...[TRUNCATED]...\n" + system_prompt[-2000:]

            print(f"DEBUG GROQ JSON: sys_len={len(truncated_system_prompt)}, usr_len={len(truncated_user_prompt)}, max_tokens=3500")
            
            response = await client.chat.completions.create(
                model=model,
                response_format={ "type": "json_object" },
                messages=[
                    {"role": "system", "content": truncated_system_prompt},
                    {"role": "user", "content": truncated_user_prompt}
                ],
                temperature=0.2,
                max_tokens=3500
            )
            
            _update_token_usage(response.usage, model)
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            last_error = e
            err_msg = str(e)
            if any(x in err_msg.lower() for x in ["rate limit", "decommissioned", "not found", "overloaded", "503", "502", "504", "service unavailable", "400", "413", "429", "too large", "rate_limit", "jsondecodeerror", "expecting value"]):
                print(f"DEBUG GROQ MODEL {model} FAILED: {err_msg}")
                continue
            import traceback
            traceback.print_exc()
            return {"error": f"LLM Error: {err_msg}"}
            
    return {"error": f"LLM Error: All fallback models failed. Last error: {str(last_error)}"}


async def generate_text(system_prompt: str, user_prompt: str, image_urls: list[str] = None) -> str:
    """
    Calls the LLM and returns plain text. Supports Vision if image_urls are provided.
    """
    if not _api_keys:
        return "GROQ_API_KEYS not set"

    if image_urls:
        if not getattr(settings, "OPENAI_API_KEY", None):
            # If no OpenAI key, we can't do vision properly since Groq decommissioned it. Fall back to text.
            fallback_prompt = user_prompt + "\n\n[System Note: The user attached an image, but the Vision AI model is currently unavailable because OPENAI_API_KEY is not set.]"
            return await generate_text(system_prompt, fallback_prompt)

        # Bypass Groq client and use direct OpenAI client
        openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        models = ["gpt-4o-mini", "gpt-4o"]
        
        # Build user content array for vision
        user_content = [{"type": "text", "text": user_prompt}]
        for url in image_urls:
            user_content.append({"type": "image_url", "image_url": {"url": url}})
            
        last_error = None
        for model in models:
            try:
                response = await openai_client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content}
                    ],
                    max_tokens=4000,
                    temperature=0.4
                )
                _update_token_usage(response.usage, model)
                return response.choices[0].message.content
            except Exception as e:
                last_error = e
                err_msg = str(e)
                if any(x in err_msg.lower() for x in ["rate limit", "overloaded", "503", "502", "504", "429"]):
                    continue
                import traceback
                traceback.print_exc()
                return f"LLM Error (Vision): {err_msg}"
                
        return f"LLM Error: Vision fallback models failed. Last error: {str(last_error)}"

    else:
        client = get_client()
        models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
        # Truncate user prompt to avoid TPM rate limits
        user_content = user_prompt
        if len(user_prompt) > 4000:
            user_content = user_prompt[:2000] + "\n...[TRUNCATED]...\n" + user_prompt[-2000:]
            
        # Truncate system prompt as well
        sys_content = system_prompt
        if len(system_prompt) > 4000:
            sys_content = system_prompt[:2000] + "\n...[TRUNCATED]...\n" + system_prompt[-2000:]
    
        last_error = None
        for model in models:
            try:
                response = await client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": sys_content},
                        {"role": "user", "content": user_content}
                    ],
                    temperature=0.4,
                    max_tokens=3500
                )
                
                _update_token_usage(response.usage, model)
                return response.choices[0].message.content
            except Exception as e:
                error_msg = str(e)
                if "model_decommissioned" in error_msg or "does not exist" in error_msg:
                    if "vision" in model:
                        # Groq has decommissioned their preview vision models.
                        # Graceful fallback: Strip images, append a note, and use standard text model
                        print("WARNING: Groq Vision models are currently decommissioned. Falling back to text-only model.")
                        fallback_prompt = user_prompt + "\n\n[System Note: The user attached an image, but the Vision AI model is currently unavailable from the provider. Please inform the user that you cannot see the image right now.]"
                        return await generate_text(system_prompt, fallback_prompt)
                
                last_error = e
                err_msg = str(e)
                if any(x in err_msg.lower() for x in ["rate limit", "decommissioned", "not found", "overloaded", "503", "502", "504", "service unavailable", "400", "413", "429", "too large", "rate_limit"]):
                    continue
                import traceback
                traceback.print_exc()
                return f"LLM Error: {err_msg}"
                
        return f"LLM Error: All fallback models failed. Last error: {str(last_error)}"

async def generate_text_stream(system_prompt: str, user_prompt: str):
    """
    Calls the LLM and yields plain text chunks. Supports text only for Groq.
    """
    if not _api_keys:
        yield "GROQ_API_KEYS not set"
        return

    client = get_client()
    models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
    user_content = user_prompt
    if len(user_prompt) > 8000:
        user_content = user_prompt[:4000] + "\n...[TRUNCATED]...\n" + user_prompt[-4000:]

    last_error = None
    for model in models:
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.4,
                stream=True
            )
            
            async for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    content = chunk.choices[0].delta.content
                    if content:
                        yield content
            return # Successful stream, stop trying fallback models
            
        except Exception as e:
            last_error = e
            err_msg = str(e)
            if any(x in err_msg.lower() for x in ["rate limit", "decommissioned", "not found", "overloaded", "503", "502", "504", "service unavailable", "400", "413", "429", "too large", "rate_limit"]):
                continue
            import traceback
            traceback.print_exc()
            yield f"LLM Error: {err_msg}"
            return
            
    yield f"LLM Error: All fallback models failed. Last error: {str(last_error)}"

