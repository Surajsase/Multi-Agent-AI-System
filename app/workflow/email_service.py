"""
Email notification service for scheduled workflow results.
Uses Python's built-in smtplib (no extra dependencies needed).

Configure via environment variables:
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM
"""
import smtplib
import logging
import json
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from typing import Optional

# Load .env automatically
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed; rely on env vars being set externally

logger = logging.getLogger(__name__)

# ── Config (reads from env) ─────────────────────────────────────────────────
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SMTP_FROM", "") or SMTP_USER


def _extract_text_summary(result: dict) -> str:
    """Recursively pull readable text and sources from an execution result."""
    lines = []

    def crawl(obj, depth=0):
        indent = "  " * depth
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("pdf_path", "chart_paths", "valid", "error", "task_id"):
                    continue
                if k == "findings" and isinstance(v, list):
                    lines.append(f"{indent}📌 Key Findings:")
                    for f in v:
                        lines.append(f"{indent}  • {f}")
                elif k == "sources" and isinstance(v, list):
                    lines.append(f"{indent}🔗 Sources:")
                    for s in v:
                        if isinstance(s, dict):
                            url = s.get("url") or s.get("href") or s.get("link", "")
                            title = s.get("title") or s.get("name", "")
                            lines.append(f"{indent}  [{title}]({url})" if url else f"{indent}  {title}")
                        else:
                            lines.append(f"{indent}  {s}")
                elif k == "report" and isinstance(v, str) and v.strip():
                    lines.append(f"{indent}📝 Report:\n{indent}{v.strip()}")
                elif isinstance(v, (dict, list)):
                    crawl(v, depth + 1)
                elif isinstance(v, str) and v.strip() and len(v) < 2000:
                    lines.append(f"{indent}• {k}: {v.strip()}")
        elif isinstance(obj, list):
            for item in obj:
                crawl(item, depth)

    crawl(result)
    return "\n".join(lines) if lines else "No detailed output available."


def _build_html_email(workflow_name: str, execution_result: dict, summary_text: str, ran_at: str, pdf_paths: list) -> str:
    """Build a rich HTML email body."""
    pdf_section = ""
    if pdf_paths:
        links = "".join(
            f'<li style="margin:4px 0"><a href="http://localhost:8000/{os.path.relpath(p).replace(chr(92), "/")}" '
            f'style="color:#7c3aed">📄 {os.path.basename(p)}</a></li>'
            for p in pdf_paths if os.path.exists(p)
        )
        if links:
            pdf_section = f"""
            <div style="margin-top:24px;padding:16px;background:#1e1e2d;border-radius:8px;border:1px solid #7c3aed33">
              <h3 style="color:#a78bfa;margin:0 0 8px 0;font-size:14px">📎 Generated PDFs</h3>
              <ul style="margin:0;padding-left:20px;color:#d1d5db">{links}</ul>
            </div>"""

    # Build timeline HTML
    timeline = execution_result.get("output", {}).get("timeline", [])
    agent_sections = ""
    for idx, node in enumerate(timeline):
        node_name = node.get("node", f"Agent {idx+1}")
        report = node.get("output", {}).get("report")
        if not report and isinstance(node.get("output"), dict):
             report = str(node.get("output").get("raw", "Completed."))
        elif not report:
             report = str(node.get("output", "Completed."))
             
        report_html = str(report).replace('\n', '<br>')
        
        agent_sections += f"""
        <div style="background:#1e1e2d;border-radius:12px;padding:20px;border:1px solid #ffffff0d;margin-bottom:16px">
          <h2 style="color:#a78bfa;font-size:15px;margin:0 0 12px 0;border-bottom:1px solid #ffffff10;padding-bottom:8px">🤖 {node_name}</h2>
          <div style="font-size:13px;line-height:1.6;color:#d1d5db">{report_html}</div>
        </div>
        """
        
    if not agent_sections:
        # Fallback if no timeline
        html_summary = summary_text.replace("\n", "<br>")
        agent_sections = f"""
        <div style="background:#1e1e2d;border-radius:12px;padding:24px 28px;border:1px solid #ffffff0d;margin-bottom:16px">
          <h2 style="color:#a78bfa;font-size:15px;margin:0 0 16px 0;border-bottom:1px solid #ffffff10;padding-bottom:10px">📊 Execution Summary</h2>
          <div style="font-size:13px;line-height:1.8;color:#d1d5db">{html_summary}</div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><title>{workflow_name} - Execution Report</title></head>
<body style="margin:0;padding:0;background:#0b0b12;font-family:Inter,Arial,sans-serif;color:#e5e7eb">
  <table width="100%" cellpadding="0" cellspacing="0" style="max-width:640px;margin:0 auto;padding:32px 16px">
    <tr><td>
      <!-- Header -->
      <div style="background:linear-gradient(135deg,#1e1e2d,#2d1f5e);border-radius:12px;padding:28px 32px;margin-bottom:24px;border:1px solid #7c3aed44">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px">
          <div style="width:40px;height:40px;background:#7c3aed22;border:1px solid #7c3aed55;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:20px">⚡</div>
          <div>
            <h1 style="margin:0;font-size:20px;color:#f9fafb;font-weight:700">Scheduled Workflow Completed</h1>
            <p style="margin:2px 0 0;font-size:13px;color:#a78bfa">{workflow_name}</p>
          </div>
        </div>
        <p style="margin:0;font-size:12px;color:#6b7280">Ran at: {ran_at}</p>
      </div>

      <!-- Agent Sections -->
      {agent_sections}

      {pdf_section}

      <!-- Footer -->
      <div style="text-align:center;margin-top:32px">
        <p style="font-size:11px;color:#4b5563">This email was automatically sent by your Multi-Agent AI Platform scheduler.</p>
        <a href="http://localhost:3000/schedules" style="display:inline-block;margin-top:8px;padding:8px 20px;background:#7c3aed;color:white;border-radius:6px;font-size:12px;text-decoration:none">View Schedules Dashboard →</a>
      </div>
    </td></tr>
  </table>
</body>
</html>"""


async def send_workflow_completion_email(
    to_email: str,
    workflow_name: str,
    execution_result: dict,
    pdf_paths: Optional[list] = None,
):
    """
    Send a rich HTML email summarising a completed scheduled workflow run.
    Falls back gracefully if SMTP is not configured.
    """
    if not SMTP_USER or not SMTP_PASSWORD:
        logger.warning("SMTP not configured. Skipping email notification. Set SMTP_USER and SMTP_PASSWORD in environment.")
        return

    try:
        ran_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        summary = _extract_text_summary(execution_result)
        html_body = _build_html_email(workflow_name, execution_result, summary, ran_at, pdf_paths or [])

        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"⚡ [{workflow_name}] Scheduled Run Completed – {ran_at}"
        msg["From"] = SMTP_FROM or SMTP_USER
        msg["To"] = to_email

        # Plain text fallback
        plain = f"Scheduled Workflow: {workflow_name}\nRan at: {ran_at}\n\n{summary}"
        msg.attach(MIMEText(plain, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        # Attach PDF files if they exist and are small enough (<5 MB each)
        for pdf_path in (pdf_paths or []):
            if os.path.exists(pdf_path) and os.path.getsize(pdf_path) < 5 * 1024 * 1024:
                with open(pdf_path, "rb") as f:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(pdf_path)}"')
                msg.attach(part)

        # Send
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_FROM or SMTP_USER, to_email, msg.as_string())

        logger.info(f"Email sent to {to_email} for workflow '{workflow_name}'")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
