import os, asyncio, sys, base64, subprocess
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI, AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, OpenAIResponsesModel, ImageGenerationTool, trace, function_tool
from pydantic import BaseModel
from pathlib import Path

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

# Function to encode the image
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

@function_tool
async def describe_image(image_path: str, prompt: str) -> str:
    """Describe the image using the GPT-5 model.
    Args:
        image_path (str): Path to the image file.
        prompt (str): Prompt to guide the description.
    Returns:
        str: Description of the image.
    """
    #client = OpenAI()
    # Resolve and validate image path
    image_path = Path(image_path).resolve()

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image does not exist: {image_path}"
        )

    print(f"[DEBUG] Reading image: {image_path}")

    # Encode image
    base64_image = encode_image(str(image_path))

    print("[DEBUG] Image encoded successfully")

    response = await azure_client.responses.create(
        model=LLM_DEPLOYMENT,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": "what's in this image?"},
                    {
                        "type": "input_image",
                        "image_url": f"data:image/png;base64,{base64_image}",
                    },
                ],
            }  # type: ignore
        ],
    )

    print("[DEBUG] Azure image analysis completed")

    return response.output_text


style_guidelines = """
## Style Guidelines for All Images:

- **Consistency**: Each image should maintain the same photographic quality with 3D-rendered elements seamlessly integrated
- **Color Palette**: Use a consistent scheme of blues, purples, warm golds, and greens with pops of bright accent colors
- **Lighting**: Professional photography lighting with dramatic but warm tones
- **Infographics**: Semi-transparent holographic projections that don't overwhelm the main subjects
- **Characters**: AI robots should be cute, approachable, and distinctly different from each other while maintaining a family resemblance
- **Icons**: Use universally recognizable symbols (lightbulbs for ideas, gears for processing, hearts for alignment, etc.)
- **Mood**: Optimistic, educational, and slightly futuristic without being cold or intimidating
"""

rubric = """
Score the image on a scale of 1 to 5 using the following scale:
1. **Poor**: The image does not meet the style guidelines at all.
2. **Fair**: The image meets some of the style guidelines but has significant issues.
3. **Good**: The image meets most of the style guidelines but has minor issues.
4. **Very Good**: The image meets all the style guidelines with only a few minor issues.
5. **Excellent**: The image meets all the style guidelines perfectly.
Pass the image if it scores 2 or higher, otherwise fail it.
"""


async def main():
    agent = Agent(
        name="Image generator",
        instructions=style_guidelines,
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

    class CritiqueImage(BaseModel):
        """Result of critiquing image."""

        image_pass: bool
        feedback: str

    critic = Agent(
        name="Image Critic",
        instructions=f"""You are an image critic.
Your task is to evaluate the quality of generated images
based on the provided specific criteria and style guidelines.
{style_guidelines}
{rubric}
""",
        model=llm_model,
        tools=[describe_image],
        output_type=CritiqueImage,
    )

    image_description = "an agent generating an image"
    image_name = "agent_image_generation"
    feedback = ""

    with trace("Image generation"):
        while failing := True:
            print(f"Generating image with description: {image_description} {feedback}")
            input = dict(
                description=image_description,
                feedback=feedback,
            )
            result = await Runner.run(agent, str(input))
            print(result.final_output)
            for item in result.new_items:
                if (
                    item.type == "tool_call_item"
                    and item.raw_item.type == "image_generation_call"
                    and (img_result := item.raw_item.result)
                ):
                    os.makedirs("gen_images", exist_ok=True)
                    
                    BASE_DIR = Path(__file__).resolve().parent
                    IMAGE_DIR = BASE_DIR / "gen_images"

                    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
                    image_path = IMAGE_DIR / f"{image_name}.png"
                    
                    #image_path = os.path.join("gen_images", f"{image_name}.png")
                    
                    print(f"Saving image to: {image_path}")
                    with open(image_path, "wb") as img_file:
                        img_file.write(base64.b64decode(img_result))
            critique_result = await Runner.run(
                critic,
                f"Please critique the image at {image_path} with the prompt: {image_description}",
            )
            critique = critique_result.final_output
            failing = critique.image_pass is False
            feedback = critique.feedback
            print(f"Critique eval: {failing}")
    print(f"Final image saved at: {image_path}")
    open_file(image_path)


if __name__ == "__main__":
    asyncio.run(main())

'''
Generating image with description: an agent generating an image 
Here is an illustration of a cute, approachable AI robot agent in a futuristic workspace, generating an image on a holographic screen. The scene incorporates soft blues, purples, pops of gold, warm lighting, and an optimistic, educational mood, as described.
Saving image to: C:\ai\ai_agents_in_action\gen_images\agent_image_generation.png
[DEBUG] Reading image: C:\ai\ai_agents_in_action\gen_images\agent_image_generation.png
[DEBUG] Image encoded successfully
[DEBUG] Azure image analysis completed
Critique eval: False
Generating image with description: an agent generating an image The image strongly adheres to the provided style guidelines. The robot is cute and approachable, with a distinct and appealing design. The color palette is consistent, using blues with pops of gold (the glowing lightbulb) and other accent colors. Lighting is warm and professional, creating an inviting, slightly futuristic mood. The semi-transparent digital screen (infographic element) is integrated well, providing clear context without overwhelming the main subject. The iconography (light bulb for idea) is universally recognizable, and the mood is optimistic and educational. Minor room for improvement: ensure more diverse accent hues for extra visual interest and potentially vary the distinctness among robot "family" members if multiple are present in future scenes. Score: 4 (Very Good).
Thank you for your detailed feedback! Here’s how I’d address the minor improvement points:

**1. Diverse Accent Hues:**  
Future images will incorporate a wider range of accent hues—adding subtle pops of green, magenta, or orange along with the blues/golds to increase visual interest while maintaining palette harmony.

**2. Robot Family Distinctness:**  
If multiple robots are present, I’ll ensure each has a unique silhouette, facial features, and accessories (e.g., different antenna shapes, screen displays, or body proportions) while still maintaining a cohesive “family” resemblance.

Would you like an updated image now that incorporates these suggestions, or would you like to provide further direction?
'''
