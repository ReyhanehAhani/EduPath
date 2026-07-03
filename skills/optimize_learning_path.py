import asyncio
from orchestrator import run_optimization_workflow


def optimize_learning_path(path_id: str) -> dict:
    """Run a complete learning path optimization workflow.

    This skill coordinates:
    1. Content Analyzer to evaluate lesson quality.
    2. Learning Analytics agent to identify top learning_mode/session_time segments.
    3. Curriculum Optimizer to archive weak lessons, create new content, and generate visuals.

    Args:
        path_id: The ID of the learning path to optimize (e.g., 'LP001').

    Returns:
        dict: Summary containing content analysis, analytics, and optimizer actions.
    """
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    if loop.is_running():
        try:
            import nest_asyncio
            nest_asyncio.apply()
        except ImportError:
            pass
        return loop.run_until_complete(run_optimization_workflow(path_id))
    else:
        return loop.run_until_complete(run_optimization_workflow(path_id))
