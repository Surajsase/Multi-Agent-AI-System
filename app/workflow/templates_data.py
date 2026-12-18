WORKFLOW_TEMPLATES = [
    {
        "id": "tpl-full-stack",
        "name": "Full Stack Web App Gen",
        "description": "An end-to-end pipeline that takes a product idea and generates a full-stack web application. Includes PM, Architecture, UI/UX, Frontend, Backend, and QA agents.",
        "category": "Software Engineering",
        "icon": "Code",
        "definition": {
            "nodes": [
                {
                    "id": "pm-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 100},
                    "data": {
                        "label": "Product Manager",
                        "nodeType": "product_manager",
                        "systemPrompt": "You are an expert Product Manager. Expand the initial idea into a full PRD (Product Requirements Document) with clear user stories and feature lists."
                    }
                },
                {
                    "id": "arch-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 250},
                    "data": {
                        "label": "Software Architect",
                        "nodeType": "architect",
                        "systemPrompt": "You are a Software Architect. Given the PRD, design the system architecture, select the tech stack, and define the data models and API endpoints."
                    }
                },
                {
                    "id": "ui-1",
                    "type": "agent",
                    "position": {"x": 100, "y": 400},
                    "data": {
                        "label": "UI/UX Designer",
                        "nodeType": "ui_ux",
                        "systemPrompt": "You are a UI/UX Designer. Based on the PRD and Architecture, design the user interface layout, color schemes, and generate HTML wireframes."
                    }
                },
                {
                    "id": "front-1",
                    "type": "agent",
                    "position": {"x": 100, "y": 550},
                    "data": {
                        "label": "Frontend Developer",
                        "nodeType": "frontend",
                        "systemPrompt": "You are a Frontend Developer. Implement the UI designs into fully functional React/Next.js code."
                    }
                },
                {
                    "id": "back-1",
                    "type": "agent",
                    "position": {"x": 400, "y": 400},
                    "data": {
                        "label": "Backend Developer",
                        "nodeType": "backend",
                        "systemPrompt": "You are a Backend Developer. Implement the API endpoints, database schemas, and business logic defined by the Architect in Python/Node.js."
                    }
                },
                {
                    "id": "qa-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 700},
                    "data": {
                        "label": "QA Engineer",
                        "nodeType": "qa",
                        "systemPrompt": "You are a QA Engineer. Review both the frontend and backend implementations, write test cases, and identify any integration bugs."
                    }
                }
            ],
            "edges": [
                {"id": "e1", "source": "pm-1", "target": "arch-1"},
                {"id": "e2", "source": "arch-1", "target": "ui-1"},
                {"id": "e3", "source": "arch-1", "target": "back-1"},
                {"id": "e4", "source": "ui-1", "target": "front-1"},
                {"id": "e5", "source": "front-1", "target": "qa-1"},
                {"id": "e6", "source": "back-1", "target": "qa-1"},
                {"id": "e7", "source": "arch-1", "target": "front-1"}
            ]
        }
    },
    {
        "id": "tpl-market-research",
        "name": "Market Research Deep Dive",
        "description": "Scrapes the web for market trends, analyzes the data, and writes a comprehensive formatted PDF report.",
        "category": "Research",
        "icon": "FileText",
        "definition": {
            "nodes": [
                {
                    "id": "res-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 100},
                    "data": {
                        "label": "Research Agent",
                        "nodeType": "research",
                        "systemPrompt": "Search the web for the latest market trends, competitors, and statistics based on the input query."
                    }
                },
                {
                    "id": "ana-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 250},
                    "data": {
                        "label": "Data Analyst",
                        "nodeType": "analyst",
                        "systemPrompt": "Analyze the raw research data, extract key metrics, calculate growth rates, and summarize insights."
                    }
                },
                {
                    "id": "writ-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 400},
                    "data": {
                        "label": "Report Writer",
                        "nodeType": "writer",
                        "systemPrompt": "Write a professional, highly-structured executive summary and comprehensive report based on the analyst's findings."
                    }
                }
            ],
            "edges": [
                {"id": "e1", "source": "res-1", "target": "ana-1"},
                {"id": "e2", "source": "ana-1", "target": "writ-1"}
            ]
        }
    },
    {
        "id": "tpl-qa-pipeline",
        "name": "Automated QA & Security Pipeline",
        "description": "Pulls code from GitHub, runs automated QA tests, performs a security vulnerability scan, and generates a deployment plan.",
        "category": "DevOps",
        "icon": "ShieldCheck",
        "definition": {
            "nodes": [
                {
                    "id": "git-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 100},
                    "data": {
                        "label": "GitHub Agent",
                        "nodeType": "github",
                        "systemPrompt": "Fetch the latest pull request or commit changes from the target repository."
                    }
                },
                {
                    "id": "qa-1",
                    "type": "agent",
                    "position": {"x": 100, "y": 250},
                    "data": {
                        "label": "QA Engineer",
                        "nodeType": "qa",
                        "systemPrompt": "Analyze the code changes for bugs, anti-patterns, and write integration tests."
                    }
                },
                {
                    "id": "sec-1",
                    "type": "agent",
                    "position": {"x": 400, "y": 250},
                    "data": {
                        "label": "Security Agent",
                        "nodeType": "security",
                        "systemPrompt": "Perform a static analysis on the code changes to identify any OWASP top 10 vulnerabilities or security flaws."
                    }
                },
                {
                    "id": "dev-1",
                    "type": "agent",
                    "position": {"x": 250, "y": 400},
                    "data": {
                        "label": "DevOps Agent",
                        "nodeType": "devops",
                        "systemPrompt": "Review the QA and Security reports. If tests pass and no critical vulnerabilities are found, output a deployment plan or CI/CD script."
                    }
                }
            ],
            "edges": [
                {"id": "e1", "source": "git-1", "target": "qa-1"},
                {"id": "e2", "source": "git-1", "target": "sec-1"},
                {"id": "e3", "source": "qa-1", "target": "dev-1"},
                {"id": "e4", "source": "sec-1", "target": "dev-1"}
            ]
        }
    }
,
{
    "id": "tpl-seo-pipeline",
    "name": "SEO Optimization Pipeline",
    "description": "Analyzes website content for SEO gaps, writes optimized content, and reviews it for maximum search engine ranking.",
    "category": "Marketing",
    "icon": "Search",
    "definition": {
        "nodes": [
            {
                "id": "seo-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "SEO Analyst",
                    "nodeType": "seo",
                    "systemPrompt": "Analyze the target topic and extract the best keywords, search intent, and structural recommendations."
                }
            },
            {
                "id": "cw-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Content Writer",
                    "nodeType": "writer",
                    "systemPrompt": "Write an engaging, long-form blog post incorporating the exact SEO keywords and structure recommended by the SEO Analyst."
                }
            },
            {
                "id": "ed-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Copy Editor",
                    "nodeType": "editor",
                    "systemPrompt": "Review the blog post for readability, grammar, and ensure it hits all SEO guidelines without keyword stuffing."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "seo-1",
                "target": "cw-1"
            },
            {
                "id": "e2",
                "source": "cw-1",
                "target": "ed-1"
            }
        ]
    }
},
{
    "id": "tpl-social-media",
    "name": "Social Media Campaign",
    "description": "Generates a complete multi-platform social media campaign including strategy, copy, and visual prompts.",
    "category": "Marketing",
    "icon": "Share2",
    "definition": {
        "nodes": [
            {
                "id": "strat-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Strategist",
                    "nodeType": "strategist",
                    "systemPrompt": "Develop a weekly content calendar strategy across Twitter, LinkedIn, and Instagram for the given product."
                }
            },
            {
                "id": "copy-1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 250
                },
                "data": {
                    "label": "Copywriter",
                    "nodeType": "copywriter",
                    "systemPrompt": "Write the actual tweet threads, LinkedIn posts, and IG captions based on the content calendar."
                }
            },
            {
                "id": "vis-1",
                "type": "agent",
                "position": {
                    "x": 400,
                    "y": 250
                },
                "data": {
                    "label": "Visual Designer",
                    "nodeType": "designer",
                    "systemPrompt": "Generate highly detailed image generation prompts (for Midjourney/DALL-E) that pair perfectly with the copywriter's posts."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "strat-1",
                "target": "copy-1"
            },
            {
                "id": "e1-vis",
                "source": "strat-1",
                "target": "vis-1"
            }
        ]
    }
},
{
    "id": "tpl-code-migration",
    "name": "Code Translation & Migration",
    "description": "Translates legacy code from one programming language to another with rigorous review.",
    "category": "Software Engineering",
    "icon": "Code2",
    "definition": {
        "nodes": [
            {
                "id": "ana-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Legacy Analyzer",
                    "nodeType": "analyzer",
                    "systemPrompt": "Analyze the legacy source code provided. Document its logic, dependencies, and potential edge cases."
                }
            },
            {
                "id": "trans-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Code Translator",
                    "nodeType": "translator",
                    "systemPrompt": "Translate the legacy code into the target modern language (e.g. Python to Go or Java to Rust). Maintain identical business logic."
                }
            },
            {
                "id": "rev-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Peer Reviewer",
                    "nodeType": "reviewer",
                    "systemPrompt": "Review the translated code against the original analysis. Check for idiomatic syntax, memory leaks, and logical correctness."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "ana-1",
                "target": "trans-1"
            },
            {
                "id": "e2",
                "source": "trans-1",
                "target": "rev-1"
            }
        ]
    }
},
{
    "id": "tpl-financial-analysis",
    "name": "Financial Earnings Analyst",
    "description": "Scrapes financial statements, performs quantitative analysis, and generates an investor brief.",
    "category": "Finance",
    "icon": "LineChart",
    "definition": {
        "nodes": [
            {
                "id": "scrap-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Data Fetcher",
                    "nodeType": "scraper",
                    "systemPrompt": "Retrieve the latest quarterly earnings reports and 10-K filings for the specified ticker symbol."
                }
            },
            {
                "id": "qu-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Quant Analyst",
                    "nodeType": "analyst",
                    "systemPrompt": "Calculate key financial ratios (P/E, Debt-to-Equity, YoY growth) from the fetched data and highlight red flags or strong indicators."
                }
            },
            {
                "id": "rep-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Investment Advisor",
                    "nodeType": "advisor",
                    "systemPrompt": "Write a concise, professional investment brief summarizing the quant's findings. End with a clear Buy/Hold/Sell recommendation."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "scrap-1",
                "target": "qu-1"
            },
            {
                "id": "e2",
                "source": "qu-1",
                "target": "rep-1"
            }
        ]
    }
},
{
    "id": "tpl-recruitment",
    "name": "Resume Screener & Recruiter",
    "description": "Automated recruitment pipeline that screens resumes, evaluates technical fit, and drafts candidate emails.",
    "category": "HR",
    "icon": "Users",
    "definition": {
        "nodes": [
            {
                "id": "hr-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "HR Screener",
                    "nodeType": "hr",
                    "systemPrompt": "Extract key skills, years of experience, and education from the provided resume. Filter out irrelevant noise."
                }
            },
            {
                "id": "tech-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Technical Evaluator",
                    "nodeType": "tech",
                    "systemPrompt": "Evaluate the extracted skills against the job description. Score the candidate out of 100 and highlight missing requirements."
                }
            },
            {
                "id": "comm-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Recruiter Comms",
                    "nodeType": "comms",
                    "systemPrompt": "If the score > 70, draft a polite interview invitation email. If < 70, draft a professional rejection email."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "hr-1",
                "target": "tech-1"
            },
            {
                "id": "e2",
                "source": "tech-1",
                "target": "comm-1"
            }
        ]
    }
},
{
    "id": "tpl-legal-review",
    "name": "Legal Contract Review",
    "description": "Analyzes legal contracts for potential risks, anomalies, and summarizes obligations.",
    "category": "Legal",
    "icon": "Scale",
    "definition": {
        "nodes": [
            {
                "id": "para-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Paralegal",
                    "nodeType": "paralegal",
                    "systemPrompt": "Summarize the key clauses, dates, and parties involved in the provided contract."
                }
            },
            {
                "id": "risk-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Risk Analyst",
                    "nodeType": "risk",
                    "systemPrompt": "Scan the contract text for one-sided clauses, missing limitations of liability, or unusual indemnification terms."
                }
            },
            {
                "id": "coun-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Senior Counsel",
                    "nodeType": "counsel",
                    "systemPrompt": "Provide a final verdict on whether the contract is safe to sign based on the Risk Analyst's findings. Suggest redlines if needed."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "para-1",
                "target": "risk-1"
            },
            {
                "id": "e2",
                "source": "risk-1",
                "target": "coun-1"
            }
        ]
    }
},
{
    "id": "tpl-creative-writing",
    "name": "Creative Story Generation",
    "description": "A creative studio in a box. Builds a world, outlines the plot, and writes the story chapters.",
    "category": "Creative",
    "icon": "Feather",
    "definition": {
        "nodes": [
            {
                "id": "world-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "World Builder",
                    "nodeType": "builder",
                    "systemPrompt": "Create a rich fantasy/sci-fi world based on the input prompt. Define the magic system, lore, and main factions."
                }
            },
            {
                "id": "plot-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Plot Outliner",
                    "nodeType": "outliner",
                    "systemPrompt": "Outline a 3-act story structure taking place in the world defined by the World Builder."
                }
            },
            {
                "id": "auth-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Author",
                    "nodeType": "author",
                    "systemPrompt": "Write the first complete, highly engaging chapter based on the plot outline and world lore."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "world-1",
                "target": "plot-1"
            },
            {
                "id": "e2",
                "source": "plot-1",
                "target": "auth-1"
            }
        ]
    }
},
{
    "id": "tpl-support-triage",
    "name": "Customer Support Triage",
    "description": "Analyzes incoming customer support tickets, fetches documentation, and drafts a helpful reply.",
    "category": "Support",
    "icon": "LifeBuoy",
    "definition": {
        "nodes": [
            {
                "id": "sent-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Sentiment & Triage",
                    "nodeType": "triage",
                    "systemPrompt": "Analyze the customer ticket. Determine the sentiment (Angry/Neutral/Happy) and categorize the issue type."
                }
            },
            {
                "id": "kb-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "KB Retriever",
                    "nodeType": "retriever",
                    "systemPrompt": "Based on the issue type, simulate fetching the most relevant helpdesk articles or troubleshooting steps."
                }
            },
            {
                "id": "rep-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Support Rep",
                    "nodeType": "rep",
                    "systemPrompt": "Draft a highly empathetic, professional reply to the customer solving their problem using the KB articles. Adjust tone based on the initial sentiment."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "sent-1",
                "target": "kb-1"
            },
            {
                "id": "e2",
                "source": "kb-1",
                "target": "rep-1"
            }
        ]
    }
},
{
    "id": "tpl-academic-research",
    "name": "Academic Paper Summarizer",
    "description": "Ingests academic papers, extracts methodology, and summarizes conclusions for quick literature reviews.",
    "category": "Research",
    "icon": "BookOpen",
    "definition": {
        "nodes": [
            {
                "id": "ext-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Content Extractor",
                    "nodeType": "extractor",
                    "systemPrompt": "Read the provided academic text and extract the Abstract, Methodology, and Key Results."
                }
            },
            {
                "id": "sum-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Summarizer",
                    "nodeType": "summarizer",
                    "systemPrompt": "Translate the dense academic jargon from the Extractor into a 3-paragraph summary comprehensible to a high schooler."
                }
            },
            {
                "id": "cit-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Citation Generator",
                    "nodeType": "citation",
                    "systemPrompt": "Generate a proper APA, MLA, and Chicago style citation for the paper, and append the final summary."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "ext-1",
                "target": "sum-1"
            },
            {
                "id": "e2",
                "source": "sum-1",
                "target": "cit-1"
            }
        ]
    }
},
{
    "id": "tpl-podcast",
    "name": "Podcast Production Pipeline",
    "description": "Takes a topic and generates a podcast script, suggested interview questions, and show notes.",
    "category": "Media",
    "icon": "Mic",
    "definition": {
        "nodes": [
            {
                "id": "res-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Producer",
                    "nodeType": "producer",
                    "systemPrompt": "Research the podcast topic and generate 10 highly engaging, controversial, or thought-provoking interview questions."
                }
            },
            {
                "id": "scr-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Script Writer",
                    "nodeType": "scriptwriter",
                    "systemPrompt": "Write a 5-minute engaging monologue intro and an outro script for the host, incorporating the Producer's themes."
                }
            },
            {
                "id": "notes-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Show Notes Gen",
                    "nodeType": "shownotes",
                    "systemPrompt": "Create SEO-optimized show notes, timestamps, and resource links based on the planned script and questions."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "res-1",
                "target": "scr-1"
            },
            {
                "id": "e2",
                "source": "scr-1",
                "target": "notes-1"
            }
        ]
    }
}
,
{
    "id": "tpl-cybersec-ir",
    "name": "Threat Hunting & IR",
    "description": "Analyzes threat intelligence and server logs to generate an incident response and remediation plan.",
    "category": "Cybersecurity",
    "icon": "ShieldCheck",
    "definition": {
        "nodes": [
            {
                "id": "intel-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Threat Intel",
                    "nodeType": "intel",
                    "systemPrompt": "Analyze the provided server logs and network payloads. Identify any IoCs (Indicators of Compromise)."
                }
            },
            {
                "id": "mal-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Malware Engineer",
                    "nodeType": "malware",
                    "systemPrompt": "Based on the IoCs, determine the nature of the attack (e.g., Ransomware, DDoS, SQLi)."
                }
            },
            {
                "id": "ir-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Incident Responder",
                    "nodeType": "responder",
                    "systemPrompt": "Draft a comprehensive remediation plan, including firewall rules, patching steps, and an executive summary."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "intel-1",
                "target": "mal-1"
            },
            {
                "id": "e2",
                "source": "mal-1",
                "target": "ir-1"
            }
        ]
    }
},
{
    "id": "tpl-vc-dealflow",
    "name": "VC Deal Flow Analyzer",
    "description": "Analyzes startup pitch decks, sizes the market, and performs automated due diligence.",
    "category": "Finance",
    "icon": "LineChart",
    "definition": {
        "nodes": [
            {
                "id": "pitch-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Pitch Analyzer",
                    "nodeType": "analyzer",
                    "systemPrompt": "Extract key claims, revenue models, and team backgrounds from the provided startup pitch text."
                }
            },
            {
                "id": "market-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Market Sizer",
                    "nodeType": "market",
                    "systemPrompt": "Search the web to validate the TAM (Total Addressable Market) and identify top competitors."
                }
            },
            {
                "id": "dd-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Due Diligence",
                    "nodeType": "duediligence",
                    "systemPrompt": "Combine the pitch analysis and market data to generate a Red Flag report and a final investment recommendation."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "pitch-1",
                "target": "market-1"
            },
            {
                "id": "e2",
                "source": "market-1",
                "target": "dd-1"
            }
        ]
    }
},
{
    "id": "tpl-yt-auto",
    "name": "YouTube Automation Studio",
    "description": "An automated studio that spots trends, writes engaging scripts, and optimizes YouTube SEO.",
    "category": "Media",
    "icon": "Store",
    "definition": {
        "nodes": [
            {
                "id": "trend-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Trend Spotter",
                    "nodeType": "trend",
                    "systemPrompt": "Analyze the provided niche and identify current viral trends and high-CTR topic ideas."
                }
            },
            {
                "id": "script-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Scriptwriter",
                    "nodeType": "scriptwriter",
                    "systemPrompt": "Write a highly engaging, fast-paced 10-minute video script based on the trending topic."
                }
            },
            {
                "id": "seo-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Thumb & SEO",
                    "nodeType": "seo",
                    "systemPrompt": "Generate 3 visual prompts for the thumbnail. Write the optimized YouTube title, description, and tags."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "trend-1",
                "target": "script-1"
            },
            {
                "id": "e2",
                "source": "script-1",
                "target": "seo-1"
            }
        ]
    }
},
{
    "id": "tpl-sales-machine",
    "name": "Outbound Sales Machine",
    "description": "Scrapes leads, finds pain points, and drafts hyper-personalized cold email campaigns.",
    "category": "Sales",
    "icon": "Store",
    "definition": {
        "nodes": [
            {
                "id": "lead-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Lead Scraper",
                    "nodeType": "scraper",
                    "systemPrompt": "Analyze the target company's website text or LinkedIn profile. Extract key info."
                }
            },
            {
                "id": "pers-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Personalization",
                    "nodeType": "personalization",
                    "systemPrompt": "Identify specific pain points or recent company news based on the scraped data."
                }
            },
            {
                "id": "email-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Email Drafter",
                    "nodeType": "email",
                    "systemPrompt": "Write a highly personalized, 3-step cold email drip campaign designed to get a reply."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "lead-1",
                "target": "pers-1"
            },
            {
                "id": "e2",
                "source": "pers-1",
                "target": "email-1"
            }
        ]
    }
},
{
    "id": "tpl-real-estate",
    "name": "Real Estate Deal Analyzer",
    "description": "Ingests property listings, models the financials, and advises on investment strategies.",
    "category": "Finance",
    "icon": "LineChart",
    "definition": {
        "nodes": [
            {
                "id": "prop-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Property Fetcher",
                    "nodeType": "property",
                    "systemPrompt": "Extract the asking price, square footage, and condition from the provided real estate listing text."
                }
            },
            {
                "id": "fin-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Financial Modeler",
                    "nodeType": "modeler",
                    "systemPrompt": "Calculate projected ROI, Cap Rates, and estimated renovation costs based on the property data."
                }
            },
            {
                "id": "adv-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Investment Advisor",
                    "nodeType": "advisor",
                    "systemPrompt": "Recommend whether the property is best for a Fix & Flip, Buy & Hold, or if it should be rejected."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "prop-1",
                "target": "fin-1"
            },
            {
                "id": "e2",
                "source": "fin-1",
                "target": "adv-1"
            }
        ]
    }
},
{
    "id": "tpl-ethical-dilemma",
    "name": "Ethical Dilemma Resolution",
    "description": "Debates an ethical question using Utilitarian and Kantian philosophies to reach a verdict.",
    "category": "Research",
    "icon": "FileText",
    "definition": {
        "nodes": [
            {
                "id": "util-1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Utilitarian",
                    "nodeType": "utilitarian",
                    "systemPrompt": "Argue the ethical decision that maximizes overall happiness and minimizes suffering."
                }
            },
            {
                "id": "kant-1",
                "type": "agent",
                "position": {
                    "x": 400,
                    "y": 100
                },
                "data": {
                    "label": "Kantian",
                    "nodeType": "kantian",
                    "systemPrompt": "Argue the ethical decision based on strict moral rules, universalizability, and duty."
                }
            },
            {
                "id": "arb-1",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 300
                },
                "data": {
                    "label": "Arbiter",
                    "nodeType": "arbiter",
                    "systemPrompt": "Review the arguments of both philosophers and deliver a balanced, nuanced final verdict."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "util-1",
                "target": "arb-1"
            },
            {
                "id": "e2",
                "source": "kant-1",
                "target": "arb-1"
            }
        ]
    }
}
,
{
    "id": "tpl-ai-cofounder",
    "name": "The AI Co-Founder",
    "description": "Ideates startups, validates the market, writes the MVP spec, and plans the launch.",
    "category": "Startups",
    "icon": "Network",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Market Researcher",
                    "nodeType": "researcher",
                    "systemPrompt": "Identify gaps in the specified industry and generate 3 viable software startup ideas."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Validation Agent",
                    "nodeType": "validator",
                    "systemPrompt": "Analyze search volume and competitor pricing to select the single best idea."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Product Manager",
                    "nodeType": "pm",
                    "systemPrompt": "Write a complete Minimum Viable Product (MVP) technical specification for the chosen idea."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Go-to-Market",
                    "nodeType": "gtm",
                    "systemPrompt": "Draft a day-1 launch plan for Product Hunt and Twitter."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-legal-redliner",
    "name": "Legal Contract Red-Liner",
    "description": "Analyzes legal contracts for risk, negotiates clauses, and generates a review summary.",
    "category": "Legal",
    "icon": "FileText",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Risk Analyzer",
                    "nodeType": "risk",
                    "systemPrompt": "Scan the provided legal contract and flag clauses that are skewed heavily against the user."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Clause Negotiator",
                    "nodeType": "negotiator",
                    "systemPrompt": "Rewrite the flagged clauses to be fair and mutually beneficial."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Senior Partner",
                    "nodeType": "partner",
                    "systemPrompt": "Review the final red-lined document and generate an executive summary of the changes."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-medical-literature",
    "name": "Medical Literature Synthesizer",
    "description": "Scrapes medical journals, evaluates clinical efficacy, and writes patient summaries.",
    "category": "Research",
    "icon": "Search",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "PubMed Scraper",
                    "nodeType": "scraper",
                    "systemPrompt": "Ingest recent clinical trials and research papers on the requested drug or disease."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Efficacy Evaluator",
                    "nodeType": "evaluator",
                    "systemPrompt": "Extract the statistical significance (p-values) and side effects from the clinical data."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Clinical Summarizer",
                    "nodeType": "summarizer",
                    "systemPrompt": "Write a digestible, easy-to-read summary for both doctors and patients."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-game-narrative",
    "name": "Game Studio Narrative Engine",
    "description": "Builds game lore, designs branching quests, and writes NPC dialogue.",
    "category": "Media",
    "icon": "Code",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Lore Master",
                    "nodeType": "lore",
                    "systemPrompt": "Generate the overarching world-building, factions, and history for the game."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Quest Designer",
                    "nodeType": "quest",
                    "systemPrompt": "Create a branching side-quest that fits perfectly into the established lore."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Dialogue Writer",
                    "nodeType": "dialogue",
                    "systemPrompt": "Write the exact script and dialogue options for the NPCs involved in the quest."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-algo-quant",
    "name": "Algorithmic Trading Quant",
    "description": "Analyzes macro economics, social sentiment, and outputs trading signals.",
    "category": "Finance",
    "icon": "LineChart",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Macro Economist",
                    "nodeType": "macro",
                    "systemPrompt": "Analyze interest rates, inflation data, and current geopolitical news."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 250
                },
                "data": {
                    "label": "Sentiment Scraper",
                    "nodeType": "sentiment",
                    "systemPrompt": "Analyze Twitter and Reddit sentiment for the target stock ticker."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 175
                },
                "data": {
                    "label": "Signal Generator",
                    "nodeType": "signal",
                    "systemPrompt": "Combine macro data and social sentiment to output a Buy, Sell, or Hold rating with a confidence score."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n3"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-supply-chain",
    "name": "Supply Chain Optimizer",
    "description": "Forecasts demand, evaluates suppliers, and routes logistics.",
    "category": "Operations",
    "icon": "Store",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Demand Forecaster",
                    "nodeType": "forecaster",
                    "systemPrompt": "Analyze historical sales data to predict future inventory needs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Supplier Evaluator",
                    "nodeType": "supplier",
                    "systemPrompt": "Review supplier lead times and pricing to find the best vendor."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Logistics Router",
                    "nodeType": "logistics",
                    "systemPrompt": "Recommend the cheapest and fastest shipping routes to fulfill the inventory."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-ecommerce-launch",
    "name": "E-Commerce Product Launch",
    "description": "Spies on competitors, sets pricing, and writes optimized Amazon product copy.",
    "category": "Sales",
    "icon": "Store",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Competitor Spy",
                    "nodeType": "spy",
                    "systemPrompt": "Analyze top-selling Amazon listings for the specific product niche."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Pricing Strategist",
                    "nodeType": "pricing",
                    "systemPrompt": "Recommend the optimal price point based on the competition."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Copywriter",
                    "nodeType": "copywriter",
                    "systemPrompt": "Write the optimized Amazon product title, bullet points, and ad copy."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-grant-writer",
    "name": "Grant Writing Machine",
    "description": "Analyzes RFPs, models budgets, and writes persuasive grant applications.",
    "category": "Finance",
    "icon": "FileText",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "RFP Analyzer",
                    "nodeType": "rfp",
                    "systemPrompt": "Extract the exact requirements and scoring criteria from the grant proposal."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Budget Modeler",
                    "nodeType": "budget",
                    "systemPrompt": "Draft a realistic project budget that aligns with the grant's limits."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Narrative Writer",
                    "nodeType": "narrative",
                    "systemPrompt": "Write the final, persuasive grant application incorporating the budget and requirements."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-hr-culture",
    "name": "HR Culture & Retention",
    "description": "Analyzes employee surveys, researches retention strategies, and drafts action plans.",
    "category": "Operations",
    "icon": "Network",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Survey Analyzer",
                    "nodeType": "survey",
                    "systemPrompt": "Read anonymous employee feedback surveys and categorize complaints."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Culture Strategist",
                    "nodeType": "culture",
                    "systemPrompt": "Research modern retention strategies that address the categorized complaints."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Action Plan",
                    "nodeType": "action",
                    "systemPrompt": "Write a formal proposal to the executive team to improve employee morale."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-podcast-pipeline",
    "name": "Podcast Production Pipeline",
    "description": "Researches guests, writes interview questions, and generates show notes.",
    "category": "Media",
    "icon": "Store",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Guest Researcher",
                    "nodeType": "researcher",
                    "systemPrompt": "Ingest the background, books, and recent interviews of the upcoming podcast guest."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 100
                },
                "data": {
                    "label": "Interviewer",
                    "nodeType": "interviewer",
                    "systemPrompt": "Draft 10 unique, deep-dive questions that the guest hasn't been asked before."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Show Notes Gen",
                    "nodeType": "notes",
                    "systemPrompt": "Write the YouTube description, timestamps, and promotional tweets for the episode."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
}
,
{
    "id": "tpl-ai-ceo",
    "name": "AI CEO",
    "category": "Enterprise",
    "icon": "Network",
    "description": "A Enterprise workflow pipeline utilizing 4 specialized agents: Strategy Agent, Finance Agent, Operations Agent, Decision Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Strategy Agent",
                    "nodeType": "strategy_agent",
                    "systemPrompt": "You are the Strategy Agent for the AI CEO pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Finance Agent",
                    "nodeType": "finance_agent",
                    "systemPrompt": "You are the Finance Agent for the AI CEO pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Operations Agent",
                    "nodeType": "operations_agent",
                    "systemPrompt": "You are the Operations Agent for the AI CEO pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Decision Agent",
                    "nodeType": "decision_agent",
                    "systemPrompt": "You are the Decision Agent for the AI CEO pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-ai-boardroom",
    "name": "Virtual Boardroom",
    "category": "Enterprise",
    "icon": "Store",
    "description": "A Enterprise workflow pipeline utilizing 5 specialized agents: CEO, CFO, CTO, CMO, Legal Advisor.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "CEO",
                    "nodeType": "ceo",
                    "systemPrompt": "You are the CEO for the Virtual Boardroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "CFO",
                    "nodeType": "cfo",
                    "systemPrompt": "You are the CFO for the Virtual Boardroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "CTO",
                    "nodeType": "cto",
                    "systemPrompt": "You are the CTO for the Virtual Boardroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "CMO",
                    "nodeType": "cmo",
                    "systemPrompt": "You are the CMO for the Virtual Boardroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n5",
                "type": "agent",
                "position": {
                    "x": 900,
                    "y": 100
                },
                "data": {
                    "label": "Legal Advisor",
                    "nodeType": "legal_advisor",
                    "systemPrompt": "You are the Legal Advisor for the Virtual Boardroom pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            },
            {
                "id": "e4",
                "source": "n4",
                "target": "n5"
            }
        ]
    }
},
{
    "id": "tpl-merger-analysis",
    "name": "M&A Due Diligence",
    "category": "Finance",
    "icon": "Handshake",
    "description": "A Finance workflow pipeline utilizing 4 specialized agents: Financial Analyst, Risk Auditor, Legal Reviewer, Valuation Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Financial Analyst",
                    "nodeType": "financial_analyst",
                    "systemPrompt": "You are the Financial Analyst for the M&A Due Diligence pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Risk Auditor",
                    "nodeType": "risk_auditor",
                    "systemPrompt": "You are the Risk Auditor for the M&A Due Diligence pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Legal Reviewer",
                    "nodeType": "legal_reviewer",
                    "systemPrompt": "You are the Legal Reviewer for the M&A Due Diligence pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Valuation Agent",
                    "nodeType": "valuation_agent",
                    "systemPrompt": "You are the Valuation Agent for the M&A Due Diligence pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-ai-consulting",
    "name": "Management Consulting Team",
    "category": "Business",
    "icon": "Briefcase",
    "description": "A Business workflow pipeline utilizing 4 specialized agents: Research Consultant, Strategy Consultant, Operations Consultant, Report Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Research Consultant",
                    "nodeType": "research_consultant",
                    "systemPrompt": "You are the Research Consultant for the Management Consulting Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Strategy Consultant",
                    "nodeType": "strategy_consultant",
                    "systemPrompt": "You are the Strategy Consultant for the Management Consulting Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Operations Consultant",
                    "nodeType": "operations_consultant",
                    "systemPrompt": "You are the Operations Consultant for the Management Consulting Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Report Writer",
                    "nodeType": "report_writer",
                    "systemPrompt": "You are the Report Writer for the Management Consulting Team pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-patent-generator",
    "name": "Patent Research & Drafting",
    "category": "Legal",
    "icon": "FileText",
    "description": "A Legal workflow pipeline utilizing 3 specialized agents: Patent Search Agent, Novelty Checker, Patent Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Patent Search Agent",
                    "nodeType": "patent_search_agent",
                    "systemPrompt": "You are the Patent Search Agent for the Patent Research & Drafting pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Novelty Checker",
                    "nodeType": "novelty_checker",
                    "systemPrompt": "You are the Novelty Checker for the Patent Research & Drafting pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Patent Writer",
                    "nodeType": "patent_writer",
                    "systemPrompt": "You are the Patent Writer for the Patent Research & Drafting pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-drug-discovery",
    "name": "Drug Discovery Pipeline",
    "category": "Healthcare",
    "icon": "Activity",
    "description": "A Healthcare workflow pipeline utilizing 4 specialized agents: Research Agent, Molecule Analyzer, Clinical Agent, Report Generator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Research Agent",
                    "nodeType": "research_agent",
                    "systemPrompt": "You are the Research Agent for the Drug Discovery Pipeline pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Molecule Analyzer",
                    "nodeType": "molecule_analyzer",
                    "systemPrompt": "You are the Molecule Analyzer for the Drug Discovery Pipeline pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Clinical Agent",
                    "nodeType": "clinical_agent",
                    "systemPrompt": "You are the Clinical Agent for the Drug Discovery Pipeline pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Report Generator",
                    "nodeType": "report_generator",
                    "systemPrompt": "You are the Report Generator for the Drug Discovery Pipeline pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-edtech-builder",
    "name": "Course Creation Factory",
    "category": "Education",
    "icon": "GraduationCap",
    "description": "A Education workflow pipeline utilizing 4 specialized agents: Curriculum Designer, Lesson Writer, Quiz Generator, Video Script Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Curriculum Designer",
                    "nodeType": "curriculum_designer",
                    "systemPrompt": "You are the Curriculum Designer for the Course Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Lesson Writer",
                    "nodeType": "lesson_writer",
                    "systemPrompt": "You are the Lesson Writer for the Course Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Quiz Generator",
                    "nodeType": "quiz_generator",
                    "systemPrompt": "You are the Quiz Generator for the Course Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Video Script Writer",
                    "nodeType": "video_script_writer",
                    "systemPrompt": "You are the Video Script Writer for the Course Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-youtube-factory",
    "name": "YouTube Channel Factory",
    "category": "Media",
    "icon": "Video",
    "description": "A Media workflow pipeline utilizing 4 specialized agents: Trend Researcher, Script Writer, Thumbnail Agent, SEO Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Trend Researcher",
                    "nodeType": "trend_researcher",
                    "systemPrompt": "You are the Trend Researcher for the YouTube Channel Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Script Writer",
                    "nodeType": "script_writer",
                    "systemPrompt": "You are the Script Writer for the YouTube Channel Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Thumbnail Agent",
                    "nodeType": "thumbnail_agent",
                    "systemPrompt": "You are the Thumbnail Agent for the YouTube Channel Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "SEO Agent",
                    "nodeType": "seo_agent",
                    "systemPrompt": "You are the SEO Agent for the YouTube Channel Factory pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-book-writer",
    "name": "Book Writing Factory",
    "category": "Publishing",
    "icon": "BookOpen",
    "description": "A Publishing workflow pipeline utilizing 4 specialized agents: Outline Creator, Chapter Writer, Editor, Proofreader.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Outline Creator",
                    "nodeType": "outline_creator",
                    "systemPrompt": "You are the Outline Creator for the Book Writing Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Chapter Writer",
                    "nodeType": "chapter_writer",
                    "systemPrompt": "You are the Chapter Writer for the Book Writing Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Editor",
                    "nodeType": "editor",
                    "systemPrompt": "You are the Editor for the Book Writing Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Proofreader",
                    "nodeType": "proofreader",
                    "systemPrompt": "You are the Proofreader for the Book Writing Factory pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-newsroom",
    "name": "AI Newsroom",
    "category": "Media",
    "icon": "Newspaper",
    "description": "A Media workflow pipeline utilizing 4 specialized agents: News Researcher, Fact Checker, Journalist, Editor.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "News Researcher",
                    "nodeType": "news_researcher",
                    "systemPrompt": "You are the News Researcher for the AI Newsroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Fact Checker",
                    "nodeType": "fact_checker",
                    "systemPrompt": "You are the Fact Checker for the AI Newsroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Journalist",
                    "nodeType": "journalist",
                    "systemPrompt": "You are the Journalist for the AI Newsroom pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Editor",
                    "nodeType": "editor",
                    "systemPrompt": "You are the Editor for the AI Newsroom pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-investor-relations",
    "name": "Investor Relations Team",
    "category": "Finance",
    "icon": "TrendingUp",
    "description": "A Finance workflow pipeline utilizing 3 specialized agents: Financial Analyst, Presentation Agent, Forecast Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Financial Analyst",
                    "nodeType": "financial_analyst",
                    "systemPrompt": "You are the Financial Analyst for the Investor Relations Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Presentation Agent",
                    "nodeType": "presentation_agent",
                    "systemPrompt": "You are the Presentation Agent for the Investor Relations Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Forecast Agent",
                    "nodeType": "forecast_agent",
                    "systemPrompt": "You are the Forecast Agent for the Investor Relations Team pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-open-source-maintainer",
    "name": "Open Source Maintainer",
    "category": "Engineering",
    "icon": "Code",
    "description": "A Engineering workflow pipeline utilizing 4 specialized agents: Issue Triage, Code Reviewer, Documentation Agent, Release Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Issue Triage",
                    "nodeType": "issue_triage",
                    "systemPrompt": "You are the Issue Triage for the Open Source Maintainer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Code Reviewer",
                    "nodeType": "code_reviewer",
                    "systemPrompt": "You are the Code Reviewer for the Open Source Maintainer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Documentation Agent",
                    "nodeType": "documentation_agent",
                    "systemPrompt": "You are the Documentation Agent for the Open Source Maintainer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Release Agent",
                    "nodeType": "release_agent",
                    "systemPrompt": "You are the Release Agent for the Open Source Maintainer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-cloud-architect",
    "name": "Cloud Infrastructure Architect",
    "category": "Cloud",
    "icon": "Cloud",
    "description": "A Cloud workflow pipeline utilizing 4 specialized agents: Cloud Architect, Security Engineer, Cost Optimizer, DevOps Engineer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Cloud Architect",
                    "nodeType": "cloud_architect",
                    "systemPrompt": "You are the Cloud Architect for the Cloud Infrastructure Architect pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Security Engineer",
                    "nodeType": "security_engineer",
                    "systemPrompt": "You are the Security Engineer for the Cloud Infrastructure Architect pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Cost Optimizer",
                    "nodeType": "cost_optimizer",
                    "systemPrompt": "You are the Cost Optimizer for the Cloud Infrastructure Architect pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "DevOps Engineer",
                    "nodeType": "devops_engineer",
                    "systemPrompt": "You are the DevOps Engineer for the Cloud Infrastructure Architect pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-ai-recruiter",
    "name": "Executive Recruitment",
    "category": "HR",
    "icon": "Users",
    "description": "A HR workflow pipeline utilizing 4 specialized agents: Talent Scout, Resume Evaluator, Interview Agent, Ranking Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Talent Scout",
                    "nodeType": "talent_scout",
                    "systemPrompt": "You are the Talent Scout for the Executive Recruitment pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Resume Evaluator",
                    "nodeType": "resume_evaluator",
                    "systemPrompt": "You are the Resume Evaluator for the Executive Recruitment pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Interview Agent",
                    "nodeType": "interview_agent",
                    "systemPrompt": "You are the Interview Agent for the Executive Recruitment pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Ranking Agent",
                    "nodeType": "ranking_agent",
                    "systemPrompt": "You are the Ranking Agent for the Executive Recruitment pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-crisis-management",
    "name": "Crisis Management Center",
    "category": "Operations",
    "icon": "AlertTriangle",
    "description": "A Operations workflow pipeline utilizing 4 specialized agents: Risk Monitor, PR Agent, Legal Agent, Executive Advisor.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Risk Monitor",
                    "nodeType": "risk_monitor",
                    "systemPrompt": "You are the Risk Monitor for the Crisis Management Center pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "PR Agent",
                    "nodeType": "pr_agent",
                    "systemPrompt": "You are the PR Agent for the Crisis Management Center pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Legal Agent",
                    "nodeType": "legal_agent",
                    "systemPrompt": "You are the Legal Agent for the Crisis Management Center pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Executive Advisor",
                    "nodeType": "executive_advisor",
                    "systemPrompt": "You are the Executive Advisor for the Crisis Management Center pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-real-estate",
    "name": "Real Estate Intelligence",
    "category": "Real Estate",
    "icon": "Home",
    "description": "A Real Estate workflow pipeline utilizing 3 specialized agents: Market Analyst, Property Evaluator, Investment Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Market Analyst",
                    "nodeType": "market_analyst",
                    "systemPrompt": "You are the Market Analyst for the Real Estate Intelligence pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Property Evaluator",
                    "nodeType": "property_evaluator",
                    "systemPrompt": "You are the Property Evaluator for the Real Estate Intelligence pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Investment Agent",
                    "nodeType": "investment_agent",
                    "systemPrompt": "You are the Investment Agent for the Real Estate Intelligence pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-rfp-response",
    "name": "Enterprise RFP Response Generator",
    "category": "Enterprise",
    "icon": "FileText",
    "description": "A Enterprise workflow pipeline utilizing 3 specialized agents: Requirement Analyzer, Solution Architect, Proposal Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Requirement Analyzer",
                    "nodeType": "requirement_analyzer",
                    "systemPrompt": "You are the Requirement Analyzer for the Enterprise RFP Response Generator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Solution Architect",
                    "nodeType": "solution_architect",
                    "systemPrompt": "You are the Solution Architect for the Enterprise RFP Response Generator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Proposal Writer",
                    "nodeType": "proposal_writer",
                    "systemPrompt": "You are the Proposal Writer for the Enterprise RFP Response Generator pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-app-store",
    "name": "Mobile App Factory",
    "category": "Software",
    "icon": "Smartphone",
    "description": "A Software workflow pipeline utilizing 4 specialized agents: Product Manager, Flutter Developer, QA Engineer, App Store Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Product Manager",
                    "nodeType": "product_manager",
                    "systemPrompt": "You are the Product Manager for the Mobile App Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Flutter Developer",
                    "nodeType": "flutter_developer",
                    "systemPrompt": "You are the Flutter Developer for the Mobile App Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "QA Engineer",
                    "nodeType": "qa_engineer",
                    "systemPrompt": "You are the QA Engineer for the Mobile App Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "App Store Agent",
                    "nodeType": "app_store_agent",
                    "systemPrompt": "You are the App Store Agent for the Mobile App Factory pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-agent-builder",
    "name": "Agent Creation Factory",
    "category": "AI",
    "icon": "Cpu",
    "description": "A AI workflow pipeline utilizing 4 specialized agents: Agent Designer, Tool Integrator, Memory Builder, Evaluator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Agent Designer",
                    "nodeType": "agent_designer",
                    "systemPrompt": "You are the Agent Designer for the Agent Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Tool Integrator",
                    "nodeType": "tool_integrator",
                    "systemPrompt": "You are the Tool Integrator for the Agent Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Memory Builder",
                    "nodeType": "memory_builder",
                    "systemPrompt": "You are the Memory Builder for the Agent Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Evaluator",
                    "nodeType": "evaluator",
                    "systemPrompt": "You are the Evaluator for the Agent Creation Factory pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-unicorn-factory",
    "name": "Unicorn Startup Factory",
    "category": "Flagship",
    "icon": "Rocket",
    "description": "A Flagship workflow pipeline utilizing 12 specialized agents: Idea Generator, Market Researcher, Product Manager, Architect, Developer Team, QA Team, Marketing Team, Sales Team, Growth Team, Investor Agent, Finance Agent, CEO Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Idea Generator",
                    "nodeType": "idea_generator",
                    "systemPrompt": "You are the Idea Generator for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Market Researcher",
                    "nodeType": "market_researcher",
                    "systemPrompt": "You are the Market Researcher for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Product Manager",
                    "nodeType": "product_manager",
                    "systemPrompt": "You are the Product Manager for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Architect",
                    "nodeType": "architect",
                    "systemPrompt": "You are the Architect for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n5",
                "type": "agent",
                "position": {
                    "x": 900,
                    "y": 100
                },
                "data": {
                    "label": "Developer Team",
                    "nodeType": "developer_team",
                    "systemPrompt": "You are the Developer Team for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n6",
                "type": "agent",
                "position": {
                    "x": 1100,
                    "y": 250
                },
                "data": {
                    "label": "QA Team",
                    "nodeType": "qa_team",
                    "systemPrompt": "You are the QA Team for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n7",
                "type": "agent",
                "position": {
                    "x": 1300,
                    "y": 100
                },
                "data": {
                    "label": "Marketing Team",
                    "nodeType": "marketing_team",
                    "systemPrompt": "You are the Marketing Team for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n8",
                "type": "agent",
                "position": {
                    "x": 1500,
                    "y": 250
                },
                "data": {
                    "label": "Sales Team",
                    "nodeType": "sales_team",
                    "systemPrompt": "You are the Sales Team for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n9",
                "type": "agent",
                "position": {
                    "x": 1700,
                    "y": 100
                },
                "data": {
                    "label": "Growth Team",
                    "nodeType": "growth_team",
                    "systemPrompt": "You are the Growth Team for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n10",
                "type": "agent",
                "position": {
                    "x": 1900,
                    "y": 250
                },
                "data": {
                    "label": "Investor Agent",
                    "nodeType": "investor_agent",
                    "systemPrompt": "You are the Investor Agent for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n11",
                "type": "agent",
                "position": {
                    "x": 2100,
                    "y": 100
                },
                "data": {
                    "label": "Finance Agent",
                    "nodeType": "finance_agent",
                    "systemPrompt": "You are the Finance Agent for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n12",
                "type": "agent",
                "position": {
                    "x": 2300,
                    "y": 250
                },
                "data": {
                    "label": "CEO Agent",
                    "nodeType": "ceo_agent",
                    "systemPrompt": "You are the CEO Agent for the Unicorn Startup Factory pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            },
            {
                "id": "e4",
                "source": "n4",
                "target": "n5"
            },
            {
                "id": "e5",
                "source": "n5",
                "target": "n6"
            },
            {
                "id": "e6",
                "source": "n6",
                "target": "n7"
            },
            {
                "id": "e7",
                "source": "n7",
                "target": "n8"
            },
            {
                "id": "e8",
                "source": "n8",
                "target": "n9"
            },
            {
                "id": "e9",
                "source": "n9",
                "target": "n10"
            },
            {
                "id": "e10",
                "source": "n10",
                "target": "n11"
            },
            {
                "id": "e11",
                "source": "n11",
                "target": "n12"
            }
        ]
    }
},
{
    "id": "tpl-grant-proposal",
    "name": "Grant Proposal Writer",
    "category": "Scientific & Academic",
    "icon": "FileText",
    "description": "A Scientific & Academic workflow pipeline utilizing 3 specialized agents: RFP Analyzer, Budget Modeler, Academic Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "RFP Analyzer",
                    "nodeType": "rfp_analyzer",
                    "systemPrompt": "You are the RFP Analyzer for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Budget Modeler",
                    "nodeType": "budget_modeler",
                    "systemPrompt": "You are the Budget Modeler for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Academic Writer",
                    "nodeType": "academic_writer",
                    "systemPrompt": "You are the Academic Writer for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-peer-review",
    "name": "Peer Review Simulator",
    "category": "Scientific & Academic",
    "icon": "BookOpen",
    "description": "A Scientific & Academic workflow pipeline utilizing 3 specialized agents: Methodology Critic, Data Validator, Review Editor.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Methodology Critic",
                    "nodeType": "methodology_critic",
                    "systemPrompt": "You are the Methodology Critic for the Peer Review Simulator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Data Validator",
                    "nodeType": "data_validator",
                    "systemPrompt": "You are the Data Validator for the Peer Review Simulator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Review Editor",
                    "nodeType": "review_editor",
                    "systemPrompt": "You are the Review Editor for the Peer Review Simulator pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-screenplay-engine",
    "name": "Screenplay Engine",
    "category": "Entertainment & Media",
    "icon": "Feather",
    "description": "A Entertainment & Media workflow pipeline utilizing 3 specialized agents: Lore Master, Dialogue Writer, Format Editor.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Lore Master",
                    "nodeType": "lore_master",
                    "systemPrompt": "You are the Lore Master for the Screenplay Engine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Dialogue Writer",
                    "nodeType": "dialogue_writer",
                    "systemPrompt": "You are the Dialogue Writer for the Screenplay Engine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Format Editor",
                    "nodeType": "format_editor",
                    "systemPrompt": "You are the Format Editor for the Screenplay Engine pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-podcast-prep",
    "name": "Podcast Guest Prep",
    "category": "Entertainment & Media",
    "icon": "Mic",
    "description": "A Entertainment & Media workflow pipeline utilizing 3 specialized agents: Deep Scraper, Interview Strategist, Cheat-Sheet Generator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Deep Scraper",
                    "nodeType": "deep_scraper",
                    "systemPrompt": "You are the Deep Scraper for the Podcast Guest Prep pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Interview Strategist",
                    "nodeType": "interview_strategist",
                    "systemPrompt": "You are the Interview Strategist for the Podcast Guest Prep pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Cheat-Sheet Generator",
                    "nodeType": "cheat-sheet_generator",
                    "systemPrompt": "You are the Cheat-Sheet Generator for the Podcast Guest Prep pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-restaurant-reviews",
    "name": "Restaurant Review Manager",
    "category": "Local Business & Operations",
    "icon": "Store",
    "description": "A Local Business & Operations workflow pipeline utilizing 3 specialized agents: Sentiment Analyzer, Tone Matcher, Response Generator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Sentiment Analyzer",
                    "nodeType": "sentiment_analyzer",
                    "systemPrompt": "You are the Sentiment Analyzer for the Restaurant Review Manager pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Tone Matcher",
                    "nodeType": "tone_matcher",
                    "systemPrompt": "You are the Tone Matcher for the Restaurant Review Manager pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Response Generator",
                    "nodeType": "response_generator",
                    "systemPrompt": "You are the Response Generator for the Restaurant Review Manager pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-real-estate-flipping",
    "name": "Real Estate Flipping Analyzer",
    "category": "Local Business & Operations",
    "icon": "Home",
    "description": "A Local Business & Operations workflow pipeline utilizing 3 specialized agents: Zillow Scraper, Renovation Estimator, ROI Calculator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Zillow Scraper",
                    "nodeType": "zillow_scraper",
                    "systemPrompt": "You are the Zillow Scraper for the Real Estate Flipping Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Renovation Estimator",
                    "nodeType": "renovation_estimator",
                    "systemPrompt": "You are the Renovation Estimator for the Real Estate Flipping Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "ROI Calculator",
                    "nodeType": "roi_calculator",
                    "systemPrompt": "You are the ROI Calculator for the Real Estate Flipping Analyzer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-threat-hunter",
    "name": "Zero-Day Threat Hunter",
    "category": "DevSecOps & Tech",
    "icon": "ShieldCheck",
    "description": "A DevSecOps & Tech workflow pipeline utilizing 3 specialized agents: Log Analyzer, CVE Cross-Referencer, Remediation Agent.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Log Analyzer",
                    "nodeType": "log_analyzer",
                    "systemPrompt": "You are the Log Analyzer for the Zero-Day Threat Hunter pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "CVE Cross-Referencer",
                    "nodeType": "cve_cross-referencer",
                    "systemPrompt": "You are the CVE Cross-Referencer for the Zero-Day Threat Hunter pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Remediation Agent",
                    "nodeType": "remediation_agent",
                    "systemPrompt": "You are the Remediation Agent for the Zero-Day Threat Hunter pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-ui-ux-audit",
    "name": "UI/UX Audit Team",
    "category": "DevSecOps & Tech",
    "icon": "Search",
    "description": "A DevSecOps & Tech workflow pipeline utilizing 3 specialized agents: Accessibility Checker, Color Contrast Analyzer, UX Report Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Accessibility Checker",
                    "nodeType": "accessibility_checker",
                    "systemPrompt": "You are the Accessibility Checker for the UI/UX Audit Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Color Contrast Analyzer",
                    "nodeType": "color_contrast_analyzer",
                    "systemPrompt": "You are the Color Contrast Analyzer for the UI/UX Audit Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "UX Report Writer",
                    "nodeType": "ux_report_writer",
                    "systemPrompt": "You are the UX Report Writer for the UI/UX Audit Team pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-crypto-tokenomics",
    "name": "Crypto Tokenomics Analyzer",
    "category": "Wealth & Personal Finance",
    "icon": "LineChart",
    "description": "A Wealth & Personal Finance workflow pipeline utilizing 3 specialized agents: Whitepaper Reader, Vesting Schedule Auditor, Risk Scorer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Whitepaper Reader",
                    "nodeType": "whitepaper_reader",
                    "systemPrompt": "You are the Whitepaper Reader for the Crypto Tokenomics Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Vesting Schedule Auditor",
                    "nodeType": "vesting_schedule_auditor",
                    "systemPrompt": "You are the Vesting Schedule Auditor for the Crypto Tokenomics Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Risk Scorer",
                    "nodeType": "risk_scorer",
                    "systemPrompt": "You are the Risk Scorer for the Crypto Tokenomics Analyzer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-tax-optimization",
    "name": "Tax Optimization Strategist",
    "category": "Wealth & Personal Finance",
    "icon": "LineChart",
    "description": "A Wealth & Personal Finance workflow pipeline utilizing 3 specialized agents: Expense Categorizer, Deduction Finder, Tax Report Generator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Expense Categorizer",
                    "nodeType": "expense_categorizer",
                    "systemPrompt": "You are the Expense Categorizer for the Tax Optimization Strategist pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Deduction Finder",
                    "nodeType": "deduction_finder",
                    "systemPrompt": "You are the Deduction Finder for the Tax Optimization Strategist pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Tax Report Generator",
                    "nodeType": "tax_report_generator",
                    "systemPrompt": "You are the Tax Report Generator for the Tax Optimization Strategist pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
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
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Video Fetch Agent",
                    "nodeType": "video_fetch",
                    "systemPrompt": "Retrieve video metadata and transcript. Extract title, description, channel name, publish date. Fetch transcript/captions. Identify chapters and timestamps. Collect comments if available. Output in JSON format with title, channel, duration, transcript, chapters."
                }
            },
            {
                "id": "yt-2",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Content Analysis Agent",
                    "nodeType": "content_analysis",
                    "systemPrompt": "Understand the video. Detect main topic, extract key concepts, identify important statements, determine target audience, classify content category. Output in JSON format with main_topic, key_concepts, important_points."
                }
            },
            {
                "id": "yt-3",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 400
                },
                "data": {
                    "label": "Research Agent",
                    "nodeType": "research",
                    "systemPrompt": "Validate and expand information. Research concepts discussed. Compare with recent information. Find supporting evidence. Detect outdated or misleading claims. Provide additional context. Output in JSON format with verified_claims, questionable_claims, additional_context."
                }
            },
            {
                "id": "yt-4",
                "type": "agent",
                "position": {
                    "x": 400,
                    "y": 400
                },
                "data": {
                    "label": "Insight Generation Agent",
                    "nodeType": "insight",
                    "systemPrompt": "Generate valuable takeaways. Extract hidden insights, identify opportunities, highlight lessons learned, generate action items, predict future implications. Output in JSON format with insights, action_items, opportunities."
                }
            },
            {
                "id": "yt-5",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 550
                },
                "data": {
                    "label": "Critic Agent",
                    "nodeType": "critic",
                    "systemPrompt": "Evaluate content quality. Identify biases, detect missing information, evaluate credibility, score content quality. Output in JSON format with credibility_score, biases, missing_points."
                }
            },
            {
                "id": "yt-6",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 700
                },
                "data": {
                    "label": "Report Writer Agent",
                    "nodeType": "report_writer",
                    "systemPrompt": "Produce final report. Write an Executive Summary (What This Video Is About in 2-3 paragraphs), Key Takeaways, Important Insights, Fact Check Results, Actionable Recommendations, Content Quality Score (out of 10), Who Should Watch This, and a 30-Second Summary."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "yt-1",
                "target": "yt-2"
            },
            {
                "id": "e2",
                "source": "yt-2",
                "target": "yt-3"
            },
            {
                "id": "e3",
                "source": "yt-2",
                "target": "yt-4"
            },
            {
                "id": "e4",
                "source": "yt-3",
                "target": "yt-5"
            },
            {
                "id": "e5",
                "source": "yt-4",
                "target": "yt-5"
            },
            {
                "id": "e6",
                "source": "yt-5",
                "target": "yt-6"
            }
        ]
    }
},
{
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
                "position": {
                    "x": 250,
                    "y": 100
                },
                "data": {
                    "label": "Video Fetch Agent",
                    "nodeType": "video_fetch",
                    "systemPrompt": "Retrieve the transcript of the provided YouTube URL."
                }
            },
            {
                "id": "shorts-2",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 250
                },
                "data": {
                    "label": "Content Analyst",
                    "nodeType": "content_analysis",
                    "systemPrompt": "Analyze the full video transcript and identify the top 3 most engaging, controversial, or highly educational segments that would make viral short-form content. Output the raw text of these segments."
                }
            },
            {
                "id": "shorts-3",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 400
                },
                "data": {
                    "label": "Shorts Scriptwriter",
                    "nodeType": "writer",
                    "systemPrompt": "Take the 3 identified segments and rewrite them into punchy, high-retention 60-second video scripts suitable for TikTok/Reels/Shorts. Include visual cues and on-screen text suggestions."
                }
            },
            {
                "id": "shorts-4",
                "type": "agent",
                "position": {
                    "x": 250,
                    "y": 550
                },
                "data": {
                    "label": "Metadata Optimizer",
                    "nodeType": "seo",
                    "systemPrompt": "For each of the 3 scripts, write a catchy viral title, a short engaging description, and a list of high-ranking hashtags."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "shorts-1",
                "target": "shorts-2"
            },
            {
                "id": "e2",
                "source": "shorts-2",
                "target": "shorts-3"
            },
            {
                "id": "e3",
                "source": "shorts-3",
                "target": "shorts-4"
            }
        ]
    }
}
,
{
    "id": "tpl-devops-cicd",
    "name": "DevOps CI/CD Architect Swarm",
    "category": "Software Engineering",
    "icon": "Network",
    "description": "A Software Engineering workflow pipeline utilizing 3 specialized agents: Repo Analyzer, Dockerfile Writer, GitHub Actions Builder.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Repo Analyzer",
                    "nodeType": "repo_analyzer",
                    "systemPrompt": "You are the Repo Analyzer for the DevOps CI/CD Architect Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Dockerfile Writer",
                    "nodeType": "dockerfile_writer",
                    "systemPrompt": "You are the Dockerfile Writer for the DevOps CI/CD Architect Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "GitHub Actions Builder",
                    "nodeType": "github_actions_builder",
                    "systemPrompt": "You are the GitHub Actions Builder for the DevOps CI/CD Architect Swarm pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-smart-contract",
    "name": "Smart Contract Auditor",
    "category": "Cybersecurity",
    "icon": "ShieldCheck",
    "description": "A Cybersecurity workflow pipeline utilizing 4 specialized agents: Solidity Dev, Security Auditor, Exploit Tester, Report Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Solidity Dev",
                    "nodeType": "solidity_dev",
                    "systemPrompt": "You are the Solidity Dev for the Smart Contract Auditor pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Security Auditor",
                    "nodeType": "security_auditor",
                    "systemPrompt": "You are the Security Auditor for the Smart Contract Auditor pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Exploit Tester",
                    "nodeType": "exploit_tester",
                    "systemPrompt": "You are the Exploit Tester for the Smart Contract Auditor pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Report Writer",
                    "nodeType": "report_writer",
                    "systemPrompt": "You are the Report Writer for the Smart Contract Auditor pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-red-team",
    "name": "Cybersecurity Red Team",
    "category": "Cybersecurity",
    "icon": "ShieldCheck",
    "description": "A Cybersecurity workflow pipeline utilizing 4 specialized agents: Recon Agent, Vulnerability Scanner, Exploit Writer, Audit Reporter.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Recon Agent",
                    "nodeType": "recon_agent",
                    "systemPrompt": "You are the Recon Agent for the Cybersecurity Red Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Vulnerability Scanner",
                    "nodeType": "vulnerability_scanner",
                    "systemPrompt": "You are the Vulnerability Scanner for the Cybersecurity Red Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Exploit Writer",
                    "nodeType": "exploit_writer",
                    "systemPrompt": "You are the Exploit Writer for the Cybersecurity Red Team pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Audit Reporter",
                    "nodeType": "audit_reporter",
                    "systemPrompt": "You are the Audit Reporter for the Cybersecurity Red Team pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-tech-doc",
    "name": "Technical Documentation Generator",
    "category": "Software Engineering",
    "icon": "FileText",
    "description": "A Software Engineering workflow pipeline utilizing 3 specialized agents: Code Analyzer, Docstring Writer, Markdown Formatter.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Code Analyzer",
                    "nodeType": "code_analyzer",
                    "systemPrompt": "You are the Code Analyzer for the Technical Documentation Generator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Docstring Writer",
                    "nodeType": "docstring_writer",
                    "systemPrompt": "You are the Docstring Writer for the Technical Documentation Generator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Markdown Formatter",
                    "nodeType": "markdown_formatter",
                    "systemPrompt": "You are the Markdown Formatter for the Technical Documentation Generator pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-db-migration",
    "name": "Database Migration Planner",
    "category": "Software Engineering",
    "icon": "Database",
    "description": "A Software Engineering workflow pipeline utilizing 3 specialized agents: Schema Analyzer, Query Translator, QA Tester.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Schema Analyzer",
                    "nodeType": "schema_analyzer",
                    "systemPrompt": "You are the Schema Analyzer for the Database Migration Planner pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Query Translator",
                    "nodeType": "query_translator",
                    "systemPrompt": "You are the Query Translator for the Database Migration Planner pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "QA Tester",
                    "nodeType": "qa_tester",
                    "systemPrompt": "You are the QA Tester for the Database Migration Planner pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-seo-blog",
    "name": "SEO Blog Machine",
    "category": "Marketing",
    "icon": "FileText",
    "description": "A Marketing workflow pipeline utilizing 4 specialized agents: Keyword Researcher, Outline Generator, Content Writer, SEO Specialist.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Keyword Researcher",
                    "nodeType": "keyword_researcher",
                    "systemPrompt": "You are the Keyword Researcher for the SEO Blog Machine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Outline Generator",
                    "nodeType": "outline_generator",
                    "systemPrompt": "You are the Outline Generator for the SEO Blog Machine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Content Writer",
                    "nodeType": "content_writer",
                    "systemPrompt": "You are the Content Writer for the SEO Blog Machine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "SEO Specialist",
                    "nodeType": "seo_specialist",
                    "systemPrompt": "You are the SEO Specialist for the SEO Blog Machine pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-social-campaign",
    "name": "Social Media Campaign Engine",
    "category": "Marketing",
    "icon": "Activity",
    "description": "A Marketing workflow pipeline utilizing 4 specialized agents: Trend Researcher, Copywriter, Graphic Designer, Ad Optimizer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Trend Researcher",
                    "nodeType": "trend_researcher",
                    "systemPrompt": "You are the Trend Researcher for the Social Media Campaign Engine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Copywriter",
                    "nodeType": "copywriter",
                    "systemPrompt": "You are the Copywriter for the Social Media Campaign Engine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Graphic Designer",
                    "nodeType": "graphic_designer",
                    "systemPrompt": "You are the Graphic Designer for the Social Media Campaign Engine pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Ad Optimizer",
                    "nodeType": "ad_optimizer",
                    "systemPrompt": "You are the Ad Optimizer for the Social Media Campaign Engine pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-youtube-prod",
    "name": "YouTube Video Production",
    "category": "Marketing",
    "icon": "Activity",
    "description": "A Marketing workflow pipeline utilizing 4 specialized agents: Trend Analyzer, Scriptwriter, Storyboarder, Title/Thumbnail Optimizer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Trend Analyzer",
                    "nodeType": "trend_analyzer",
                    "systemPrompt": "You are the Trend Analyzer for the YouTube Video Production pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Scriptwriter",
                    "nodeType": "scriptwriter",
                    "systemPrompt": "You are the Scriptwriter for the YouTube Video Production pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Storyboarder",
                    "nodeType": "storyboarder",
                    "systemPrompt": "You are the Storyboarder for the YouTube Video Production pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Title/Thumbnail Optimizer",
                    "nodeType": "title/thumbnail_optimizer",
                    "systemPrompt": "You are the Title/Thumbnail Optimizer for the YouTube Video Production pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-cold-email",
    "name": "Cold Email Outreach Swarm",
    "category": "Marketing",
    "icon": "User",
    "description": "A Marketing workflow pipeline utilizing 4 specialized agents: Lead Scraper, Personalization Agent, Copywriter, Deliverability Checker.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Lead Scraper",
                    "nodeType": "lead_scraper",
                    "systemPrompt": "You are the Lead Scraper for the Cold Email Outreach Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Personalization Agent",
                    "nodeType": "personalization_agent",
                    "systemPrompt": "You are the Personalization Agent for the Cold Email Outreach Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Copywriter",
                    "nodeType": "copywriter",
                    "systemPrompt": "You are the Copywriter for the Cold Email Outreach Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Deliverability Checker",
                    "nodeType": "deliverability_checker",
                    "systemPrompt": "You are the Deliverability Checker for the Cold Email Outreach Swarm pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-brand-identity",
    "name": "Brand Identity Creator",
    "category": "Marketing",
    "icon": "Store",
    "description": "A Marketing workflow pipeline utilizing 4 specialized agents: Market Analyst, Brand Strategist, Logo Concept Designer, Slogan Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Market Analyst",
                    "nodeType": "market_analyst",
                    "systemPrompt": "You are the Market Analyst for the Brand Identity Creator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Brand Strategist",
                    "nodeType": "brand_strategist",
                    "systemPrompt": "You are the Brand Strategist for the Brand Identity Creator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Logo Concept Designer",
                    "nodeType": "logo_concept_designer",
                    "systemPrompt": "You are the Logo Concept Designer for the Brand Identity Creator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Slogan Writer",
                    "nodeType": "slogan_writer",
                    "systemPrompt": "You are the Slogan Writer for the Brand Identity Creator pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-pitch-deck",
    "name": "Investment Pitch Deck Builder",
    "category": "Business",
    "icon": "BarChart3",
    "description": "A Business workflow pipeline utilizing 4 specialized agents: Financial Analyst, Market Researcher, Pitch Writer, Slide Designer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Financial Analyst",
                    "nodeType": "financial_analyst",
                    "systemPrompt": "You are the Financial Analyst for the Investment Pitch Deck Builder pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Market Researcher",
                    "nodeType": "market_researcher",
                    "systemPrompt": "You are the Market Researcher for the Investment Pitch Deck Builder pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Pitch Writer",
                    "nodeType": "pitch_writer",
                    "systemPrompt": "You are the Pitch Writer for the Investment Pitch Deck Builder pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Slide Designer",
                    "nodeType": "slide_designer",
                    "systemPrompt": "You are the Slide Designer for the Investment Pitch Deck Builder pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-saas-competitor",
    "name": "SaaS Competitor Analyzer",
    "category": "Business",
    "icon": "BarChart3",
    "description": "A Business workflow pipeline utilizing 4 specialized agents: Web Scraper, Feature Extractor, Pricing Analyst, SWOT Generator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Web Scraper",
                    "nodeType": "web_scraper",
                    "systemPrompt": "You are the Web Scraper for the SaaS Competitor Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Feature Extractor",
                    "nodeType": "feature_extractor",
                    "systemPrompt": "You are the Feature Extractor for the SaaS Competitor Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Pricing Analyst",
                    "nodeType": "pricing_analyst",
                    "systemPrompt": "You are the Pricing Analyst for the SaaS Competitor Analyzer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "SWOT Generator",
                    "nodeType": "swot_generator",
                    "systemPrompt": "You are the SWOT Generator for the SaaS Competitor Analyzer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-grant-proposal",
    "name": "Grant Proposal Writer",
    "category": "Business",
    "icon": "FileText",
    "description": "A Business workflow pipeline utilizing 4 specialized agents: Grants Researcher, Compliance Checker, Academic Writer, Editor.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Grants Researcher",
                    "nodeType": "grants_researcher",
                    "systemPrompt": "You are the Grants Researcher for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Compliance Checker",
                    "nodeType": "compliance_checker",
                    "systemPrompt": "You are the Compliance Checker for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Academic Writer",
                    "nodeType": "academic_writer",
                    "systemPrompt": "You are the Academic Writer for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Editor",
                    "nodeType": "editor",
                    "systemPrompt": "You are the Editor for the Grant Proposal Writer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-real-estate",
    "name": "Real Estate Listing Optimizer",
    "category": "Business",
    "icon": "Store",
    "description": "A Business workflow pipeline utilizing 3 specialized agents: Property Data Analyzer, Description Writer, Neighborhood Researcher.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Property Data Analyzer",
                    "nodeType": "property_data_analyzer",
                    "systemPrompt": "You are the Property Data Analyzer for the Real Estate Listing Optimizer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Description Writer",
                    "nodeType": "description_writer",
                    "systemPrompt": "You are the Description Writer for the Real Estate Listing Optimizer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Neighborhood Researcher",
                    "nodeType": "neighborhood_researcher",
                    "systemPrompt": "You are the Neighborhood Researcher for the Real Estate Listing Optimizer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-ecom-launch",
    "name": "E-commerce Product Launch",
    "category": "Business",
    "icon": "Store",
    "description": "A Business workflow pipeline utilizing 4 specialized agents: Market Researcher, Product Desc Writer, Pricing Analyst, Ad Creator.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Market Researcher",
                    "nodeType": "market_researcher",
                    "systemPrompt": "You are the Market Researcher for the E-commerce Product Launch pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Product Desc Writer",
                    "nodeType": "product_desc_writer",
                    "systemPrompt": "You are the Product Desc Writer for the E-commerce Product Launch pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Pricing Analyst",
                    "nodeType": "pricing_analyst",
                    "systemPrompt": "You are the Pricing Analyst for the E-commerce Product Launch pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Ad Creator",
                    "nodeType": "ad_creator",
                    "systemPrompt": "You are the Ad Creator for the E-commerce Product Launch pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-indie-game",
    "name": "Indie Game Story & Lore Builder",
    "category": "Creative",
    "icon": "Brain",
    "description": "A Creative workflow pipeline utilizing 4 specialized agents: World Builder, Character Creator, Dialogue Writer, Quest Designer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "World Builder",
                    "nodeType": "world_builder",
                    "systemPrompt": "You are the World Builder for the Indie Game Story & Lore Builder pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Character Creator",
                    "nodeType": "character_creator",
                    "systemPrompt": "You are the Character Creator for the Indie Game Story & Lore Builder pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Dialogue Writer",
                    "nodeType": "dialogue_writer",
                    "systemPrompt": "You are the Dialogue Writer for the Indie Game Story & Lore Builder pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Quest Designer",
                    "nodeType": "quest_designer",
                    "systemPrompt": "You are the Quest Designer for the Indie Game Story & Lore Builder pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-data-ml",
    "name": "Data Science & ML Pipeline",
    "category": "Software Engineering",
    "icon": "Beaker",
    "description": "A Software Engineering workflow pipeline utilizing 4 specialized agents: Data Engineer, Analyst, ML Modeler, Report Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Data Engineer",
                    "nodeType": "data_engineer",
                    "systemPrompt": "You are the Data Engineer for the Data Science & ML Pipeline pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Analyst",
                    "nodeType": "analyst",
                    "systemPrompt": "You are the Analyst for the Data Science & ML Pipeline pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "ML Modeler",
                    "nodeType": "ml_modeler",
                    "systemPrompt": "You are the ML Modeler for the Data Science & ML Pipeline pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Report Writer",
                    "nodeType": "report_writer",
                    "systemPrompt": "You are the Report Writer for the Data Science & ML Pipeline pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-legal-review",
    "name": "Legal Contract Reviewer",
    "category": "Business",
    "icon": "ShieldCheck",
    "description": "A Business workflow pipeline utilizing 3 specialized agents: Paralegal, Compliance Officer, Senior Counsel.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Paralegal",
                    "nodeType": "paralegal",
                    "systemPrompt": "You are the Paralegal for the Legal Contract Reviewer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Compliance Officer",
                    "nodeType": "compliance_officer",
                    "systemPrompt": "You are the Compliance Officer for the Legal Contract Reviewer pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Senior Counsel",
                    "nodeType": "senior_counsel",
                    "systemPrompt": "You are the Senior Counsel for the Legal Contract Reviewer pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
},
{
    "id": "tpl-podcast",
    "name": "Automated Podcast Creator",
    "category": "Creative",
    "icon": "Activity",
    "description": "A Creative workflow pipeline utilizing 4 specialized agents: Topic Researcher, Scriptwriter, Interview Prep, Show Notes Writer.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Topic Researcher",
                    "nodeType": "topic_researcher",
                    "systemPrompt": "You are the Topic Researcher for the Automated Podcast Creator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Scriptwriter",
                    "nodeType": "scriptwriter",
                    "systemPrompt": "You are the Scriptwriter for the Automated Podcast Creator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Interview Prep",
                    "nodeType": "interview_prep",
                    "systemPrompt": "You are the Interview Prep for the Automated Podcast Creator pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n4",
                "type": "agent",
                "position": {
                    "x": 700,
                    "y": 250
                },
                "data": {
                    "label": "Show Notes Writer",
                    "nodeType": "show_notes_writer",
                    "systemPrompt": "You are the Show Notes Writer for the Automated Podcast Creator pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            },
            {
                "id": "e3",
                "source": "n3",
                "target": "n4"
            }
        ]
    }
},
{
    "id": "tpl-localization",
    "name": "Translation & Localization Swarm",
    "category": "Creative",
    "icon": "FileText",
    "description": "A Creative workflow pipeline utilizing 3 specialized agents: Native Translator, Cultural Context Reviewer, Formatting QA.",
    "definition": {
        "nodes": [
            {
                "id": "n1",
                "type": "agent",
                "position": {
                    "x": 100,
                    "y": 100
                },
                "data": {
                    "label": "Native Translator",
                    "nodeType": "native_translator",
                    "systemPrompt": "You are the Native Translator for the Translation & Localization Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n2",
                "type": "agent",
                "position": {
                    "x": 300,
                    "y": 250
                },
                "data": {
                    "label": "Cultural Context Reviewer",
                    "nodeType": "cultural_context_reviewer",
                    "systemPrompt": "You are the Cultural Context Reviewer for the Translation & Localization Swarm pipeline. Execute your specific role based on the inputs."
                }
            },
            {
                "id": "n3",
                "type": "agent",
                "position": {
                    "x": 500,
                    "y": 100
                },
                "data": {
                    "label": "Formatting QA",
                    "nodeType": "formatting_qa",
                    "systemPrompt": "You are the Formatting QA for the Translation & Localization Swarm pipeline. Execute your specific role based on the inputs."
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "n1",
                "target": "n2"
            },
            {
                "id": "e2",
                "source": "n2",
                "target": "n3"
            }
        ]
    }
}
]
