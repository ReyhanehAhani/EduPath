import os
import sys
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("EduPath Data Service")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

PATHS_FILE = os.path.join(DATA_DIR, "learning_paths.csv")
LESSONS_FILE = os.path.join(DATA_DIR, "lessons.csv")
ENGAGEMENT_FILE = os.path.join(DATA_DIR, "lesson_engagement.csv")
CHANGELOG_FILE = os.path.join(DATA_DIR, "change_log.csv")

PATH_COLS = [
    "path_id", "name", "objective", "platform", "total_students",
    "status", "start_date", "end_date", "session_time", "learning_mode",
]
LESSON_COLS = [
    "lesson_id", "path_id", "title", "description", "lesson_format",
    "duration_min", "status", "content_tone", "visual_style",
]
ENGAGEMENT_COLS = [
    "engagement_id", "lesson_id", "path_id", "date", "day_of_week",
    "learning_mode", "session_time", "views", "completions",
    "quiz_score_avg", "time_spent_hours",
]
CHANGELOG_COLS = ["log_id", "timestamp", "path_id", "change_type", "target_id", "details"]


def _load_csv(file_path: str, default_cols: list) -> pd.DataFrame:
    if not os.path.exists(file_path):
        df = pd.DataFrame(columns=default_cols)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        df.to_csv(file_path, index=False)
        return df
    try:
        df = pd.read_csv(file_path)
        for col in default_cols:
            if col not in df.columns:
                df[col] = None
        return df
    except Exception:
        return pd.DataFrame(columns=default_cols)


def _save_csv(df: pd.DataFrame, file_path: str):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    df.to_csv(file_path, index=False)


def _write_change_log(path_id: str, change_type: str, target_id: str, details: str):
    import datetime

    df = _load_csv(CHANGELOG_FILE, CHANGELOG_COLS)
    if not df.empty:
        try:
            numeric_ids = df["log_id"].astype(str).str.extract(r"(\d+)").dropna().astype(int)
            next_id = int(numeric_ids.max().iloc[0]) + 1
        except Exception:
            next_id = len(df) + 1
    else:
        next_id = 1

    log_id = f"LOG{str(next_id).zfill(3)}"
    new_log = {
        "log_id": log_id,
        "timestamp": datetime.datetime.now().isoformat(),
        "path_id": str(path_id),
        "change_type": change_type,
        "target_id": str(target_id),
        "details": details,
    }
    df = pd.concat([df, pd.DataFrame([new_log])], ignore_index=True)
    _save_csv(df, CHANGELOG_FILE)


@mcp.tool()
def get_learning_paths() -> str:
    """Get list and details of all learning paths (courses)."""
    df = _load_csv(PATHS_FILE, PATH_COLS)
    return df.to_json(orient="records")


@mcp.tool()
def get_lessons(path_id: str = None) -> str:
    """Get lessons. Optionally filter by path_id."""
    df = _load_csv(LESSONS_FILE, LESSON_COLS)
    if path_id:
        df = df[df["path_id"].astype(str) == str(path_id)]
    return df.to_json(orient="records")


@mcp.tool()
def get_engagement_summary(path_id: str = None, lesson_id: str = None) -> str:
    """Get aggregated student engagement stats grouped by learning_mode and session_time.

    Filters by path_id or lesson_id if provided.
    Returns aggregated metrics: views, completions, quiz_score_avg, time_spent_hours.
    """
    eng_df = _load_csv(ENGAGEMENT_FILE, ENGAGEMENT_COLS)
    if eng_df.empty:
        return "[]"

    if path_id:
        eng_df = eng_df[eng_df["path_id"].astype(str) == str(path_id)]
    if lesson_id:
        eng_df = eng_df[eng_df["lesson_id"].astype(str) == str(lesson_id)]

    if eng_df.empty:
        return "[]"

    summary = eng_df.groupby(["learning_mode", "session_time"]).agg({
        "views": "sum",
        "completions": "sum",
        "quiz_score_avg": "mean",
        "time_spent_hours": "sum",
    }).reset_index()

    summary["completion_rate"] = summary.apply(
        lambda r: r["completions"] / r["views"] if r["views"] > 0 else 0.0,
        axis=1,
    )
    return summary.to_json(orient="records")


@mcp.tool()
def update_lesson_status(lesson_id: str, status: str) -> str:
    """Update the status of a lesson (e.g. 'active', 'archived')."""
    status = status.lower().strip()
    if status not in ["active", "archived"]:
        return f"Error: Status must be 'active' or 'archived'. Received '{status}'"

    df = _load_csv(LESSONS_FILE, LESSON_COLS)
    if df.empty or lesson_id not in df["lesson_id"].astype(str).values:
        return f"Error: Lesson ID '{lesson_id}' not found."

    lesson_row = df[df["lesson_id"].astype(str) == str(lesson_id)]
    path_id = lesson_row["path_id"].values[0] if not lesson_row.empty else "Unknown"

    df.loc[df["lesson_id"].astype(str) == str(lesson_id), "status"] = status
    _save_csv(df, LESSONS_FILE)
    _write_change_log(path_id, "update_lesson_status", lesson_id, f"Updated status to '{status}'")
    return f"Successfully updated lesson '{lesson_id}' status to '{status}'"


@mcp.tool()
def create_lesson(path_id: str, title: str, description: str, status: str = "active") -> str:
    """Create a new lesson under a specified learning path."""
    if not path_id or not path_id.strip():
        return "Error: path_id is required and cannot be empty."
    if not title or not title.strip():
        return "Error: title is required and cannot be empty."
    if not description or not description.strip():
        return "Error: description is required and cannot be empty."

    status = status.lower().strip()
    if status not in ["active", "archived"]:
        return f"Error: Status must be 'active' or 'archived'. Received '{status}'"

    paths_df = _load_csv(PATHS_FILE, PATH_COLS)
    if paths_df.empty or path_id not in paths_df["path_id"].astype(str).values:
        print(f"Warning: Path ID '{path_id}' not found in learning paths.", file=sys.stderr)

    lessons_df = _load_csv(LESSONS_FILE, LESSON_COLS)

    if not lessons_df.empty:
        try:
            numeric_ids = lessons_df["lesson_id"].astype(str).str.extract(r"(\d+)").dropna().astype(int)
            next_id = int(numeric_ids.max().iloc[0]) + 1
        except Exception:
            next_id = len(lessons_df) + 1
    else:
        next_id = 1

    new_lesson_id = f"L{str(next_id).zfill(3)}"
    new_lesson = {
        "lesson_id": new_lesson_id,
        "path_id": str(path_id),
        "title": title,
        "description": description,
        "lesson_format": "interactive",
        "duration_min": 25,
        "status": status,
        "content_tone": "conversational",
        "visual_style": "diagram",
    }

    lessons_df = pd.concat([lessons_df, pd.DataFrame([new_lesson])], ignore_index=True)
    _save_csv(lessons_df, LESSONS_FILE)
    _write_change_log(path_id, "create_lesson", new_lesson_id, f"Created new lesson: '{title}'")
    return f"Successfully created lesson '{new_lesson_id}' under path '{path_id}'"


@mcp.tool()
def update_path_targeting(path_id: str, learning_mode: str, session_time: str) -> str:
    """Update targeting settings (learning_mode and session_time) for a learning path."""
    if not path_id or not path_id.strip():
        return "Error: path_id is required."
    if not learning_mode or not learning_mode.strip():
        return "Error: learning_mode is required."
    if not session_time or not session_time.strip():
        return "Error: session_time is required."

    df = _load_csv(PATHS_FILE, PATH_COLS)
    if df.empty or path_id not in df["path_id"].astype(str).values:
        return f"Error: Path ID '{path_id}' not found."

    df.loc[df["path_id"].astype(str) == str(path_id), "learning_mode"] = learning_mode.lower().strip()
    df.loc[df["path_id"].astype(str) == str(path_id), "session_time"] = session_time.lower().strip()
    _save_csv(df, PATHS_FILE)
    _write_change_log(
        path_id,
        "update_path_targeting",
        path_id,
        f"Updated targeting to learning_mode: '{learning_mode}', session_time: '{session_time}'",
    )
    return (
        f"Successfully updated path '{path_id}' targeting: "
        f"learning_mode='{learning_mode}', session_time='{session_time}'"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
