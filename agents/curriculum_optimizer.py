import os
import sys
import asyncio
from io import BytesIO

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google import genai
from google.genai import types
from PIL import Image, ImageDraw, ImageFont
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


def _load_font(size: int):
    font_paths = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_fallback_lesson_image(title: str, description: str) -> Image.Image:
    """Generate a clean educational visual aid as a local fallback."""
    img = Image.new("RGB", (600, 600), "#0f766e")
    draw = ImageDraw.Draw(img, "RGBA")

    for y in range(600):
        ratio = y / 600.0
        r = int(13 * (1 - ratio) + 6 * ratio)
        g = int(148 * (1 - ratio) + 78 * ratio)
        b = int(136 * (1 - ratio) + 59 * ratio)
        draw.line([(0, y), (600, y)], fill=(r, g, b, 255))

    draw.rounded_rectangle([20, 20, 580, 580], radius=20, outline=(255, 255, 255, 80), width=2)

    font_title = _load_font(28)
    font_body = _load_font(16)
    font_badge = _load_font(12)

    draw.rounded_rectangle([36, 36, 220, 60], radius=12, fill=(255, 255, 255, 40))
    draw.text((48, 42), "📚 EDUPATH", fill=(255, 255, 255, 230), font=font_badge)

    draw.text((40, 100), title[:40], fill=(255, 255, 255, 255), font=font_title)

    words = description.split()
    lines, current = [], []
    for word in words:
        test = " ".join(current + [word])
        if len(test) < 45:
            current.append(word)
        else:
            lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))

    y_pos = 180
    for line in lines[:4]:
        draw.text((40, y_pos), line, fill=(209, 250, 229, 255), font=font_body)
        y_pos += 28

    draw.rounded_rectangle([40, 480, 200, 530], radius=16, fill=(16, 185, 129, 255))
    draw.text((60, 495), "Start Lesson", fill=(255, 255, 255, 255), font=font_badge)

    return img


def generate_and_save_lesson_image(prompt: str, filename: str, title: str, description: str) -> dict:
    """Generate a lesson visual aid using Gemini Imagen or a local PIL fallback."""
    output_dir = os.path.join(BASE_DIR, "generated_lessons")
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key.strip() == "your_gemini_api_key_here":
            raise ValueError("GEMINI_API_KEY not configured.")

        client = genai.Client(api_key=api_key)
        response = client.models.generate_images(
            model="imagen-3.0-generate-002",
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="1:1",
                output_mime_type="image/png",
            ),
        )

        if response.generated_images:
            image_bytes = response.generated_images[0].image.image_bytes
            image = Image.open(BytesIO(image_bytes)).resize((600, 600))
            image.save(filepath)
            return {"status": "success", "filepath": filepath, "message": "Generated using Gemini Imagen API"}

        raise ValueError("No image data returned from Gemini Imagen.")
    except Exception as e_imagen:
        try:
            image = draw_fallback_lesson_image(title, description)
            image.save(filepath)
            return {
                "status": "success",
                "filepath": filepath,
                "message": f"Used local PIL fallback. (Imagen error: {str(e_imagen)})",
            }
        except Exception as local_err:
            return {
                "status": "error",
                "message": f"Image generation failed. Imagen: {str(e_imagen)}. Local: {str(local_err)}",
            }


PROMPT_PATH = os.path.join(BASE_DIR, "agents", "prompts", "curriculum_optimizer.md")
with open(PROMPT_PATH, "r") as f:
    curriculum_optimizer_instruction = f.read()

curriculum_optimizer_agent = Agent(
    name="curriculum_optimizer",
    model="gemini-2.5-flash",
    instruction=curriculum_optimizer_instruction,
    tools=[mcp_toolset, generate_and_save_lesson_image],
    before_model_callback=rate_limit_callback,
)
