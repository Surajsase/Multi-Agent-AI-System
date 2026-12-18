import os
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_text
from app.framework.tools.sandbox import execute_python_code
from config import settings

class CoderAgent(BaseAgent):
    """
    Specialist agent for writing, executing, and debugging code via a Self-Healing loop.
    """
    def __init__(self, name: str = "CoderAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "")
        # Just simple reasoning
        res = f"Coder Agent will write python code for: {task}"
        
        return {
            "original_task": task,
            "plan": res,
            "log_fn": task_input.get("log_fn"),
            "file_path": task_input.get("file_path"),
            "upstream_results": task_input.get("upstream_results")
        }

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Generate code, run in sandbox, and debug in a self-healing loop."""
        task = plan["original_task"]
        file_path = plan.get("file_path")
        upstream = plan.get("upstream_results")
        log_fn = plan.get("log_fn")  # Optional live logging callback
        
        async def emit(msg: str):
            if log_fn:
                await log_fn(msg)
                
        context_str = f"\n\nCRITICAL SYSTEM INSTRUCTION:\nAll data from previous agents is passed via upstream_results.\nYou MUST read this data using:\n```python\nimport json\nwith open('context.json', 'r') as f:\n    upstream_data = json.load(f)\n```\nYou can access output from previous nodes inside this dictionary." if upstream else ""
        file_str = f"\n\nCRITICAL: The user has uploaded a file. You MUST read the file at this EXACT absolute path: r'{file_path}'\nDo NOT use dummy paths like 'example.txt'." if file_path else ""
        
        # Initial Code Generation
        prompt = f'''
        You are an expert Python developer. Write the code to solve this task: {task}
        {context_str}
        {file_str}
        
        IMPORTANT: Do NOT rely on external HTML or Jinja template files (like `newsletter.html`). If you need a template, define it as a multi-line string directly inside your Python script!
        
        CRITICAL EXECUTION RULE: Your code will run in a headless, non-interactive CI sandbox. 
        - Do NOT use `input()`, interactive `while` loops, or GUI libraries like `tkinter` or `PyQt`. 
        - If your program requires user input (e.g. a calculator), you MUST hardcode example inputs in `main()` to demonstrate functionality.

        STRICT OUTPUT FORMAT:
        Do NOT output JSON. You must provide the code in standard markdown code blocks.
        You must label the main python file block with `python main.py` and the test file block with `python test_main.py`.
        If your code requires external packages, provide a `text requirements.txt` block.
        
        Example:
        ```python main.py
        def main():
            pass
        ```
        ```python test_main.py
        import unittest
        ```
        ```text requirements.txt
        requests
        ```
        
        MANDATORY STRUCTURE RULES FOR main.py:
        1. Define all business logic as clearly named top-level functions (e.g., def is_prime(n):, def calculate(x):)
        2. Always define a def main(): function that calls the logic functions and prints results to stdout.
        3. End the file with:
           if __name__ == "__main__":
               main()
        4. Import all needed standard libraries at the top.
        
        MANDATORY STRUCTURE RULES FOR test_main.py:
        1. Import the individual functions from main: e.g., `from main import is_prime, main`
        2. Test the INDIVIDUAL LOGIC FUNCTIONS directly (e.g., assert is_prime(7) == True) — do NOT call main.main().
        3. Use standard assert statements or unittest.TestCase. Do NOT use pytest.
        4. Mock all external calls (network, file I/O, database) using unittest.mock.
        5. The test file must be runnable as a standalone script.

        EXAMPLE (for a prime checker task):
        main_py: |
            def is_prime(n):
                if n < 2: return False
                for i in range(2, int(n**0.5)+1):
                    if n % i == 0: return False
                return True

            def main():
                print(is_prime(7))
                print(is_prime(4))

            if __name__ == "__main__":
                main()

        test_main_py: |
            from main import is_prime

            def test_prime():
                assert is_prime(7) == True
                assert is_prime(4) == False
                assert is_prime(1) == False
                print("All tests passed!")

            if __name__ == "__main__":
                test_prime()
        '''
        
        MAX_ATTEMPTS = 2
        attempt = 1
        exec_res = {"path": None, "stdout": "", "stderr": "Not started", "success": False}
        
        import re
        while attempt <= MAX_ATTEMPTS:
            await emit(f"[Attempt {attempt}/{MAX_ATTEMPTS}] Generating code via LLM...")
            llm_res = await generate_text(prompt, "Generate the code.")
            
            if llm_res.startswith("LLM Error:"):
                await emit(f"{llm_res}")
                error_msg = f"{llm_res}"
                exec_res["stderr"] = error_msg
                prompt = f'''
                The previous response failed with an internal API error: {error_msg}
                Please try generating the python code again in markdown format.
                
                Task: {task}
                {context_str}
                {file_str}
                '''
                attempt += 1
                continue
                
            # Regex to find python blocks with explicit labels
            main_match = re.search(r'```python main\.py(.*?)```', llm_res, re.DOTALL)
            # Fallback if they just used standard python block
            if not main_match:
                main_match = re.search(r'```python\n(.*?)```', llm_res, re.DOTALL)
                
            test_match = re.search(r'```python test_main\.py(.*?)```', llm_res, re.DOTALL)
            req_match = re.search(r'```(?:text)? requirements\.txt(.*?)```', llm_res, re.DOTALL)
            
            main_code = main_match.group(1).strip() if main_match else ""
            test_code = test_match.group(1).strip() if test_match else ""
            req_code = req_match.group(1).strip() if req_match else ""
            
            # Validation: Ensure generated code is not empty
            if not main_code:
                error_msg = f"No main_py markdown block found. You returned: {str(llm_res)[:500]}. You MUST wrap your code in standard markdown blocks like ```python main.py"
                await emit(f"Validation Failed: {error_msg}")
                exec_res["stderr"] = error_msg
                prompt = f'''
                The previous response failed validation: {error_msg}
                
                Please write the python code to solve the task: {task}
                {context_str}
                {file_str}
                IMPORTANT: Do NOT rely on external HTML or Jinja template files (like `newsletter.html`). If you need a template, define it as a multi-line string directly inside your Python script!
                3. You import ALL necessary modules like `sys`, `os`, `subprocess`.
                4. If testing another language, use python subprocess to compile and run it. CATCH `FileNotFoundError` if the compiler is missing so the script does not crash.
                Do NOT wrap the code in markdown blocks inside the JSON.
                '''
                attempt += 1
                continue
            
            exec_res = {"path": None, "stdout": "", "stderr": "LLM failed to generate valid code", "success": False}
            
            # Execute in Sandbox
            await emit(f"[Attempt {attempt}/{MAX_ATTEMPTS}] Executing code in sandbox...")
            exec_res = await execute_python_code(main_code, "", context_data=upstream, requirements=req_code)  # Run main.py only, skip test runner
            
            if exec_res["success"]:
                # The code works! Create Repo if requested.
                repo_url = await self._create_github_repo(task, main_code, test_code)
                
                return {
                    "status": "success",
                    "attempts": attempt,
                    "code": main_code,
                    "tests": test_code,
                    "sandbox_path": exec_res["path"],
                    "output": exec_res["stdout"],
                    "github_url": repo_url
                }
            else:
                # Self-Healing Debug Loop
                error_msg = exec_res["stderr"] or exec_res["stdout"]
                prompt = f'''
                The code you provided failed with the following error:
                {error_msg}
                
                {context_str}
                {file_str}
                IMPORTANT: Do NOT rely on external HTML or Jinja template files (like `newsletter.html`). If you need a template, define it as a multi-line string directly inside your Python script!
        
                CRITICAL EXECUTION RULE: Your code will run in a headless, non-interactive CI sandbox. 
                - Do NOT use `input()`, interactive `while` loops, or GUI libraries like `tkinter` or `PyQt`. 
                - If your program requires user input (e.g. a calculator), you MUST hardcode example inputs in `main()` to demonstrate functionality.
                
                Previous main.py:
                {main_code}
                
                Previous test_main.py:
                {test_code}
                
                Fix the bugs and output the corrected code in the exact same Markdown format:
                
                ```python main.py
                def main():
                    pass
                ```
                ```python test_main.py
                import unittest
                ```
                Ensure that:
                1. Any top-level execution code in main.py is protected by `if __name__ == '__main__':`.
                2. The code in main.py prints the result/output to stdout.
                3. You import ALL necessary modules like `sys`, `os`, `subprocess`.
                4. If testing another language, use python subprocess to compile and run it. CATCH `FileNotFoundError` if the compiler is missing so the script does not crash.
                '''
                attempt += 1
                
        # If we reach here, it failed after MAX_ATTEMPTS
        return {
            "status": "failed",
            "attempts": MAX_ATTEMPTS,
            "error": f"Failed to compile/pass tests after {MAX_ATTEMPTS} attempts.",
            "last_error": exec_res.get("stderr", "Unknown error") if 'exec_res' in locals() else "LLM Generation Failed"
        }

    async def _create_github_repo(self, description: str, main_code: str, test_code: str) -> str:
        """Creates a GitHub repository if GITHUB_TOKEN is present."""
        if not settings.GITHUB_TOKEN:
            return "No GITHUB_TOKEN provided. Repo creation skipped."
            
        try:
            from github import Github
            g = Github(settings.GITHUB_TOKEN)
            user = g.get_user()
            
            # Create a unique repo name
            import uuid
            repo_name = f"auto-generated-{uuid.uuid4().hex[:6]}"
            
            # Sanitize description for GitHub API (no control characters, max length)
            safe_desc = description.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')
            safe_desc = ' '.join(safe_desc.split())[:200]
            
            repo = user.create_repo(repo_name, description=safe_desc, private=False)
            repo.create_file("main.py", "Initial commit", main_code)
            repo.create_file("test_main.py", "Initial commit", test_code)
            repo.create_file("README.md", "Initial commit", f"# Auto-generated Project\n\n{description}")
            
            return repo.html_url
        except Exception as e:
            return f"GitHub API Error: {str(e)}"

    async def validate(self, result: Dict[str, Any]) -> bool:
        """Ensure the code generation loop succeeded."""
        return result.get("status") == "success"

    async def report(self, result: Dict[str, Any]) -> str:
        """Format the output for the orchestrator."""
        if result.get("status") != "success":
            return f"Coder Agent FAILED.\nError: {result.get('error')}\nLast Trace: {result.get('last_error')}"
            
        report = "Coder Agent Complete.\n"
        report += f"Attempts: {result['attempts']} / 3\n"
        report += f"Local Sandbox: {result['sandbox_path']}\n"
        report += f"Execution Output:\n{result['output']}\n"
        report += f"GitHub Repository: {result['github_url']}\n"
        
        return report
