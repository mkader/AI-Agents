## Comparison

| Pattern	| Main decision	| Typical flow	| What makes it distinct
| - | - | - | - | 
| Adaptive RAG	| Should this question use the local vector store or web search?	| Route → retrieve/search → grade documents → generate → check grounding and usefulness	| Combines source routing with corrective retrieval and answer checks.
| Agentic RAG	| Should the model retrieve at all?	| Model responds directly or calls a retriever tool → grade results → answer or rewrite and retry	| Gives the LLM the choice to use a tool or answer without retrieval.
| Corrective RAG (CRAG)	| Are the retrieved documents good enough, or should search supplement them?	| Retrieve → grade → if any document is irrelevant, rewrite and web-search → generate	| Uses web search as a correction/supplement to local retrieval.
| Self-RAG	| Are the documents relevant, and is the answer supported and useful?	| Retrieve → grade → generate → check grounding and usefulness → finish or retry	| Emphasizes self-evaluation of both evidence and the generated answer.

* Key differences
  * Adaptive RAG is the broadest routing approach: it selects between local knowledge and the web, then uses graders to assess retrieval and the answer.
  * Agentic RAG is the most flexible when retrieval is optional: the model can answer directly or invoke retrieval as a tool.
  * CRAG is retrieval-first. It uses web results to supplement local results when its relevance check raises a concern.
  * Self-RAG focuses most on answer quality checks, but the code shown is a simplified version of the paper’s approach.

* Important implementation caveats
  * The Self-RAG example does not implement the paper’s full set of reflection decisions: it uses binary relevance and grounding checks, rather than a retrieval/no-retrieval decision, per-passage support levels, and a graded usefulness score.
  * In CRAG, any irrelevant document triggers web search, even if other retrieved documents are relevant. That is a simpler, more aggressive rule than the paper’s threshold-based approach.
  * Adaptive RAG and Self-RAG can retry generation or retrieval without an explicit retry limit. Add a maximum-attempt policy before using these loops in production.
  * The CRAG example types documents as List[str] while passing LangChain Document objects. Its generation path also passes the document list directly as context; formatting document text explicitly would be clearer and more predictable.

* In short: 
  * choose Agentic RAG when retrieval should be optional,
  * Adaptive RAG when you need source routing,
  * CRAG when web search should correct local retrieval, and
  * Self-RAG when answer verification is the main focus.
