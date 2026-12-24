import asyncio, os

from agents import Agent, Runner, OpenAIChatCompletionsModel
from agents.mcp import MCPServerStdio

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

azure_llm_model = OpenAIChatCompletionsModel(
    model="gpt-4.1",
    openai_client=azure_client,
)

llm_model = azure_llm_model #gemini_llm_model

async def main():
    # Instantiate the servers first…
    thinking_srv = MCPServerStdio(
        name="sequential-thinking",
        params={
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-sequential-thinking@2026.8.31"],
        },
        client_session_timeout_seconds=60,
    )

    instructions = "You are helpful planning assistant."

    agent = Agent(
        name="Assistant",
        instructions=instructions,
        mcp_servers=[thinking_srv],
        model = llm_model
    )

    async with thinking_srv:
        tools = await thinking_srv.list_tools()
        print("Available tools:", tools)
        goal = "Discover and output the tool and functions you have available."
        print("Running...", goal)
        result = await Runner.run(agent, goal)
        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())

'''
Available tools: [Tool(name='sequentialthinking', title='Sequential Thinking', description='A detailed tool for dynamic and reflective problem-solving through thoughts.\nThis tool helps analyze problems through a flexible thinking process that can adapt and evolve.\nEach thought can build on, question, or revise previous insights as understanding deepens.\n\nWhen to use this tool:\n- Breaking down complex problems into steps\n- Planning and design with room for revision\n- Analysis that might need course correction\n- Problems where the full scope might not be clear initially\n- Problems that require a multi-step solution\n- Tasks that need to maintain context over multiple steps\n- Situations where irrelevant information needs to be filtered out\n\nKey features:\n- You can adjust total_thoughts up or down as you progress\n- You can question or revise previous thoughts\n- You can add more thoughts even after reaching what seemed like the end\n- You can express uncertainty and explore alternative approaches\n- Not every thought needs to build linearly - you can branch or backtrack\n- Generates a solution hypothesis\n- Verifies the hypothesis based on the Chain of Thought steps\n- Repeats the process until satisfied\n- Provides a correct answer\n\nParameters explained:\n- thought: Your current thinking step, which can include:\n  * Regular analytical steps\n  * Revisions of previous thoughts\n  * Questions about previous decisions\n  * Realizations about needing more analysis\n  * Changes in approach\n  * Hypothesis generation\n  * Hypothesis verification\n- nextThoughtNeeded: True if you need more thinking, even if at what seemed like the end\n- thoughtNumber: Current number in sequence (can go beyond initial total if needed)\n- totalThoughts: Current estimate of thoughts needed (can be adjusted up/down)\n- isRevision: A boolean indicating if this thought revises previous thinking\n- revisesThought: If is_revision is true, which thought number is being reconsidered\n- branchFromThought: If branching, which thought number is the branching point\n- branchId: Identifier for the current branch (if any)\n- needsMoreThoughts: If reaching end but realizing more thoughts needed\n\nYou should:\n1. Start with an initial estimate of needed thoughts, but be ready to adjust\n2. Feel free to question or revise previous thoughts\n3. Don\'t hesitate to add more thoughts if needed, even at the "end"\n4. Express uncertainty when present\n5. Mark thoughts that revise previous thinking or branch into new paths\n6. Ignore information that is irrelevant to the current step\n7. Generate a solution hypothesis when appropriate\n8. Verify the hypothesis based on the Chain of Thought steps\n9. Repeat the process until satisfied with the solution\n10. Provide a single, ideally correct answer as the final output\n11. Only set nextThoughtNeeded to false when truly done and a satisfactory answer is reached', input_schema={'$schema': 'http://json-schema.org/draft-07/schema#', 'type': 'object', 'properties': {'thought': {'type': 'string', 'description': 'Your current thinking step'}, 'nextThoughtNeeded': {'description': 'Whether another thought step is needed', 'type': ['boolean', 'string']}, 'thoughtNumber': {'type': 'integer', 'minimum': 1, 'maximum': 9007199254740991, 'description': 'Current thought number (numeric value, e.g., 1, 2, 3)'}, 'totalThoughts': {'type': 'integer', 'minimum': 1, 'maximum': 9007199254740991, 'description': 'Estimated total thoughts needed (numeric value, e.g., 5, 10)'}, 'isRevision': {'description': 'Whether this revises previous thinking', 'type': ['boolean', 'string']}, 'revisesThought': {'description': 'Which thought is being reconsidered', 'type': 'integer', 'minimum': 1, 'maximum': 9007199254740991}, 'branchFromThought': {'description': 'Branching point thought number', 'type': 'integer', 'minimum': 1, 'maximum': 9007199254740991}, 'branchId': {'description': 'Branch identifier', 'type': 'string'}, 'needsMoreThoughts': {'description': 'If more thoughts are needed', 'type': ['boolean', 'string']}}, 'required': ['thought', 'nextThoughtNeeded', 'thoughtNumber', 'totalThoughts']}, execution=ToolExecution(task_support='forbidden'), output_schema={'$schema': 'http://json-schema.org/draft-07/schema#', 'type': 'object', 'properties': {'thoughtNumber': {'type': 'number'}, 'totalThoughts': {'type': 'number'}, 'nextThoughtNeeded': {'type': 'boolean'}, 'branches': {'type': 'array', 'items': {'type': 'string'}}, 'thoughtHistoryLength': {'type': 'number'}}, 'required': ['thoughtNumber', 'totalThoughts', 'nextThoughtNeeded', 'branches', 'thoughtHistoryLength'], 'additionalProperties': False}, icons=None, annotations=ToolAnnotations(title=None, read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False), meta=None)]
Running... Discover and output the tool and functions you have available.
Here are the tools and functions I have available:

1. functions.sequentialthinking  
   - Description: A dynamic problem-solving tool that breaks down complex issues into logical steps, allowing for revision, branching, and hypothesis verification along the way. Useful for reflective thinking, planning, and step-by-step analysis.

2. multi_tool_use.parallel  
   - Description: Lets me run several functions in parallel, provided they can work independently of each other, to increase efficiency. Only allows the execution of functions in the functions namespace.

If you have a specific task, I can utilize these tools for stepwise planning, analysis, and solution verification. Let me know how you'd like to proceed!
'''
