import os, asyncio, sys, base64, subprocess
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI, AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, OpenAIResponsesModel, ImageGenerationTool, trace

load_dotenv()

# --------------------------------------------------
# 1. Azure OpenAI configuration
# --------------------------------------------------

AZURE_ENDPOINT = os.environ["AZURE_OPENAI_ENDPOINT_LLM"].rstrip("/")
AZURE_API_KEY = os.environ["AZURE_OPENAI_API_KEY"]

# GPT-4.1 deployment name in Azure
LLM_DEPLOYMENT = os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"]

# Image deployment name in Azure
IMAGE_DEPLOYMENT = os.environ["AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME"]

# Actual model identifier used for image generation
IMAGE_MODEL = "gpt-image-1.5"


# --------------------------------------------------
# 2. Create Azure Responses API client
# --------------------------------------------------

base_url = AZURE_ENDPOINT

if not base_url.endswith("/openai/v1"):
    base_url += "/openai/v1"

azure_client = AsyncOpenAI(
    api_key=AZURE_API_KEY,
    base_url=base_url + "/",

    # Azure-specific image deployment routing
    default_headers={
        "x-ms-oai-image-generation-deployment": IMAGE_DEPLOYMENT,
        "api_version": "preview",
    },
)


# --------------------------------------------------
# 3. Configure GPT-4.1 using Responses API
# --------------------------------------------------

azure_llm_model = OpenAIResponsesModel(
    model=LLM_DEPLOYMENT,
    openai_client=azure_client,
)

llm_model = azure_llm_model


def open_file(path: str) -> None:
    if sys.platform.startswith("darwin"):
        subprocess.run(["open", path], check=False)  # macOS
    elif os.name == "nt":  # Windows
        os.startfile(path)  # type: ignore
    elif os.name == "posix":
        subprocess.run(["xdg-open", path], check=False)  # Linux/Unix
    else:
        print(f"Don't know how to open files on this platform: {sys.platform}")


async def main():
    agent = Agent(
        name="Image generator",
        instructions="""
## Style Guidelines for All Images:

- **Consistency**: Each image should maintain the same photographic quality with 3D-rendered elements seamlessly integrated
- **Color Palette**: Use a consistent scheme of blues, purples, warm golds, and greens with pops of bright accent colors
- **Lighting**: Professional photography lighting with dramatic but warm tones
- **Infographics**: Semi-transparent holographic projections that don't overwhelm the main subjects
- **Characters**: AI robots should be cute, approachable, and distinctly different from each other while maintaining a family resemblance
- **Icons**: Use universally recognizable symbols (lightbulbs for ideas, gears for processing, hearts for alignment, etc.)
- **Mood**: Optimistic, educational, and slightly futuristic without being cold or intimidating
""",
        model=llm_model,
        tools=[
            ImageGenerationTool(
                tool_config={
                    "type": "image_generation",
                    "quality": "high",
                    "model": IMAGE_MODEL,
                    "size": "1536x1024",
                }
            )
        ],
    )

    image_description = "an agent generating an image"
    image_name = "agent_image_generation"

    with trace("Image generation"):
        result = await Runner.run(agent, image_description)
        print(result.final_output)
        for item in result.new_items:
            if (
                item.type == "tool_call_item"
                and item.raw_item.type == "image_generation_call"
                and (img_result := item.raw_item.result)
            ):
                os.makedirs("gen_images", exist_ok=True)
                image_path = os.path.join("gen_images", f"{image_name}.png")
                with open(image_path, "wb") as img_file:
                    img_file.write(base64.b64decode(img_result))
                open_file(image_path)


if __name__ == "__main__":
    asyncio.run(main())

'''
Here is an image of an agent (a cute AI robot) generating an image. You can see the robot at a futuristic desk with holographic controls and a screen showing the image being created, all in a warm, optimistic, and slightly futuristic setting.
'''
