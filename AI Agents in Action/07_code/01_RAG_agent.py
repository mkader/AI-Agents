import os, asyncio, sys
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool
from agents.mcp import MCPServerStdio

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

llm_model = azure_llm_model

# Simple in‑memory knowledge base
_special_knowledge_db = [
    "Nebula Forge engine spins antimatter rings for gravity control.",
    "Solaris Glacier absorbs heat, releasing luminescent icefire at dusk.",
    "Quantum Bark trees emit entangled photons guiding nocturnal insect migrations.",
    "Aether Silk fabric self-weaves repairs within fourteen-millisecond microtears.",
    "Chrono Coral reefs rewind water currents three minutes every solstice.",
]

# benchmarks for special knowledge
_benchmarks = [
    {"q": "Nebula Forge engine spins what?", "a": "antimatter", "wrong": "fusion"},
    {
        "q": "Solaris Glacier releases luminescent what?",
        "a": "icefire",
        "wrong": "lava",
    },
    {"q": "Quantum Bark trees emit what?", "a": "photons", "wrong": "spores"},
    {"q": "Aether Silk fabric repairs what?", "a": "microtears", "wrong": "threads"},
    {"q": "Chrono Coral reefs rewind what?", "a": "currents", "wrong": "tides"},
]

@function_tool
def search_knowledge(query: str) -> dict:
    """Search the knowledge database for relevant facts."""
    matches = [doc for doc in _special_knowledge_db if query.lower() in doc.lower()]
    print(f"Found {len(matches)} matches for '{query}'")
    return {"status": "ok", "context": "\n".join(matches)}

agent = Agent(
    name="RAG Agent",
    instructions="You are a retrieval-augmented knowledge agent.",
    tools=[search_knowledge],
    model=llm_model,
)

async def main():
    for benchmark in _benchmarks:
        question = benchmark["q"]
        answer = benchmark["a"]
        wrong_answer = benchmark["wrong"]
        result = (await Runner.run(agent, input=question)).final_output.strip()
        print("" + "=" * 40)
        print(f"Question: {question}")
        print(f"Answer: {result}")
        if result.lower() == answer.lower():
            print(f"Correct -> {answer}")
        else:
            print(f"Incorrect -> Expected: {answer}")
            if wrong_answer:
                print(f"Wrong answer was: {wrong_answer}")

if __name__ == "__main__":
    asyncio.run(main())

'''
Found 0 matches for 'Nebula Forge engine spins what'
========================================
Question: Nebula Forge engine spins what?
Answer: I couldn't find any specific information about what the Nebula Forge engine spins. If you have more context or details about the "Nebula Forge engine"—such as if it refers to a type of spacecraft engine, a game development engine, or another technology—please let me know to provide a more targeted answer.
Incorrect -> Expected: antimatter
Wrong answer was: fusion

Found 0 matches for 'Solaris Glacier releases luminescent what'
========================================
Question: Solaris Glacier releases luminescent what?
Answer: I couldn't find specific information on what Solaris Glacier releases that is luminescent. If you have more context or details—such as whether Solaris Glacier is a fictional location, a scientific phenomenon, or part of a game or work of art—let me know, and I can help search more specifically!
Incorrect -> Expected: icefire
Wrong answer was: lava

Found 1 matches for 'Quantum Bark trees emit'
========================================
Question: Quantum Bark trees emit what?
Answer: Quantum Bark trees emit entangled photons, which guide nocturnal insect migrations.
Incorrect -> Expected: photons
Wrong answer was: spores

Found 0 matches for 'Aether Silk fabric repairs what'
========================================
Question: Aether Silk fabric repairs what?
Answer: I couldn't find a specific reference to "Aether Silk fabric" and what it repairs. If you are referring to an item from a game, book, or another context, please provide a bit more detail so I can assist you more effectively!
Incorrect -> Expected: microtears
Wrong answer was: threads

Found 1 matches for 'Chrono Coral reefs rewind'
========================================
Question: Chrono Coral reefs rewind what?
Answer: "Chrono Coral reefs rewind water currents three minutes every solstice." This suggests that the Chrono Coral reefs have the unique ability to "rewind" or reverse water currents by three minutes during every solstice. If you need more explanation or a deeper dive into how or why this happens, let me know!
Incorrect -> Expected: currents
Wrong answer was: tides
'''
