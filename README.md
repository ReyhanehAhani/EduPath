<div align="center">

# 📚 EduPath

### Multi-Agent Learning Path Optimizer

**Capstone Project · [5-Day AI Agents Intensive — Google × Kaggle](https://www.kaggle.com/competitions/5-day-ai-agents-intensive-vibecoding-course-with-google)**

[![Track](https://img.shields.io/badge/Track-Agents%20for%20Good-059669?style=for-the-badge)](https://www.kaggle.com/competitions/5-day-ai-agents-intensive-vibecoding-course-with-google)
[![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://google.github.io/adk-docs/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-8E75B2?style=for-the-badge)](https://ai.google.dev/)
[![MCP](https://img.shields.io/badge/MCP-Server-6366F1?style=for-the-badge)](https://modelcontextprotocol.io/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)

*A closed-loop AI system that analyzes lesson quality, identifies top-performing student segments, and automatically optimizes curricula — built with Google Agent Development Kit, MCP, and Gemini.*

[Quick Start](#-quick-start) · [Architecture](#-system-architecture) · [Agent Flow](#-multi-agent-workflow) · [Demo](#-how-to-use) · [Kaggle Submission](#-kaggle-submission)

</div>

---

## 🎯 Problem & Solution

Online learning platforms serve thousands of students across different **learning modes** (video, reading, interactive) and **session times** (morning, afternoon, evening). Not all content performs equally — but manually auditing lessons and adjusting curricula doesn't scale.

**EduPath** automates this with a 3-agent pipeline:

| Step | What happens |
|:----:|--------------|
| 1️⃣ | **Analyze** lesson content quality (titles, descriptions, tone, visuals) |
| 2️⃣ | **Measure** student engagement by segment (completion rate, quiz scores, time spent) |
| 3️⃣ | **Optimize** — archive weak lessons, generate new content + visuals, refine path targeting |

> 🏆 **Track:** Agents for Good — applying multi-agent AI to improve education outcomes.

---

## 🏗 System Architecture

```mermaid
flowchart TB
    subgraph UI["🖥️ Streamlit Control Center"]
        APP["app.py<br/><i>Dashboard · Launch · Reports</i>"]
    end

    subgraph ORCH["⚙️ Orchestrator Layer"]
        ORC["orchestrator.py<br/><i>Session mgmt · Guardrails · Sequencing</i>"]
        SKILL["skills/optimize_learning_path.py<br/><i>ADK Skill wrapper</i>"]
    end

    subgraph AGENTS["🤖 ADK Multi-Agent Team"]
        A1["Agent 1<br/><b>Content Analyzer</b><br/>Score lesson quality 0–100"]
        A2["Agent 2<br/><b>Learning Analytics</b><br/>Find best segments"]
        A3["Agent 3<br/><b>Curriculum Optimizer</b><br/>Archive · Create · Generate"]
    end

    subgraph DATA["💾 Data Layer"]
        MCP["MCP Server<br/><i>stdio · 6 tools</i>"]
        CSV[("CSV Stores<br/>paths · lessons · engagement")]
        IMG["generated_lessons/<br/><i>AI visual aids</i>"]
    end

    subgraph AI["☁️ Google AI"]
        GEM["Gemini 2.5 Flash<br/><i>Agent reasoning</i>"]
        IMA["Gemini Imagen<br/><i>Lesson visuals</i>"]
    end

    APP -->|"1. Trigger"| ORC
    SKILL --> ORC
    ORC -->|"2. Sequential run"| A1
    A1 --> A2
    A2 -->|"3. Guardrail check"| A3
    A1 & A2 & A3 -->|"MCP tools"| MCP
    A3 -->|"generate_and_save_lesson_image"| IMA
    A3 --> IMG
    MCP <-->|"read / write"| CSV
    A1 & A2 & A3 -.-> GEM

    style UI fill:#ECFDF5,stroke:#059669
    style AGENTS fill:#F0FDF4,stroke:#10B981
    style DATA fill:#EFF6FF,stroke:#6366F1
    style AI fill:#F5F3FF,stroke:#8B5CF6
```

---

## 🔄 Multi-Agent Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Streamlit UI
    participant Orch as Orchestrator
    participant A1 as Content Analyzer
    participant A2 as Learning Analytics
    participant A3 as Curriculum Optimizer
    participant MCP as MCP Server
    participant AI as Gemini / Imagen

    User->>UI: Select path + focus → Launch
    UI->>Orch: run_optimization_workflow(path_id)
    Orch->>Orch: reset_datasets() + API key check

    Orch->>A1: "Analyze lessons in LP001"
    A1->>MCP: get_lessons(path_id)
    MCP-->>A1: lesson JSON
    A1->>AI: Score content quality
    AI-->>A1: Analysis report
    A1-->>Orch: Content analysis

    Note over Orch: ⏳ 12s rate-limit cooldown

    Orch->>A2: "Find best segments for LP001"
    A2->>MCP: get_engagement_summary(path_id)
    MCP-->>A2: Aggregated metrics
    A2->>AI: Identify best/worst segments
    AI-->>A2: Best Segment: interactive → afternoon
    A2-->>Orch: Analytics summary

    Orch->>Orch: 🛡️ Active Lessons Guardrail<br/>(≥2 active lessons required)

    Note over Orch: ⏳ 12s rate-limit cooldown

    Orch->>A3: Content + Analytics insights
    A3->>MCP: update_lesson_status (archive)
    A3->>MCP: create_lesson (new content)
    A3->>AI: generate_and_save_lesson_image
    AI-->>A3: Lesson visual PNG
    A3->>MCP: update_path_targeting
    A3-->>Orch: Optimizer summary

    Orch-->>UI: Full result dict
    UI-->>User: 3-tab agent report + diff view
```

---

## 🧠 Agent Decision Flow

```mermaid
flowchart LR
    START([Launch Optimization]) --> RESET[Reset datasets<br/>to baseline]
    RESET --> KEY{API key<br/>valid?}
    KEY -->|No| ABORT1[Return error message]
    KEY -->|Yes| A1[Agent 1:<br/>Content Analyzer]

    A1 --> COOL1[12s cooldown]
    COOL1 --> A2[Agent 2:<br/>Learning Analytics]

    A2 --> GUARD{Active lessons<br/>> 1?}
    GUARD -->|No| ABORT2[Guardrail abort<br/>Keep path intact]
    GUARD -->|Yes| COOL2[12s cooldown]
    COOL2 --> A3[Agent 3:<br/>Curriculum Optimizer]

    A3 --> ACT1[Archive weakest lesson]
    ACT1 --> ACT2[Create optimized lesson]
    ACT2 --> ACT3[Generate visual aid]
    ACT3 --> ACT4[Update path targeting]
    ACT4 --> DONE([Return results])

    style START fill:#059669,color:#fff
    style DONE fill:#059669,color:#fff
    style ABORT1 fill:#FEE2E2,stroke:#EF4444
    style ABORT2 fill:#FEF3C7,stroke:#F59E0B
    style GUARD fill:#DBEAFE,stroke:#3B82F6
```

### Optimization focus by objective

```mermaid
flowchart TD
    OBJ{Path Objective?}
    OBJ -->|mastery| M["Prioritize:<br/>quiz_score_avg × completion_rate"]
    OBJ -->|engagement| E["Prioritize:<br/>time_spent_hours + completion_rate"]
    OBJ -->|completion| C["Prioritize:<br/>completion_rate + views"]

    M --> SEG[Select Best Segment]
    E --> SEG
    C --> SEG
    SEG --> TARGET["update_path_targeting<br/>(learning_mode, session_time)"]

    style OBJ fill:#ECFDF5,stroke:#059669
    style SEG fill:#059669,color:#fff
```

---

## 📊 Sample Analytics

Real engagement data from **Python Fundamentals (LP001)** — aggregated across 30 days:

<p align="center">
  <img src="docs/assets/engagement_by_segment.png" alt="Completion rate by learning mode and session time" width="700"/>
</p>

<p align="center">
  <img src="docs/assets/top_segments_metrics.png" alt="Top 3 segment metrics" width="700"/>
</p>

> **Insight:** Interactive lessons in the afternoon consistently outperform other segments — the Learning Analytics agent uses this to recommend targeting updates.

### Agent pipeline timing

<p align="center">
  <img src="docs/assets/agent_pipeline_timeline.png" alt="Multi-agent pipeline execution timeline" width="650"/>
</p>

---

## 🗄 Data Model

```mermaid
erDiagram
    LEARNING_PATHS ||--o{ LESSONS : contains
    LESSONS ||--o{ LESSON_ENGAGEMENT : tracks
    LEARNING_PATHS ||--o{ CHANGE_LOG : logs

    LEARNING_PATHS {
        string path_id PK
        string name
        string objective
        string platform
        int total_students
        string learning_mode
        string session_time
        string status
    }

    LESSONS {
        string lesson_id PK
        string path_id FK
        string title
        string description
        string lesson_format
        int duration_min
        string status
        string content_tone
        string visual_style
    }

    LESSON_ENGAGEMENT {
        string engagement_id PK
        string lesson_id FK
        string path_id FK
        date date
        string learning_mode
        string session_time
        int views
        int completions
        float quiz_score_avg
        float time_spent_hours
    }

    CHANGE_LOG {
        string log_id PK
        string path_id FK
        string change_type
        string target_id
        string details
        datetime timestamp
    }
```

---

## 🔧 MCP Server Tools

The MCP server (`mcp_server/server.py`) exposes 6 tools over **stdio transport**:

| Tool | Description | Agent(s) |
|------|-------------|----------|
| `get_learning_paths` | List all learning paths with metadata | All |
| `get_lessons` | Fetch lessons, optionally filtered by `path_id` | 1, 3 |
| `get_engagement_summary` | Aggregate metrics by `learning_mode` × `session_time` | 2 |
| `update_lesson_status` | Set lesson to `active` or `archived` | 3 |
| `create_lesson` | Insert a new optimized lesson | 3 |
| `update_path_targeting` | Narrow path to best-performing segment | 3 |

```mermaid
graph LR
    subgraph Agents
        A1[Content Analyzer]
        A2[Learning Analytics]
        A3[Curriculum Optimizer]
    end

    subgraph MCP["MCP Server (stdio)"]
        T1[get_learning_paths]
        T2[get_lessons]
        T3[get_engagement_summary]
        T4[update_lesson_status]
        T5[create_lesson]
        T6[update_path_targeting]
    end

    subgraph Store["CSV Data Store"]
        D1[(learning_paths.csv)]
        D2[(lessons.csv)]
        D3[(lesson_engagement.csv)]
        D4[(change_log.csv)]
    end

    A1 --> T2
    A2 --> T2 & T3
    A3 --> T2 & T4 & T5 & T6
    T1 & T2 & T3 & T4 & T5 & T6 --> D1 & D2 & D3 & D4

    style MCP fill:#EFF6FF,stroke:#6366F1
    style Store fill:#F0FDF4,stroke:#059669
```

---

## 🔒 Safety & Guardrails

```mermaid
mindmap
  root((EduPath<br/>Guardrails))
    Active Lessons Gate
      Block archive if ≤1 active lesson
      Prevents empty learning paths
    Rate Limit Cooldown
      12s sleep between agents
      Gemini free-tier RPM safety
    Input Validation
      Status must be active/archived
      Required fields enforced
      Invalid IDs rejected
    Data Integrity
      Change log for every mutation
      One-click Reset Data
      Baseline restore on each run
```

| Guardrail | What it prevents |
|-----------|-----------------|
| **Active Lessons Gatekeeper** | Archiving the last lesson → empty path |
| **Rate Limit Cooldown** | Gemini 429 errors on free tier |
| **MCP Input Validation** | Invalid status values, empty fields |
| **Change Log** | Untracked mutations — every action logged |
| **Reset Data** | Stuck state — restore baseline CSVs instantly |

---

## 🎓 Course Concepts Demonstrated

| Kaggle Requirement | EduPath Implementation |
|---------------------|------------------------|
| **Multi-agent systems (ADK)** | 3 specialized agents with `InMemorySessionService` |
| **MCP servers** | Custom stdio MCP server with 6 CSV-backed tools |
| **Agent skills** | `optimize_learning_path(path_id)` callable skill |
| **Security features** | Guardrails, validation, rate limiting, audit log |
| **Generative AI** | Gemini 2.5 Flash + Imagen for lesson visuals |
| **Functional UI** | Streamlit dashboard with live agent progress |

---

## 📁 Project Structure

```
EduPath/
├── 📂 agents/
│   ├── content_analyzer.py       # Agent 1 — lesson quality scoring
│   ├── learning_analytics.py     # Agent 2 — segment analysis
│   ├── curriculum_optimizer.py   # Agent 3 — actions + image gen
│   └── prompts/                  # Agent instruction markdown files
├── 📂 data/
│   ├── learning_paths.csv        # 5 sample learning paths
│   ├── lessons.csv               # 25 lessons (5 per path)
│   ├── lesson_engagement.csv     # 6,750 engagement records
│   └── change_log.csv            # Mutation audit trail
├── 📂 docs/assets/               # README charts & diagrams
├── 📂 generated_lessons/         # AI-generated lesson visuals
├── 📂 mcp_server/
│   └── server.py                 # MCP data server (stdio)
├── 📂 skills/
│   └── optimize_learning_path.py # ADK skill wrapper
├── app.py                        # Streamlit frontend
├── orchestrator.py               # Multi-agent workflow coordinator
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- [Gemini API key](https://aistudio.google.com/apikey) (free tier works)

### 1. Clone the repository

```bash
git clone https://github.com/ReyhanehAhani/EduPath.git
cd EduPath
```

### 2. Set up environment

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure API key

```bash
cp .env.example .env
# Edit .env:
# GEMINI_API_KEY=your_actual_key_here
```

### 4. Launch the dashboard

```bash
python -m streamlit run app.py
```

Open **http://localhost:8501** in your browser.

### 5. CLI mode (optional)

```bash
python orchestrator.py LP001
```

---

## 📖 How to Use

```mermaid
flowchart LR
    S1["1️⃣ Select<br/>Learning Path"] --> S2["2️⃣ Choose Focus<br/>Mastery / Engagement / Completion"]
    S2 --> S3["3️⃣ Launch<br/>Optimization"]
    S3 --> S4["4️⃣ Watch<br/>Agent Progress"]
    S4 --> S5["5️⃣ Review<br/>3 Agent Reports"]
    S5 --> S6["6️⃣ Inspect<br/>Changes & Visuals"]

    style S1 fill:#ECFDF5,stroke:#059669
    style S3 fill:#059669,color:#fff
    style S6 fill:#ECFDF5,stroke:#059669
```

1. **Select** a learning path from the dashboard table
2. **Choose** optimization focus: Mastery, Engagement, or Completion
3. **Launch** optimization and watch the 3-agent pipeline execute
4. **Review** results across three tabs:
   - 📝 **Content Analyzer** — quality scores and improvement suggestions
   - 📊 **Learning Analytics** — segment performance and best/worst callouts
   - ⚡ **Curriculum Optimizer** — archived lessons, new content, generated visuals
5. **View** raw engagement data via the Report button on any path
6. **Reset** data anytime to restore baseline CSVs

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent Framework | [Google ADK](https://google.github.io/adk-docs/) |
| LLM | Gemini 2.5 Flash |
| Image Generation | Gemini Imagen 3 (+ PIL fallback) |
| Data Protocol | [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) |
| Data Store | CSV files (simulated LMS backend) |
| Frontend | Streamlit |
| Language | Python 3.10+ |

---

## 📋 Kaggle Submission

| Item | Status |
|------|--------|
| GitHub repo (public) | ✅ [ReyhanehAhani/EduPath](https://github.com/ReyhanehAhani/EduPath) |
| Track: Agents for Good | ✅ Education / learning optimization |
| Multi-agent ADK | ✅ 3 agents |
| MCP server | ✅ 6 tools |
| Agent skill | ✅ `optimize_learning_path()` |
| Guardrails | ✅ Active-lessons gate + rate limiting |
| Demo video | ⬜ Record 2–3 min walkthrough |
| Kaggle submission | ⬜ Submit before **July 6, 2026 11:59 PM PT** |

---

## 👤 Author

**Reyhaneh Ahani**

Capstone project for the [5-Day AI Agents: Intensive Vibe Coding Course With Google](https://www.kaggle.com/competitions/5-day-ai-agents-intensive-vibecoding-course-with-google) on Kaggle.

---

<div align="center">

*Built with Google ADK · Gemini · MCP · Streamlit*

⭐ If you find this useful, star the repo!

</div>
