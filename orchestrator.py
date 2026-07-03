import os
import sys
import asyncio
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents import (
    content_analyzer_agent,
    learning_analytics_agent,
    curriculum_optimizer_agent,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_LESSON_COUNT = 25


def reset_datasets():
    """Reset learning paths and lessons to their original baseline states."""
    paths_file = os.path.join(BASE_DIR, "data", "learning_paths.csv")
    if os.path.exists(paths_file):
        try:
            df_paths = pd.read_csv(paths_file)
            df_paths["learning_mode"] = "video, reading, interactive"
            df_paths["session_time"] = "morning, afternoon, evening"
            df_paths.to_csv(paths_file, index=False)
        except Exception as e:
            print(f"Error resetting paths: {e}")

    lessons_file = os.path.join(BASE_DIR, "data", "lessons.csv")
    if os.path.exists(lessons_file):
        try:
            df_lessons = pd.read_csv(lessons_file)

            def should_keep(lesson_id):
                try:
                    if isinstance(lesson_id, str) and lesson_id.startswith("L"):
                        return int(lesson_id[1:]) <= ORIGINAL_LESSON_COUNT
                except (ValueError, TypeError):
                    pass
                return True

            df_lessons = df_lessons[df_lessons["lesson_id"].apply(should_keep)].copy()
            df_lessons["status"] = "active"
            df_lessons.to_csv(lessons_file, index=False)
        except Exception as e:
            print(f"Error resetting lessons: {e}")

    changelog_file = os.path.join(BASE_DIR, "data", "change_log.csv")
    if os.path.exists(changelog_file):
        try:
            with open(changelog_file, "w") as f:
                f.write("log_id,timestamp,path_id,change_type,target_id,details\n")
        except Exception as e:
            print(f"Error clearing change log: {e}")


async def run_optimization_workflow(path_id: str) -> dict:
    """Coordinate the 3 agents in sequence for one full learning path optimization."""
    reset_datasets()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key.strip() in ("your_gemini_api_key_here", ""):
        error_msg = (
            "Error: GEMINI_API_KEY is not set. "
            "Please configure your Gemini API key in the '.env' file."
        )
        return {
            "path_id": path_id,
            "content_analysis": error_msg,
            "analytics_summary": "Aborted due to missing API key.",
            "optimizer_summary": "Aborted due to missing API key.",
        }

    session_service = InMemorySessionService()
    session_id = f"opt_session_{path_id}"
    user_id = "edupath_user"

    await session_service.create_session(app_name="edupath", user_id=user_id, session_id=session_id)

    analyzer_response = "No response from Content Analyzer."
    try:
        analyzer_runner = Runner(
            agent=content_analyzer_agent, app_name="edupath", session_service=session_service
        )
        analyzer_prompt = f"Analyze the content quality of all lessons in learning path '{path_id}'."
        async for event in analyzer_runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=types.Content(role="user", parts=[types.Part.from_text(text=analyzer_prompt)]),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                analyzer_response = event.content.parts[0].text
    except Exception as e:
        analyzer_response = f"Failed to run Content Analyzer: {str(e)}"

    await asyncio.sleep(12)

    analytics_response = "No response from Learning Analytics Agent."
    try:
        analytics_runner = Runner(
            agent=learning_analytics_agent, app_name="edupath", session_service=session_service
        )
        analytics_prompt = (
            f"Retrieve engagement stats and determine the best learning_mode and session_time "
            f"patterns for learning path '{path_id}'."
        )
        async for event in analytics_runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=types.Content(role="user", parts=[types.Part.from_text(text=analytics_prompt)]),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                analytics_response = event.content.parts[0].text
    except Exception as e:
        analytics_response = f"Failed to run Learning Analytics: {str(e)}"

    lessons_file = os.path.join(BASE_DIR, "data", "lessons.csv")
    if os.path.exists(lessons_file):
        try:
            lessons_df = pd.read_csv(lessons_file)
            active = lessons_df[
                (lessons_df["path_id"].astype(str) == str(path_id))
                & (lessons_df["status"].astype(str).str.lower() == "active")
            ]
            if len(active) <= 1:
                warning_msg = (
                    f"Guardrail: Aborting optimization for path '{path_id}'. "
                    f"Only {len(active)} active lesson(s) remaining. "
                    "Archiving would leave zero active lessons."
                )
                return {
                    "path_id": path_id,
                    "content_analysis": analyzer_response,
                    "analytics_summary": analytics_response,
                    "optimizer_summary": warning_msg,
                }
        except Exception:
            pass

    await asyncio.sleep(12)

    optimizer_response = "No response from Curriculum Optimizer."
    try:
        optimizer_runner = Runner(
            agent=curriculum_optimizer_agent, app_name="edupath", session_service=session_service
        )
        optimizer_prompt = f"""
Using the following insights for learning path '{path_id}':

Content Analysis:
{analyzer_response}

Learning Analytics:
{analytics_response}

Please perform the optimization steps:
1. Archive the lowest performing lesson in this path via update_lesson_status with status='archived'.
2. Create a new optimized lesson (title, description) based on the top performer's style via create_lesson.
3. Generate a matching lesson visual aid using generate_and_save_lesson_image, saving it as 'lesson_new_{path_id}.png', passing the visual prompt, filename, and the exact title and description of the new lesson.
4. Extract the best segment from the Learning Analytics above (e.g. "Best Segment: learning_mode -> <mode>, session_time -> <time>") and call `update_path_targeting` to update this path's learning_mode and session_time to only this best segment.
"""
        async for event in optimizer_runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=types.Content(role="user", parts=[types.Part.from_text(text=optimizer_prompt)]),
        ):
            if event.is_final_response() and event.content and event.content.parts:
                optimizer_response = event.content.parts[0].text
    except Exception as e:
        optimizer_response = f"Failed to run Curriculum Optimizer: {str(e)}"

    return {
        "path_id": path_id,
        "content_analysis": analyzer_response,
        "analytics_summary": analytics_response,
        "optimizer_summary": optimizer_response,
    }


if __name__ == "__main__":
    pid = sys.argv[1] if len(sys.argv) > 1 else "LP001"
    print(f"Running optimization for learning path: {pid}...")
    res = asyncio.run(run_optimization_workflow(pid))
    print("\n=== OPTIMIZATION SUMMARY ===")
    print(f"Content Analysis:\n{res['content_analysis']}\n")
    print(f"Learning Analytics:\n{res['analytics_summary']}\n")
    print(f"Optimizer Actions:\n{res['optimizer_summary']}\n")
