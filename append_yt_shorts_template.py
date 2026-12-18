import json
import os

new_template = {
    "id": "tpl-yt-shorts-generator",
    "name": "YouTube Viral Shorts Generator",
    "description": "Paste a long-form YouTube video URL, and this team will automatically fetch the transcript, find the most engaging segments, and generate high-converting 60-second scripts and metadata for TikTok and YouTube Shorts.",
    "category": "Marketing",
    "icon": "Youtube",
    "definition": {
        "nodes": [
            {
                "id": "shorts-1",
                "type": "agent",
                "position": {"x": 250, "y": 100},
                "data": {
                    "label": "Video Fetch Agent",
                    "nodeType": "video_fetch",
                    "systemPrompt": "Retrieve the transcript of the provided YouTube URL."
                }
            },
            {
                "id": "shorts-2",
                "type": "agent",
                "position": {"x": 250, "y": 250},
                "data": {
                    "label": "Content Analyst",
                    "nodeType": "content_analysis",
                    "systemPrompt": "Analyze the full video transcript and identify the top 3 most engaging, controversial, or highly educational segments that would make viral short-form content. Output the raw text of these segments."
                }
            },
            {
                "id": "shorts-3",
                "type": "agent",
                "position": {"x": 250, "y": 400},
                "data": {
                    "label": "Shorts Scriptwriter",
                    "nodeType": "writer",
                    "systemPrompt": "Take the 3 identified segments and rewrite them into punchy, high-retention 60-second video scripts suitable for TikTok/Reels/Shorts. Include visual cues and on-screen text suggestions."
                }
            },
            {
                "id": "shorts-4",
                "type": "agent",
                "position": {"x": 250, "y": 550},
                "data": {
                    "label": "Metadata Optimizer",
                    "nodeType": "seo",
                    "systemPrompt": "For each of the 3 scripts, write a catchy viral title, a short engaging description, and a list of high-ranking hashtags."
                }
            }
        ],
        "edges": [
            {"id": "e1", "source": "shorts-1", "target": "shorts-2"},
            {"id": "e2", "source": "shorts-2", "target": "shorts-3"},
            {"id": "e3", "source": "shorts-3", "target": "shorts-4"}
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
    print("Successfully added YouTube Shorts template!")
else:
    print("Failed to append, file didn't end with ]")
