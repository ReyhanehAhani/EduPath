import os
import sys
import asyncio
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER_PATH = os.path.join(BASE_DIR, "mcp_server", "server.py")

mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[SERVER_PATH],
        )
    )
)


async def rate_limit_callback(callback_context: CallbackContext, llm_request: LlmRequest) -> LlmResponse | None:
    await asyncio.sleep(12)
    return None


PROMPT_PATH = os.path.join(BASE_DIR, "agents", "prompts", "learning_analytics.md")
with open(PROMPT_PATH, "r") as f:
    learning_analytics_instruction = f.read()

learning_analytics_agent = Agent(
    name="learning_analytics",
    model="gemini-2.5-flash",
    instruction=learning_analytics_instruction,
    tools=[mcp_toolset],
    before_model_callback=rate_limit_callback,
)
