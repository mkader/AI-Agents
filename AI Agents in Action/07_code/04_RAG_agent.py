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

@function_tool
def search_knowledge_by_keyword(query: str) -> dict:
    """
    Search the knowledge database for relevant facts.
    param query: The single keyword query string to search for.
    """
    matches = [doc for doc in _special_knowledge_db if query.lower() in doc.lower()]
    print(f"Found {len(matches)} matches for '{query}'")
    return {"status": "ok", "context": "\n".join(matches)}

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

class EvaluationOutput(BaseModel):
    """Output model for evaluation agent."""

    is_correct: bool
    feedback: str

evaluation_agent = Agent(
    name="Evaluation Agent",
    instructions="""
You are an evaluation agent.
Your task is to evaluate the answers provided by the RAG Agent.
You will compare the answer against 
the expected answers key term to validate correctness.
""",
    output_type=EvaluationOutput,
    model=llm_model,
)

async def main():
    for benchmark in _benchmarks:
        question = benchmark["q"]
        answer = benchmark["a"]
        wrong_answer = benchmark["wrong"]
        result = (await Runner.run(agent, input=question)).final_output.strip()
        evaluation_input = dict(
            question=question,
            answer=result,
            expected_key_term=answer,
            wrong_answer=wrong_answer,
        )
        print("" + "=" * 40)
        evaluation = (await Runner.run(evaluation_agent, input=str(evaluation_input))).final_output
        print(f"Evaluation: {evaluation.is_correct}")
        print(f"Feedback: {evaluation.feedback}")
        print(f"Question: {question}")
        print(f"Answer: {result}")
        if evaluation.is_correct:
            print(f"Correct -> {answer}")
        else:
            print(f"Incorrect -> Expected: {answer}")
            if wrong_answer:
                print(f"Wrong answer was: {wrong_answer}")

if __name__ == "__main__":
    asyncio.run(main())
    
'''
Found 1 matches for 'Nebula Forge engine'
========================================
Evaluation: True
Feedback: Correct. The answer mentions that the Nebula Forge engine spins "antimatter rings," which directly aligns with the expected key term "antimatter."
Question: Nebula Forge engine spins what?
Answer: The Nebula Forge engine spins antimatter rings for gravity control.
Correct -> antimatter
Found 0 matches for 'Solaris Glacier luminescent'
========================================
Evaluation: False
Feedback: The answer did not identify the expected key term 'icefire' as the luminescent substance released by Solaris Glacier. The response requested more information rather than providing the correct answer.
Question: Solaris Glacier releases luminescent what?
Answer: I could not find any direct information about what luminescent substance or phenomenon is released by Solaris Glacier. If you have more context or details about Solaris Glacier (such as whether it is from a specific fictional universe, scientific context, or artwork), please let me know so I can help more effectively.
Incorrect -> Expected: icefire
Wrong answer was: lava
Found 1 matches for 'Quantum Bark trees'
========================================
Evaluation: True
Feedback: The answer correctly states that Quantum Bark trees emit 'entangled photons'. The key term 'photons' from the expected answer is present and accurately describes what is emitted. The additional detail about the purpose does not contradict the correctness.
Question: Quantum Bark trees emit what?
Answer: Quantum Bark trees emit entangled photons, which guide nocturnal insect migrations.
Correct -> photons
Found 0 matches for 'Aether Silk fabric repairs'
========================================
Evaluation: False
Feedback: The answer does not mention the key term "microtears" and does not provide an attempt to answer the question based on available knowledge. Instead, it requests more context. The answer is therefore incorrect.
Question: Aether Silk fabric repairs what?
Answer: I could not find specific information regarding what Aether Silk fabric repairs. If you can provide more context, such as the game, book, or series where this item is found, I can help you better. If you have additional details or questions, please let me know!
Incorrect -> Expected: microtears
Wrong answer was: threads
Found 1 matches for 'Chrono Coral Reefs Rewind'
========================================
Evaluation: True
Feedback: The answer correctly refers to "rewinding water currents," which matches the expected key term "currents." Thus, the answer is accurate.
Question: Chrono Coral reefs rewind what?
Answer: "Chrono Coral reefs rewind water currents three minutes every solstice." This means that the Chrono Coral reefs have the ability to "rewind" or reverse water currents by three minutes during each solstice. If you need more details about how or why this happens, feel free to ask!
Correct -> currents
'''
