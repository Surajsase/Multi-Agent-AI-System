import sqlite3
import json
import sys

try:
    c = sqlite3.connect('test.db')
    res = c.execute("SELECT output_data FROM tasks WHERE id='d06f09b1-2d28-4860-8362-77ebe4a526c2'").fetchone()
    if res and res[0]:
        data = json.loads(res[0])
        print("====== DAG FINAL REPORT ======")
        print(data.get("report", "No report text."))
        print("\n====== MASTER PDF PATH ======")
        print(data.get("final_state", {}).get("task_id_6", {}).get("result", {}).get("raw_result", {}).get("pdf_path", "No PDF found"))
    else:
        print("No output data found.")
except Exception as e:
    print(f"Error: {e}")
