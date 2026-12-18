import asyncio
import subprocess
import os
import sys
import concurrent.futures

async def execute_python_code(main_code: str, test_code: str = "", context_data: dict = None, requirements: str = "") -> dict:
    """
    Executes Python code in a subprocess via ThreadPoolExecutor.
    Uses subprocess.run (thread-based) instead of asyncio.create_subprocess_exec
    to avoid Windows asyncio subprocess issues under uvicorn --reload.
    """
    sandbox_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", "sandbox"))
    os.makedirs(sandbox_dir, exist_ok=True)
    
    main_path = os.path.join(sandbox_dir, "main.py")
    test_path = os.path.join(sandbox_dir, "test_main.py")
    context_path = os.path.join(sandbox_dir, "context.json")
    req_path = os.path.join(sandbox_dir, "requirements.txt")
    
    if context_data:
        import json
        with open(context_path, "w", encoding="utf-8") as f:
            json.dump(context_data, f, indent=2)
            
    with open(main_path, "w", encoding="utf-8") as f:
        f.write(main_code)
        
    if test_code:
        with open(test_path, "w", encoding="utf-8") as f:
            f.write(test_code)
            
    if requirements:
        with open(req_path, "w", encoding="utf-8") as f:
            f.write(requirements)
            
    target_path = test_path if test_code else main_path
    python_exe = sys.executable

    def run_sync():
        try:
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            
            kwargs = {
                "capture_output": True,
                "timeout": 15,
                "cwd": sandbox_dir,
                "env": env
            }
            if sys.platform == "win32":
                kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

            result = subprocess.run(
                [python_exe, target_path],
                **kwargs
            )
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout.decode("utf-8", errors="replace"),
                "stderr": result.stderr.decode("utf-8", errors="replace"),
                "path": sandbox_dir
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "stdout": "",
                "stderr": "Execution Timed Out (15s limit). Code may have an infinite loop.",
                "path": sandbox_dir
            }
        except Exception as e:
            import traceback
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Sandbox Error: {type(e).__name__}: {str(e)}\n{traceback.format_exc()}",
                "path": sandbox_dir
            }

    loop = asyncio.get_event_loop()
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        return await loop.run_in_executor(executor, run_sync)

