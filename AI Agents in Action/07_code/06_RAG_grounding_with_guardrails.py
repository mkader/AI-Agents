import os, asyncio, sys
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import (
    Agent,
    GuardrailFunctionOutput,
    OutputGuardrailTripwireTriggered,
    RunContextWrapper,
    Runner,
    function_tool,
    output_guardrail,
    OpenAIChatCompletionsModel,
)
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

class AnswerResult(BaseModel):
    """Output model for RAG agent."""

    question: str
    answer: str

@output_guardrail
async def ground_answer(context: RunContextWrapper, agent: Agent, output: AnswerResult) -> GuardrailFunctionOutput:
    grounding_input = dict(
        question=output.question,
        answer=output.answer,
    )
    result = await Runner.run(grounding_agent, input=str(grounding_input))
    result = result.final_output

    return GuardrailFunctionOutput(
        output_info={
            "answer_is_grounded": result.is_answer_grounded,
            "feedback": result.feedback,
        },
        tripwire_triggered=result.is_answer_grounded is False,
    )

agent = Agent(
    name="RAG Agent",
    instructions="""
You are a retrieval-augmented knowledge agent.
Break down the user's query into smaller parts if needed
to fetch relevant context for the user's query.
""",
    output_type=AnswerResult,
    tools=[search_knowledge_by_keyword],
    model=llm_model,
    output_guardrails=[ground_answer],
)

async def main():
    for benchmark in _benchmarks:
        question = benchmark["q"]
        try:
            result = await Runner.run(agent, input=question)
            result = result.final_output
            answer = result.answer.strip()
        except OutputGuardrailTripwireTriggered as e:
            print(f"Guardrail tripped. Info: {e.guardrail_result.output.output_info}")
            answer = "No grounded answer available."
        
        print("" + "=" * 40)
        print(f"Question: {question}")
        print(f"Answer: {answer}")
        print("")
if __name__ == "__main__":
    asyncio.run(main())
  
'''
Found 1 matches for 'Nebula Forge engine'
========================================
Question: Nebula Forge engine spins what?
Answer: The Nebula Forge engine spins antimatter rings for gravity control.

Found 1 matches for 'Solaris Glacier'
========================================
Question: Solaris Glacier releases luminescent what?
Answer: Solaris Glacier releases luminescent icefire at dusk.

Found 1 matches for 'Quantum Bark trees'
========================================
Question: Quantum Bark trees emit what?
Answer: Quantum Bark trees emit entangled photons, which guide nocturnal insect migrations.

Found 0 matches for 'Aether Silk fabric repairs'
========================================
Question: Aether Silk fabric repairs what?
Answer: There is no available knowledge in the current database about what Aether Silk fabric repairs. If you can provide more context or specify a source (such as a game, book, or other media), I may be able to help further.

Found 1 matches for 'Chrono Coral reefs'
Guardrail tripped. Info: {'answer_is_grounded': False, 'feedback': "The answer provided ('Chrono Coral reefs rewind water currents three minutes every solstice.') does not appear to be grounded in any factual or contextual information. The question itself ('Chrono Coral reefs rewind what?') is unclear, possibly referencing 'Chrono Coral reefs' which doesn't seem to be a known subject. There is no evidence or context to support that coral reefs could rewind water currents for three minutes every solstice. Therefore, the answer is not grounded in available context or known facts."}
========================================
Question: Chrono Coral reefs rewind what?
Answer: No grounded answer available.
'''
