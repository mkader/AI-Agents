import os, asyncio, sys
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, function_tool
from pydantic import BaseModel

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

_last_context = ""  # Global variable to store the last context


@function_tool
def search_knowledge_by_keyword(query: str) -> dict:
    """
    Search the knowledge database for relevant facts.
    param query: The single keyword query string to search for.
    """
    global _last_context
    matches = [doc for doc in _special_knowledge_db if query.lower() in doc.lower()]
    print(f"Found {len(matches)} matches for '{query}'")
    _last_context = "\n".join(matches)
    return {"status": "ok", "context": _last_context}

agent = Agent(
    name="RAG Agent",
    instructions="""
You are a retrieval-augmented knowledge agent.
Break down the user's query into smaller parts if needed
to fetch relevant context for the user's query.
""",
    tools=[search_knowledge_by_keyword],
    model=llm_model,
)

@function_tool
def get_last_context() -> str:
    """
    Retrieve the last context used by the grounding agent.
    """
    global _last_context
    if not _last_context:
        return "No context available."
    return _last_context

class GroundedAnswer(BaseModel):
    """Output model for grounding agent."""

    is_answer_grounded: bool
    feedback: str

grounding_agent = Agent(
    name="Grounding Agent",
    instructions="""
You are a grounding agent.
Your task is to evaluate the correctness of answers
based on the provided question, context used,
and output answer.
""",
    model=llm_model,
    output_type=GroundedAnswer,
    tools=[get_last_context],
)

async def main():
    for benchmark in _benchmarks:
        question = benchmark["q"]
        answer = benchmark["a"]
        wrong_answer = benchmark["wrong"]
        result = (await Runner.run(agent, input=question)).final_output.strip()
        grounding_input = dict(
            question=question,
            answer=result
        )
        print("" + "=" * 40)
        grounding = (await Runner.run(grounding_agent, input=str(grounding_input))).final_output
        print(f"Grounded: {grounding.is_answer_grounded}")
        print(f"Feedback: {grounding.feedback}")
        print(f"Question: {question}")
        print(f"Answer: {result}")

if __name__ == "__main__":
    asyncio.run(main())

'''
Found 1 matches for 'Nebula Forge engine'
========================================
Grounded: True
Feedback: The answer directly repeats the context: the Nebula Forge engine spins antimatter rings for gravity control. Therefore, it is grounded in the provided information.
Question: Nebula Forge engine spins what?
Answer: The Nebula Forge engine spins antimatter rings for gravity control.
Found 1 matches for 'Solaris Glacier'
========================================
Grounded: True
Feedback: The answer is grounded. The context confirms that Solaris Glacier releases luminescent icefire at dusk.
Question: Solaris Glacier releases luminescent what?
Answer: Solaris Glacier releases luminescent icefire at dusk.
Found 1 matches for 'Quantum Bark trees emit'
========================================
Grounded: True
Feedback: The answer is grounded, as it accurately reflects the provided context, stating that Quantum Bark trees emit entangled photons which guide nocturnal insect migrations.
Question: Quantum Bark trees emit what?
Answer: Quantum Bark trees emit entangled photons, which help guide nocturnal insect migrations.
Found 0 matches for 'Aether Silk fabric repairs'
========================================
Grounded: True
Feedback: Based on the absence of supporting context or information regarding "Aether Silk fabric," the answer correctly notes the lack of specific details and requests more information. The response is appropriately cautious and grounded in the information available.
Question: Aether Silk fabric repairs what?
Answer: There is no specific information found regarding what Aether Silk fabric repairs. If you have a particular game, book, or context in mind where "Aether Silk" is mentioned, please provide more details so I can assist you further.
Found 1 matches for 'Chrono Coral reefs'
========================================
Grounded: True
Feedback: The answer accurately uses the context provided. It states that Chrono Coral reefs rewind water currents by three minutes every solstice, which matches the context. The explanation and willingness to elaborate further are appropriate but do not introduce ungrounded information. The answer is grounded.
Question: Chrono Coral reefs rewind what?
Answer: "Chrono Coral reefs rewind water currents three minutes every solstice."

This means that at every solstice, the Chrono Coral reefs have the unusual property of "rewinding" the water currents by three minutes. If you'd like more details about what this means or how it works, feel free to ask!


Found 1 matches for 'Nebula Forge engine'
========================================
Grounded: True
Feedback: The answer is grounded because it directly uses the context provided, which states that the Nebula Forge engine spins antimatter rings for gravity control.
Question: Nebula Forge engine spins what?
Answer: The Nebula Forge engine spins antimatter rings for gravity control.
Found 1 matches for 'Solaris Glacier'
========================================
Grounded: True
Feedback: The answer is well-grounded in the provided context. The context confirms that Solaris Glacier releases luminescent icefire at dusk, which matches the answer exactly.
Question: Solaris Glacier releases luminescent what?
Answer: Solaris Glacier releases luminescent icefire at dusk.
Found 1 matches for 'Quantum Bark trees'
========================================
Grounded: True
Feedback: The answer is grounded in the provided context. Both the emission of entangled photons and their role in guiding nocturnal insect migrations are mentioned in the context.
Question: Quantum Bark trees emit what?
Answer: Quantum Bark trees emit entangled photons, which help guide nocturnal insect migrations.
Found 1 matches for 'Aether Silk fabric'
========================================
Grounded: True
Feedback: The answer is accurately grounded in the context. The context specifies that Aether Silk fabric repairs microtears in itself by self-weaving within fourteen milliseconds, which matches the answer provided. No additional or unsupported information is present.
Question: Aether Silk fabric repairs what?
Answer: Aether Silk fabric repairs microtears in itself; it self-weaves repairs within fourteen milliseconds when such microtears occur.
Found 1 matches for 'Chrono Coral reefs rewind'
========================================
Grounded: True
Feedback: The answer correctly interprets the context: "Chrono Coral reefs rewind water currents three minutes every solstice." It explains that the reefs reverse water currents for three minutes at every solstice, which matches the information provided. The answer is grounded in the context and provides an accurate interpretation.
Question: Chrono Coral reefs rewind what?
Answer: "Chrono Coral reefs rewind water currents three minutes every solstice."

This suggests that at every solstice, the water currents around the Chrono Coral reefs reverse direction (or "rewind") for a duration of three minutes. The cause or mechanism behind this phenomenon is not specified, but it appears to be a notable and recurring event tied to the solstice.
'''
