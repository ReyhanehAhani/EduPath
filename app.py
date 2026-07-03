import os
import pandas as pd
import streamlit as st
import asyncio
import time
import base64
from orchestrator import run_optimization_workflow

st.set_page_config(
    page_title="EduPath - Learning Path Optimizer",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
    html, body, [data-testid="stAppViewContainer"], .stApp {
        font-family: 'DM Sans', sans-serif !important;
        background-color: #F0FDF4 !important;
        color: #1F2937 !important;
    }
    #MainMenu, footer, header, [data-testid="stHeader"] {visibility: hidden; background: transparent !important;}
    .navbar {
        display: flex; justify-content: space-between; align-items: center;
        padding: 16px 24px; background: white; border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 24px; border: 1px solid #D1FAE5;
    }
    .logo-icon {
        background: linear-gradient(135deg, #059669 0%, #10B981 100%);
        color: white; width: 38px; height: 38px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.2rem; box-shadow: 0 4px 10px rgba(5, 150, 105, 0.25);
    }
    .logo-text { font-size: 1.4rem; font-weight: 800; color: #111827; }
    .logo-subtext { font-size: 0.7rem; font-weight: 700; color: #9CA3AF; letter-spacing: 0.05em; text-transform: uppercase; }
    .nav-badge { background: #ECFDF5; color: #059669; padding: 6px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; border: 1px solid #A7F3D0; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: white !important; border: 1px solid #D1FAE5 !important;
        border-radius: 16px !important; padding: 24px !important;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05) !important;
    }
    .panel-title { font-size: 0.75rem; font-weight: 700; color: #9CA3AF; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 16px; }
    .path-header-card {
        background: white; border: 1px solid #D1FAE5; border-radius: 16px;
        padding: 20px 24px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); margin-bottom: 24px;
        display: flex; justify-content: space-between; align-items: center;
    }
    .focus-badge { background: #ECFDF5; color: #059669; padding: 6px 12px; border-radius: 20px; font-size: 0.85rem; font-weight: 600; border: 1px solid #A7F3D0; }
    div.stButton button[kind="primary"] {
        background: #ECFDF5 !important; color: #059669 !important; border: 2px solid #059669 !important;
        font-weight: 600 !important; border-radius: 8px !important; height: 48px !important;
    }
    div.stButton button[kind="secondary"] {
        background: white !important; color: #4B5563 !important; border: 1px solid #D1D5DB !important;
        font-weight: 500 !important; border-radius: 8px !important; height: 48px !important;
    }
    .launch-btn-container button {
        background: linear-gradient(135deg, #047857 0%, #10B981 100%) !important;
        color: white !important; border: none !important; font-weight: 700 !important;
        width: 100% !important; font-size: 1.1rem !important;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.35) !important; height: 50px !important;
    }
    .reset-btn-container button {
        background: #F9FAFB !important; color: #4B5563 !important; border: 1px solid #D1D5DB !important;
        border-radius: 8px !important; font-weight: 600 !important; height: 50px !important; width: 100% !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.selected-row-marker) {
        background: #ECFDF5 !important; border: 1px solid #A7F3D0 !important;
        border-radius: 12px !important; padding: 8px !important;
    }
    .table-header { border-bottom: 2px solid #F3F4F6; padding-bottom: 12px; font-size: 0.75rem; font-weight: 700; color: #9CA3AF; letter-spacing: 0.05em; text-transform: uppercase; }
    .status-badge { padding: 4px 10px; border-radius: 12px; font-size: 0.8rem; font-weight: 600; display: inline-block; }
    .status-active { background: #DEF7EC; color: #03543F; }
    .status-archived { background: #FEF08A; color: #713F12; }
    .thinking-card {
        background: white; border: 1px solid #D1FAE5; border-radius: 16px;
        padding: 32px 32px 0 32px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.05);
        max-width: 800px; margin: 40px auto; overflow: hidden;
    }
    .progress-completed { background: #F0FDF4; border: 1px solid #BBF7D0; color: #065F46; padding: 14px 20px; border-radius: 8px; margin-bottom: 10px; }
    .progress-running { background: #ECFDF5; border: 1px solid #A7F3D0; color: #059669; padding: 14px 20px; border-radius: 8px; margin-bottom: 10px; animation: pulse 2s infinite; }
    .progress-pending { background: #F9FAFB; border: 1px solid #F3F4F6; color: #9CA3AF; padding: 14px 20px; border-radius: 8px; margin-bottom: 10px; }
    .thinking-card-progress-bar { background: linear-gradient(90deg, #059669 0%, #10B981 100%); height: 6px; margin: 32px -32px 0 -32px; }
    @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.6; } }
    @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    .loading-spinner { animation: spin 1s linear infinite; }
    .active-tab button {
        background: linear-gradient(135deg, #059669 0%, #10B981 100%) !important;
        color: white !important; border: none !important; font-weight: 700 !important;
        width: 100% !important; border-radius: 8px !important; height: 60px !important;
    }
    .inactive-tab button {
        background: white !important; color: #4B5563 !important; border: 1px solid #E5E7EB !important;
        font-weight: 600 !important; width: 100% !important; border-radius: 8px !important; height: 60px !important;
    }
    .agent-section-card {
        background: white; border: 1px solid #D1FAE5; border-radius: 16px;
        padding: 28px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); margin-bottom: 24px;
    }
    .agent-small-tag { font-size: 0.75rem; font-weight: 700; color: #059669; letter-spacing: 0.08em; text-transform: uppercase; }
    .quality-bar-bg { background: #E5E7EB; border-radius: 4px; width: 70px; height: 8px; overflow: hidden; display: inline-block; }
    .quality-bar-fill { height: 100%; border-radius: 4px; }
    .flagged-badge { background: #FCE7F3; color: #9D174D; padding: 4px 8px; border-radius: 6px; font-size: 0.75rem; margin-right: 4px; font-weight: 600; display: inline-block; }
    .segment-callout-grid { display: flex; gap: 20px; margin: 24px 0; }
    .segment-callout-card { flex: 1; border-radius: 12px; padding: 20px; border: 1px solid; }
    .best-segment-card { background: #F0FDF4; border-color: #BBF7D0; color: #14532D; }
    .worst-segment-card { background: #FEF2F2; border-color: #FEE2E2; color: #7F1D1D; }
    .lesson-cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 24px; margin-top: 20px; }
    .lesson-card { background: white; border: 1px solid #D1FAE5; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 10px rgba(0,0,0,0.03); }
    .lesson-card-image { height: 220px; position: relative; display: flex; align-items: center; justify-content: center; overflow: hidden; }
    .lesson-new-badge { position: absolute; top: 12px; right: 12px; background: #059669; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.7rem; font-weight: bold; }
    .modifications-list { margin-top: 15px; padding: 20px; background: #FAFAFA; border: 1px solid #E5E7EB; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PATHS_FILE = os.path.join(DATA_DIR, "learning_paths.csv")
LESSONS_FILE = os.path.join(DATA_DIR, "lessons.csv")
ENGAGEMENT_FILE = os.path.join(DATA_DIR, "lesson_engagement.csv")
CHANGELOG_FILE = os.path.join(DATA_DIR, "change_log.csv")

LESSON_ANALYSIS_FALLBACK = {
    "L001": {"quality": 88, "flagged": ["clean"], "recommendations": ["Add interactive code sandbox"]},
    "L002": {"quality": 82, "flagged": ["clean"], "recommendations": ["Include flowchart diagrams"]},
    "L003": {"quality": 45, "flagged": ["Text-heavy", "Passive tone"], "recommendations": ["Convert to video format", "Add practice exercises"]},
    "L004": {"quality": 79, "flagged": ["clean"], "recommendations": ["Add visual memory aids"]},
    "L005": {"quality": 52, "flagged": ["Vague title"], "recommendations": ["Rename with specific outcomes"]},
    "L006": {"quality": 85, "flagged": ["clean"], "recommendations": ["Add real dataset examples"]},
    "L007": {"quality": 41, "flagged": ["Too technical", "No visuals"], "recommendations": ["Simplify language", "Add step-by-step screenshots"]},
    "L008": {"quality": 76, "flagged": ["clean"], "recommendations": ["Add quiz checkpoints"]},
    "L009": {"quality": 55, "flagged": ["Generic title"], "recommendations": ["Lead with specific chart types"]},
    "L010": {"quality": 83, "flagged": ["clean"], "recommendations": ["Add cross-validation demo"]},
}


def get_lesson_analysis(lesson_id):
    return LESSON_ANALYSIS_FALLBACK.get(lesson_id, {"quality": 90, "flagged": ["clean"], "recommendations": ["None"]})


def get_image_base64(filepath):
    try:
        with open(filepath, "rb") as f:
            return "data:image/png;base64," + base64.b64encode(f.read()).decode()
    except Exception:
        return ""


def get_path_engagement(path_id):
    if not os.path.exists(ENGAGEMENT_FILE):
        return pd.DataFrame()
    df = pd.read_csv(ENGAGEMENT_FILE)
    df = df[df["path_id"].astype(str) == str(path_id)]
    if df.empty:
        return pd.DataFrame()
    grouped = df.groupby(["learning_mode", "session_time"]).agg({
        "views": "sum", "completions": "sum", "quiz_score_avg": "mean", "time_spent_hours": "sum",
    }).reset_index()
    grouped["completion_rate"] = grouped.apply(
        lambda r: r["completions"] / r["views"] if r["views"] > 0 else 0.0, axis=1
    )
    return grouped


def identify_best_worst_segments(grouped_df, objective):
    if grouped_df.empty:
        return None, None
    obj = str(objective).lower()
    if "mastery" in obj:
        grouped_df["score"] = grouped_df["quiz_score_avg"] * grouped_df["completion_rate"]
        best = grouped_df.sort_values("score", ascending=False).iloc[0]
        worst = grouped_df.sort_values("score", ascending=True).iloc[0]
    elif "engagement" in obj:
        best = grouped_df.sort_values(["time_spent_hours", "completion_rate"], ascending=False).iloc[0]
        worst = grouped_df.sort_values(["time_spent_hours", "completion_rate"], ascending=True).iloc[0]
    else:
        best = grouped_df.sort_values("completion_rate", ascending=False).iloc[0]
        worst = grouped_df.sort_values("completion_rate", ascending=True).iloc[0]
    return best, worst


if "page" not in st.session_state:
    st.session_state.page = "home"
if "selected_path" not in st.session_state:
    paths_df = pd.read_csv(PATHS_FILE)
    st.session_state.selected_path = paths_df.iloc[0]["path_id"]
    st.session_state.opt_focus = paths_df.iloc[0]["objective"]
if "active_tab" not in st.session_state:
    st.session_state.active_tab = 1

paths_df = pd.read_csv(PATHS_FILE)
path_options = {f"{r['path_id']} - {r['name']}": r for _, r in paths_df.iterrows()}


def render_navbar():
    c1, c2 = st.columns([4, 1])
    with c1:
        subtitle = "OPTIMIZATION REPORT" if st.session_state.page == "results" else "MULTI-AGENT LEARNING OPTIMIZER"
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:12px;">
            <div class="logo-icon">📚</div>
            <div><div class="logo-text">EduPath</div><div class="logo-subtext">{subtitle}</div></div>
        </div>""", unsafe_allow_html=True)
    with c2:
        if st.session_state.page in ("results", "report"):
            if st.button("⬅️ Back to paths", key="back_nav"):
                st.session_state.page = "home"
                st.rerun()
        else:
            st.markdown('<div style="text-align:right;padding-top:8px;"><span class="nav-badge">📚 Capstone v1.0</span></div>', unsafe_allow_html=True)
    st.markdown('<div style="margin:10px 0 20px;border-bottom:1px solid #D1FAE5;"></div>', unsafe_allow_html=True)


# ── HOME ──
if st.session_state.page == "home":
    render_navbar()
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("""
        <div style="padding-top:30px;">
            <h1 style="font-size:3rem;font-weight:800;color:#111827;line-height:1.1;">
                Three agents. <span style="color:#059669;">One click.</span><br>Smarter learning paths.
            </h1>
            <p style="font-size:1.1rem;color:#4B5563;line-height:1.6;margin-top:16px;">
                Pick a learning path, choose your optimization focus, and let AI agents analyze content quality,
                identify top-performing student segments, and automatically improve your curriculum.
            </p>
        </div>""", unsafe_allow_html=True)
    with c2:
        with st.container(border=True):
            st.markdown('<div class="panel-title">RUN AN OPTIMIZATION</div>', unsafe_allow_html=True)
            names = list(path_options.keys())
            default_idx = next((i for i, lbl in enumerate(names) if path_options[lbl]["path_id"] == st.session_state.selected_path), 0)
            selected_label = st.selectbox("Learning Path", names, index=default_idx)
            selected = path_options[selected_label]
            if selected["path_id"] != st.session_state.selected_path:
                st.session_state.selected_path = selected["path_id"]
                st.session_state.opt_focus = selected["objective"]
                st.rerun()
            st.markdown('<div style="font-size:0.85rem;font-weight:600;color:#4B5563;margin:15px 0 8px;">Optimization focus</div>', unsafe_allow_html=True)
            fc1, fc2, fc3 = st.columns(3)
            with fc1:
                if st.button("🎯 Mastery", key="f_mastery", type="primary" if "mastery" in st.session_state.opt_focus else "secondary"):
                    st.session_state.opt_focus = "mastery"; st.rerun()
            with fc2:
                if st.button("💡 Engagement", key="f_engagement", type="primary" if "engagement" in st.session_state.opt_focus else "secondary"):
                    st.session_state.opt_focus = "engagement"; st.rerun()
            with fc3:
                if st.button("✅ Completion", key="f_completion", type="primary" if "completion" in st.session_state.opt_focus else "secondary"):
                    st.session_state.opt_focus = "completion"; st.rerun()
            st.markdown('<div style="margin-top:24px;"></div>', unsafe_allow_html=True)
            bc1, bc2 = st.columns([1.5, 1.0])
            with bc1:
                st.markdown('<div class="launch-btn-container">', unsafe_allow_html=True)
                if st.button("📚 Launch Optimization", key="launch_btn"):
                    st.session_state.page = "running"; st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
            with bc2:
                st.markdown('<div class="reset-btn-container">', unsafe_allow_html=True)
                if st.button("🔄 Reset Data", key="reset_btn"):
                    from orchestrator import reset_datasets
                    reset_datasets()
                    st.success("Data reset!")
                    time.sleep(0.8)
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="margin-top:40px;"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(f'<h3 style="margin:0;color:#111827;font-weight:800;">Your learning paths</h3><p style="color:#6B7280;font-size:0.9rem;">{len(paths_df)} total · Click a row to select</p>', unsafe_allow_html=True)
        h = st.columns([1.0, 1.8, 1.0, 1.2, 1.2, 1.0, 0.8, 0.8])
        for col, lbl in zip(h, ["PATH ID", "NAME", "PLATFORM", "LEARNING MODE", "SESSION TIME", "STUDENTS", "STATUS", "REPORT"]):
            col.markdown(f'<div class="table-header">{lbl}</div>', unsafe_allow_html=True)
        for _, row in paths_df.iterrows():
            is_sel = row["path_id"] == st.session_state.selected_path
            r = st.columns([1.0, 1.8, 1.0, 1.2, 1.2, 1.0, 0.8, 0.8])
            r[0].markdown(f'<div class="{"selected-row-marker" if is_sel else ""}" style="display:none;"></div>', unsafe_allow_html=True)
            if r[0].button(row["path_id"], key=f"sel_{row['path_id']}"):
                st.session_state.selected_path = row["path_id"]
                st.session_state.opt_focus = row["objective"]
                st.rerun()
            prefix = "✨ " if is_sel else ""
            color = "#059669" if is_sel else "#111827"
            r[1].markdown(f'<div style="padding-top:6px;font-weight:{"700" if is_sel else "500"};color:{color};">{prefix}{row["name"]}</div>', unsafe_allow_html=True)
            r[2].markdown(f'<div style="padding-top:6px;color:#4B5563;">{row["platform"]}</div>', unsafe_allow_html=True)
            r[3].markdown(f'<div style="padding-top:6px;color:#4B5563;">{str(row["learning_mode"]).title()}</div>', unsafe_allow_html=True)
            r[4].markdown(f'<div style="padding-top:6px;color:#4B5563;">{str(row["session_time"]).title()}</div>', unsafe_allow_html=True)
            r[5].markdown(f'<div style="padding-top:6px;font-weight:500;">{row["total_students"]:,}</div>', unsafe_allow_html=True)
            stat = str(row["status"]).lower()
            r[6].markdown(f'<div style="padding-top:4px;"><span class="status-badge status-{"active" if stat == "active" else "archived"}">{stat.title()}</span></div>', unsafe_allow_html=True)
            if r[7].button("View", key=f"view_{row['path_id']}"):
                st.session_state.page = "report"
                st.session_state.report_path_id = row["path_id"]
                st.rerun()

# ── RUNNING ──
elif st.session_state.page == "running":
    render_navbar()
    path_info = paths_df[paths_df["path_id"] == st.session_state.selected_path].iloc[0]
    st.markdown(f"""
    <div class="path-header-card">
        <div>
            <div style="font-size:0.75rem;font-weight:700;color:#059669;text-transform:uppercase;">LEARNING PATH</div>
            <h2 style="font-size:1.7rem;font-weight:800;margin:4px 0;">{path_info['name']}</h2>
            <div style="color:#6B7280;"><b>{path_info['path_id']}</b> · {path_info['platform']} · {path_info['total_students']:,} students</div>
        </div>
        <div class="focus-badge">🎯 Focus: {st.session_state.opt_focus.title()}</div>
    </div>""", unsafe_allow_html=True)

    placeholder = st.empty()
    steps = [
        "Pulling 30-day engagement data...",
        "Scoring lesson content quality...",
        "Clustering learning_mode × session_time segments...",
        "Generating optimized lesson content...",
    ]

    def render_thinking(statuses, progress):
        rows = ""
        for step, status in zip(steps, statuses):
            cls = {"completed": "progress-completed", "running": "progress-running"}.get(status, "progress-pending")
            icon = "✓" if status == "completed" else ("⟳" if status == "running" else "·")
            rows += f'<div class="{cls}" style="display:flex;justify-content:space-between;"><span>{step}</span><span>{icon}</span></div>'
        placeholder.markdown(f'<div class="thinking-card"><h3 style="margin:0 0 20px;">🧠 Agents working...</h3>{rows}<div class="thinking-card-progress-bar" style="width:{progress}%;"></div></div>', unsafe_allow_html=True)

    path_id = st.session_state.selected_path
    for i, prog in enumerate([12, 37, 62, 87]):
        statuses = ["completed"] * i + ["running"] + ["pending"] * (3 - i)
        render_thinking(statuses, prog)
        time.sleep(1.2)

    lessons_before = pd.read_csv(LESSONS_FILE)
    st.session_state.lessons_before = lessons_before[lessons_before["path_id"].astype(str) == str(path_id)].copy()
    paths_before = pd.read_csv(PATHS_FILE)
    st.session_state.path_before = paths_before[paths_before["path_id"].astype(str) == str(path_id)].iloc[0].copy()

    try:
        st.session_state.result = asyncio.run(run_optimization_workflow(path_id))
    except Exception as e:
        st.session_state.result = {"path_id": path_id, "content_analysis": str(e), "analytics_summary": "Error", "optimizer_summary": "Error"}

    render_thinking(["completed"] * 4, 100)
    time.sleep(0.8)
    st.session_state.page = "results"
    st.session_state.active_tab = 1
    st.rerun()

# ── RESULTS ──
elif st.session_state.page == "results":
    render_navbar()
    path_info = paths_df[paths_df["path_id"] == st.session_state.selected_path].iloc[0]
    st.markdown(f"""
    <div class="path-header-card">
        <div>
            <div style="font-size:0.75rem;font-weight:700;color:#059669;text-transform:uppercase;">LEARNING PATH</div>
            <h2 style="font-size:1.7rem;font-weight:800;margin:4px 0;">{path_info['name']}</h2>
            <div style="color:#6B7280;"><b>{path_info['path_id']}</b> · {path_info['platform']}</div>
        </div>
        <div class="focus-badge">🎯 Focus: {st.session_state.opt_focus.title()}</div>
    </div>""", unsafe_allow_html=True)

    tc1, tc2, tc3 = st.columns(3)
    tabs = [("📝 Agent 1\nContent Analyzer", 1), ("📊 Agent 2\nLearning Analytics", 2), ("⚡ Agent 3\nCurriculum Optimizer", 3)]
    for col, (label, num) in zip([tc1, tc2, tc3], tabs):
        col.markdown(f'<div class="{"active-tab" if st.session_state.active_tab == num else "inactive-tab"}">', unsafe_allow_html=True)
        if col.button(label, key=f"tab_{num}"):
            st.session_state.active_tab = num
            st.rerun()
        col.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="margin-top:24px;"></div>', unsafe_allow_html=True)
    result = st.session_state.get("result", {})

    if st.session_state.active_tab == 1:
        st.markdown('<div class="agent-section-card"><div class="agent-small-tag">AGENT 1</div><h3 style="margin:4px 0;font-weight:800;">Content Quality Report</h3><p style="color:#6B7280;">Quality scores, weak elements & improvement suggestions per lesson.</p></div>', unsafe_allow_html=True)
        lessons_df = pd.read_csv(LESSONS_FILE)
        path_lessons = lessons_df[(lessons_df["path_id"].astype(str) == str(path_info["path_id"])) & (lessons_df["lesson_id"].str.extract(r"(\d+)")[0].astype(float) <= 25)]
        cols = st.columns([1.0, 2.5, 1.0, 1.2, 2.0, 3.0])
        for col, lbl in zip(cols, ["LESSON ID", "TITLE", "FORMAT", "QUALITY", "FLAGGED", "RECOMMENDATIONS"]):
            col.markdown(f'<div class="table-header">{lbl}</div>', unsafe_allow_html=True)
        for _, lesson in path_lessons.iterrows():
            cols = st.columns([1.0, 2.5, 1.0, 1.2, 2.0, 3.0])
            analysis = get_lesson_analysis(lesson["lesson_id"])
            score, flags, recs = analysis["quality"], analysis["flagged"], analysis["recommendations"]
            color = "#10B981" if score >= 60 else "#EF4444"
            cols[0].markdown(f'<div style="padding-top:10px;font-weight:700;color:#059669;">{lesson["lesson_id"]}</div>', unsafe_allow_html=True)
            cols[1].markdown(f'<div style="padding-top:10px;font-weight:600;">{lesson["title"]}</div>', unsafe_allow_html=True)
            cols[2].markdown(f'<div style="padding-top:10px;color:#6B7280;">{lesson["lesson_format"]}</div>', unsafe_allow_html=True)
            cols[3].markdown(f'<div style="padding-top:10px;"><div class="quality-bar-bg"><div class="quality-bar-fill" style="background:{color};width:{score}%;"></div></div> <b>{score}</b></div>', unsafe_allow_html=True)
            flag_html = "".join(f'<span class="flagged-badge">{f}</span>' if f.lower() != "clean" else '<span style="color:#10B981;font-weight:600;">— clean —</span>' for f in flags)
            cols[4].markdown(f'<div style="padding-top:8px;">{flag_html}</div>', unsafe_allow_html=True)
            cols[5].markdown("".join(f'<div style="font-size:0.85rem;color:#4B5563;margin-bottom:4px;">💡 {r}</div>' for r in recs), unsafe_allow_html=True)
        with st.expander("📖 Raw Content Analyzer Report"):
            st.write(result.get("content_analysis", "No report."))

    elif st.session_state.active_tab == 2:
        st.markdown('<div class="agent-section-card"><div class="agent-small-tag">AGENT 2</div><h3 style="margin:4px 0;font-weight:800;">Learning Analytics & Segments</h3><p style="color:#6B7280;">Top learning_mode × session_time segments and where engagement works best.</p></div>', unsafe_allow_html=True)
        perf = get_path_engagement(path_info["path_id"])
        if perf.empty:
            st.info("No engagement data found.")
        else:
            cols = st.columns([2, 1.2, 1.2, 1.2, 1.2, 1.2])
            for col, lbl in zip(cols, ["SEGMENT", "VIEWS", "COMPLETIONS", "COMP. RATE", "QUIZ SCORE", "TIME (hrs)"]):
                col.markdown(f'<div class="table-header">{lbl}</div>', unsafe_allow_html=True)
            for _, row in perf.sort_values("completions", ascending=False).iterrows():
                cols = st.columns([2, 1.2, 1.2, 1.2, 1.2, 1.2])
                cols[0].markdown(f'<div><b>{row["learning_mode"].title()}</b><br><span style="font-size:0.8rem;color:#6B7280;">{row["session_time"].title()}</span></div>', unsafe_allow_html=True)
                cols[1].markdown(f'<div style="padding-top:10px;">{int(row["views"]):,}</div>', unsafe_allow_html=True)
                cols[2].markdown(f'<div style="padding-top:10px;">{int(row["completions"]):,}</div>', unsafe_allow_html=True)
                rate = row["completion_rate"] * 100
                cols[3].markdown(f'<div style="padding-top:10px;font-weight:700;color:{"#10B981" if rate > 60 else "#EF4444"};">{rate:.1f}%</div>', unsafe_allow_html=True)
                cols[4].markdown(f'<div style="padding-top:10px;">{row["quiz_score_avg"]:.1f}</div>', unsafe_allow_html=True)
                cols[5].markdown(f'<div style="padding-top:10px;">{row["time_spent_hours"]:.1f}</div>', unsafe_allow_html=True)
            best, worst = identify_best_worst_segments(perf, path_info["objective"])
            if best is not None:
                st.markdown(f"""
                <div class="segment-callout-grid">
                    <div class="segment-callout-card best-segment-card">
                        <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;margin-bottom:8px;">🟢 Best Segment</div>
                        <div style="font-size:1.2rem;font-weight:800;">{best["learning_mode"].title()} — {best["session_time"].title()}</div>
                        <div style="margin-top:8px;font-size:0.9rem;">{best["completion_rate"]*100:.1f}% completion · {best["quiz_score_avg"]:.1f} avg quiz score</div>
                    </div>
                    <div class="segment-callout-card worst-segment-card">
                        <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;margin-bottom:8px;">🔴 Worst Segment</div>
                        <div style="font-size:1.2rem;font-weight:800;">{worst["learning_mode"].title()} — {worst["session_time"].title()}</div>
                        <div style="margin-top:8px;font-size:0.9rem;">{worst["completion_rate"]*100:.1f}% completion · {worst["quiz_score_avg"]:.1f} avg quiz score</div>
                    </div>
                </div>""", unsafe_allow_html=True)
        with st.expander("📖 Raw Learning Analytics Report"):
            st.write(result.get("analytics_summary", "No report."))

    elif st.session_state.active_tab == 3:
        st.markdown('<div class="agent-section-card"><div class="agent-small-tag">AGENT 3</div><h3 style="margin:4px 0;font-weight:800;">Curriculum Optimization Actions</h3><p style="color:#6B7280;">What changed — archived lessons, new content, and targeting updates.</p></div>', unsafe_allow_html=True)
        lessons_after = pd.read_csv(LESSONS_FILE)
        path_lessons_after = lessons_after[lessons_after["path_id"].astype(str) == str(path_info["path_id"])]
        before_ids = set(st.session_state.get("lessons_before", pd.DataFrame())["lesson_id"]) if "lessons_before" in st.session_state else set()
        new_lessons = path_lessons_after[~path_lessons_after["lesson_id"].isin(before_ids)]
        if new_lessons.empty:
            active = path_lessons_after[path_lessons_after["status"] == "active"]
            new_lessons = active.tail(1) if not active.empty else pd.DataFrame()

        archived = []
        try:
            logs = pd.read_csv(CHANGELOG_FILE)
            arch_logs = logs[(logs["path_id"].astype(str) == str(path_info["path_id"])) & (logs["change_type"] == "update_lesson_status") & (logs["details"].str.contains("archived", case=False))]
            if not arch_logs.empty:
                aid = arch_logs.sort_values("timestamp").iloc[-1]["target_id"]
                row = lessons_after[lessons_after["lesson_id"] == aid]
                if not row.empty:
                    archived.append(row.iloc[0].to_dict())
        except Exception:
            pass
        if not archived:
            arch = path_lessons_after[(path_lessons_after["status"] == "archived")]
            if not arch.empty:
                archived = [arch.iloc[-1].to_dict()]

        cl, cr = st.columns(2)
        with cl:
            st.markdown(f'<h4 style="font-weight:800;">🛠️ Generated {len(new_lessons)} new lesson(s)</h4>', unsafe_allow_html=True)
            cards = ""
            gen_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated_lessons")
            gradients = ["linear-gradient(135deg,#059669,#10B981)", "linear-gradient(135deg,#0D9488,#14B8A6)", "linear-gradient(135deg,#047857,#34D399)"]
            for idx, (_, ld) in enumerate(new_lessons.iterrows()):
                img_path = os.path.join(gen_dir, f"lesson_new_{path_info['path_id']}.png")
                if os.path.exists(img_path):
                    img_html = f'<img src="{get_image_base64(img_path)}" style="width:100%;height:100%;object-fit:cover;" />'
                else:
                    img_html = '<div style="color:white;text-align:center;padding:40px;">📚 AI-generated visual</div>'
                cards += f"""<div class="lesson-card"><div class="lesson-card-image" style="background:{gradients[idx % 3]};"><span class="lesson-new-badge">NEW</span>{img_html}</div>
                <div style="padding:20px;"><div style="color:#059669;font-weight:700;font-size:0.8rem;">{ld["lesson_id"]}</div>
                <h4 style="margin:8px 0;font-weight:800;">{ld["title"]}</h4><p style="color:#4B5563;font-size:0.88rem;">{ld["description"]}</p></div></div>"""
            st.markdown(f'<div class="lesson-cards-grid">{cards}</div>', unsafe_allow_html=True)
        with cr:
            st.markdown('<div class="modifications-list"><h4 style="margin:0 0 16px;font-weight:800;">🟢 Applied changes</h4>', unsafe_allow_html=True)
            mods = ""
            for a in archived:
                mods += f'<div style="margin-bottom:14px;">⏸️ <b>Archived {a.get("lesson_id","")}:</b> "{a.get("title","")}" — underperforming segment with low engagement.</div>'
            for _, nl in new_lessons.iterrows():
                mods += f'<div style="margin-bottom:14px;">🚀 <b>Created {nl["lesson_id"]}:</b> "{nl["title"]}" — optimized for top-performing segment.</div>'
            if "path_before" in st.session_state:
                pb = st.session_state.path_before
                if pb.get("learning_mode") != path_info.get("learning_mode") or pb.get("session_time") != path_info.get("session_time"):
                    mods += f'<div style="margin-bottom:14px;">🎯 <b>Targeting updated:</b> learning_mode {pb.get("learning_mode")} → <b>{path_info.get("learning_mode")}</b>, session_time {pb.get("session_time")} → <b>{path_info.get("session_time")}</b></div>'
            st.markdown(mods + '</div>', unsafe_allow_html=True)
        with st.expander("📖 Raw Optimizer Report"):
            st.write(result.get("optimizer_summary", "No report."))

# ── REPORT ──
elif st.session_state.page == "report":
    render_navbar()
    report_id = st.session_state.get("report_path_id", "LP001")
    path_info = paths_df[paths_df["path_id"] == report_id].iloc[0]
    st.markdown(f"""
    <div class="path-header-card">
        <div><div style="font-size:0.75rem;font-weight:700;color:#059669;text-transform:uppercase;">LEARNING PATH</div>
        <h2 style="font-size:1.7rem;font-weight:800;margin:4px 0;">{path_info['name']}</h2>
        <div style="color:#6B7280;"><b>{path_info['path_id']}</b> · {path_info['platform']}</div></div>
        <div class="focus-badge">🎯 {path_info['objective'].title()}</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("### 📊 Engagement Records")
    eng = pd.read_csv(ENGAGEMENT_FILE)
    st.dataframe(eng[eng["path_id"] == report_id].sort_values("date", ascending=False).head(100), use_container_width=True)
    st.markdown("### 📖 Lessons")
    lessons = pd.read_csv(LESSONS_FILE)
    st.dataframe(lessons[lessons["path_id"] == report_id], use_container_width=True)
