import json
import os
import uuid
from typing import Dict, Any
from app.framework.core import BaseAgent
from app.framework.llm import generate_json

class FrontendDeveloperAgent(BaseAgent):
    """
    Specialist agent for generating Frontend application code
    (Next.js, React, Tailwind CSS, Shadcn UI) based on designs and architecture.
    """
    def __init__(self, name: str = "FrontendDeveloperAgent"):
        super().__init__(name=name)

    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        task = task_input.get("task", "Generate Frontend Code")
        upstream_results = task_input.get("upstream_results", {})
        return {"task": task, "upstream_results": upstream_results}

    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        task = plan["task"]
        upstream = json.dumps(plan["upstream_results"], default=str)
        
        system_prompt = '''
        You are a Principal Frontend Developer. Analyze the design tokens and architecture.
        Generate the Next.js/React frontend codebase structure.
        
        Output strict JSON matching this schema:
        {
            "package_json": {"dependencies": {"String": "String"}},
            "components": [
                {"name": "String", "path": "String", "code": "String (React/TSX code)"}
            ],
            "pages": [
                {"route": "String", "path": "String", "code": "String (Next.js Page code)"}
            ],
            "styles": [
                {"name": "globals.css", "code": "String (Tailwind CSS code)"}
            ]
        }
        '''
        user_prompt = f"Task: {task}\nContext: {upstream}"
        
        result = await generate_json(system_prompt, user_prompt)
        
        # Save generated code to an output directory
        outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "outputs", f"frontend_{uuid.uuid4().hex[:6]}"))
        os.makedirs(outputs_dir, exist_ok=True)
        
        saved_files = []
        
        # Save components
        for comp in result.get("components", []):
            path = comp.get("path", "").lstrip("/")
            if not path:
                path = f"components/{comp.get('name', 'Component')}.tsx"
            full_path = os.path.join(outputs_dir, path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(comp.get("code", ""))
            saved_files.append(full_path)
            
        # Save pages
        for page in result.get("pages", []):
            path = page.get("path", "").lstrip("/")
            if not path:
                path = f"app{page.get('route', '/')}/page.tsx"
            full_path = os.path.join(outputs_dir, path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(page.get("code", ""))
            saved_files.append(full_path)
            
        # Save styles
        for style in result.get("styles", []):
            path = style.get("name", "globals.css")
            if not path.startswith("app/") and not path.startswith("styles/"):
                path = f"app/{path}"
            full_path = os.path.join(outputs_dir, path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(style.get("code", ""))
            saved_files.append(full_path)
            
        # Scaffold standard Next.js project files
        package_json = {
            "name": "generated-frontend",
            "version": "0.1.0",
            "private": True,
            "scripts": {
                "dev": "next dev",
                "build": "next build",
                "start": "next start",
                "lint": "next lint"
            },
            "dependencies": {
                "react": "^18",
                "react-dom": "^18",
                "next": "^14",
                "lucide-react": "^0.300.0",
                "tailwind-merge": "^2.2.0",
                "clsx": "^2.1.0"
            },
            "devDependencies": {
                "typescript": "^5",
                "@types/node": "^20",
                "@types/react": "^18",
                "@types/react-dom": "^18",
                "postcss": "^8",
                "tailwindcss": "^3.4.1"
            }
        }
        
        # Merge LLM requested dependencies
        if "package_json" in result and "dependencies" in result["package_json"]:
            package_json["dependencies"].update(result["package_json"]["dependencies"])
            
        with open(os.path.join(outputs_dir, "package.json"), "w") as f:
            json.dump(package_json, f, indent=2)
            
        tsconfig = {
            "compilerOptions": {
                "lib": ["dom", "dom.iterable", "esnext"],
                "allowJs": True,
                "skipLibCheck": True,
                "strict": True,
                "noEmit": True,
                "esModuleInterop": True,
                "module": "esnext",
                "moduleResolution": "bundler",
                "resolveJsonModule": True,
                "isolatedModules": True,
                "jsx": "preserve",
                "incremental": True,
                "plugins": [{"name": "next"}],
                "paths": {"@/*": ["./*"]}
            },
            "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
            "exclude": ["node_modules"]
        }
        with open(os.path.join(outputs_dir, "tsconfig.json"), "w") as f:
            json.dump(tsconfig, f, indent=2)
            
        with open(os.path.join(outputs_dir, "tailwind.config.ts"), "w") as f:
            f.write('''import type { Config } from "tailwindcss";
const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: { extend: {} },
  plugins: [],
};
export default config;
''')

        with open(os.path.join(outputs_dir, "postcss.config.js"), "w") as f:
            f.write('module.exports = { plugins: { tailwindcss: {}, autoprefixer: {}, }, }')

        with open(os.path.join(outputs_dir, "next.config.js"), "w") as f:
            f.write('/** @type {import(\'next\').NextConfig} */\\nconst nextConfig = {};\\nmodule.exports = nextConfig;')
            
        with open(os.path.join(outputs_dir, "components.json"), "w") as f:
            json.dump({"$schema": "https://ui.shadcn.com/schema.json", "style": "default", "rsc": True, "tsx": True, "tailwind": {"config": "tailwind.config.ts", "css": "app/globals.css", "baseColor": "slate", "cssVariables": True, "prefix": ""}, "aliases": {"components": "@/components", "utils": "@/lib/utils"}}, f, indent=2)

        result["saved_files"] = saved_files
        
        await self.memory.save(
            key=f"frontend_code:{uuid.uuid4().hex[:8]}",
            data={"content": "Frontend generation complete.", "metadata": {"type": "frontend"}},
            memory_type="long"
        )
        
        return result

    async def validate(self, result: Dict[str, Any]) -> bool:
        return "saved_files" in result and len(result["saved_files"]) > 0

    async def report(self, result: Dict[str, Any]) -> str:
        report = "Frontend Development Complete.\n"
        report += f"Generated {len(result.get('components', []))} components and {len(result.get('pages', []))} pages.\n"
        report += "Saved Files:\n"
        for f in result.get("saved_files", [])[:5]: # Show first 5 to avoid spam
            report += f"- {f}\n"
        if len(result.get("saved_files", [])) > 5:
            report += f"... and {len(result.get('saved_files', [])) - 5} more files.\n"
        return report
