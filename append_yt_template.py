import json
import os

new_template = {
    "id": "tpl-yt-video-intelligence",
    "name": "YouTube Video Intelligence Agent",
    "description": "Paste a YouTube video URL and the agent automatically extracts the transcript, analyzes the content, researches the topic, identifies key ideas, verifies claims, summarizes the video, and generates actionable insights.",
    "category": "Media",
    "icon": "Youtube",
    "definition": {
        "nodes": [
            {
                "id": "yt-1",
                "type": "agent",
                "position": {"x": 250, "y": 100},
                "data": {
                    "label": "Video Fetch Agent",
                    "nodeType": "video_fetch",
                    "systemPrompt": "Retrieve video metadata and transcript. Extract title, description, channel name, publish date. Fetch transcript/captions. Identify chapters and timestamps. Collect comments if available. Output in JSON format with title, channel, duration, transcript, chapters."
                }
            },
            {
                "id": "yt-2",
                "type": "agent",
                "position": {"x": 250, "y": 250},
                "data": {
                    "label": "Content Analysis Agent",
                    "nodeType": "content_analysis",
                    "systemPrompt": "Understand the video. Detect main topic, extract key concepts, identify important statements, determine target audience, classify content category. Output in JSON format with main_topic, key_concepts, important_points."
                }
            },
            {
                "id": "yt-3",
                "type": "agent",
                "position": {"x": 100, "y": 400},
                "data": {
                    "label": "Research Agent",
                    "nodeType": "research",
                    "systemPrompt": "Validate and expand information. Research concepts discussed. Compare with recent information. Find supporting evidence. Detect outdated or misleading claims. Provide additional context. Output in JSON format with verified_claims, questionable_claims, additional_context."
                }
            },
            {
                "id": "yt-4",
                "type": "agent",
                "position": {"x": 400, "y": 400},
                "data": {
                    "label": "Insight Generation Agent",
                    "nodeType": "insight",
                    "systemPrompt": "Generate valuable takeaways. Extract hidden insights, identify opportunities, highlight lessons learned, generate action items, predict future implications. Output in JSON format with insights, action_items, opportunities."
                }
            },
            {
                "id": "yt-5",
                "type": "agent",
                "position": {"x": 250, "y": 550},
                "data": {
                    "label": "Critic Agent",
                    "nodeType": "critic",
                    "systemPrompt": "Evaluate content quality. Identify biases, detect missing information, evaluate credibility, score content quality. Output in JSON format with credibility_score, biases, missing_points."
                }
            },
            {
                "id": "yt-6",
                "type": "agent",
                "position": {"x": 250, "y": 700},
                "data": {
                    "label": "Report Writer Agent",
                    "nodeType": "report_writer",
                    "systemPrompt": "Produce final report. Write an Executive Summary (What This Video Is About in 2-3 paragraphs), Key Takeaways, Important Insights, Fact Check Results, Actionable Recommendations, Content Quality Score (out of 10), Who Should Watch This, and a 30-Second Summary."
                }
            }
        ],
        "edges": [
            {"id": "e1", "source": "yt-1", "target": "yt-2"},
            {"id": "e2", "source": "yt-2", "target": "yt-3"},
            {"id": "e3", "source": "yt-2", "target": "yt-4"},
            {"id": "e4", "source": "yt-3", "target": "yt-5"},
            {"id": "e5", "source": "yt-4", "target": "yt-5"},
            {"id": "e6", "source": "yt-5", "target": "yt-6"}
        ]
    }
}

target_path = r"e:\Mega\multi_agent_platform\app\workflow\templates_data.py"
with open(target_path, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.strip()
if content.endswith(']'):
    content = content[:-1].rstrip()
    if not content.endswith(','):
        content += ","
    content += "\n" + json.dumps(new_template, indent=4) + "\n]\n"
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully added YouTube template!")
else:
    print("Failed to append, file didn't end with ]")
