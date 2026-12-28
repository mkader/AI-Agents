## Understanding retrieval in AI applications
* The agents we have built so far are bounded by what is already in their training data.
    * They cannot answer questions about a document the user uploaded yesterday, cite a policy that was published last week, or remember what they discussed with the user in their last conversation.

* Retrieval, the mechanism for finding relevant information from outside the model’s training and bringing it into the agent’s context at the right moment.
  * Retrieval is what enables an agent to answer questions about documents, policies, codebases, and other external knowledge sources.
 
* Retrieval in agent and chat applications is a mechanism for obtaining knowledge or memories stored in external, long-lived storage.
  * Unstructured knowledge includes conversation or task histories, facts, preferences, and other items needed to contextualize a prompt.
  * Structured knowledge, normally stored in databases or files, is accessed through native functions or plugins.

* Memories may include previous conversation threads, past agent experiences, facts or preferences about the user, and other experiential information.
  * The agent can access arbitrarily large memory stores because the storage lives outside the LLM, in a database, vector store, or filesystem that grows independently of any model’s context window.

* The context window is the limit on how much fits into a single prompt, and modern models range from roughly 200,000 to over a million tokens.
  * Retrieval is the bridge between unbounded external storage and bounded per-call context: the agent searches the larger store and brings only the most relevant pieces into the current call’s context.

* Table 6.1 demonstrates examples of different forms of knowledge and memory, their source, how they may be stored, and the retrieval/search process for augmentation.

| Source | Storage format | Retrieval mechanism
| - | - | - | 
| Memory (short-term)—previous conversation thread | Agent/user conversation thread stored as text | Provided automatically as message history
| Memory (long-term)—previous user conversations | Summarized memories stored as text or in a vector database (semantic) | Semantic/vector search
| Knowledge (unstructured), documents (PDFs) | Vector database (semantic) and text document index | Semantic/vector search and keyword search
| Knowledge (structured), database tables, structured logs | Same format as source | Relational database queries, log parsing

* Memory and knowledge, as shown in figure 6.1, are elements used to add further context and relevant information to a system prompt or agent instructions.
  * Agent and prompt instructions can be augmented with context ranging from information about a document to previous tasks, conversations, and other related information.
  * In both cases, knowledge and memory context are obtained from external sources, such as vector databases, document indexes, databases, and other places where data can be stored and retrieved through search.

  <img width="550" height="400" alt="image" src="https://github.com/user-attachments/assets/37a18b1d-20bb-4a20-b401-6f1256bda8f9" />

* Retrieval and augmentation are key elements for exposing knowledge and memory to agents.
  * Retrieval is the process of searching for information given some form of context, typically the user’s input.
  * Augmentation is the process of providing retrieved information as additional context in a prompt to an LLM.
 
* Knowledge is external information, such as documents, PDFs, database tables, and other external sources.
  * Likewise, memory is the structured or unstructured capture of experiences that may provide additional context to help answer a question or achieve a goal.
  * Both knowledge and memory data sources rely on retrieval to query the structured or unstructured information they contain.

### The basics of RAG (retrieval-augmented generation)
* RAG has become a popular mechanism for document chat and question-and-answer applications.
  * The user supplies a document, such as a PDF, the system embeds it into a vector store using an embedding model, and a separate LLM generates the answer using the chunks retrieved from that store.
  * The embedding model and the LLM are two different models doing two different jobs: the embedder encodes text into vectors for similarity search, and the LLM produces the final response.

* Figure 6.2 breaks RAG into two phases: ingestion and retrieval.
  * In ingestion, documents are loaded, transformed into context chunks, embedded as vectors, and stored in a searchable vector database.
  * In retrieval, a user query is embedded into the same vector space, the most similar chunks are pulled from the database, and those chunks become context for the LLM to generate an answer.

  <img width="550" height="450" alt="image" src="https://github.com/user-attachments/assets/e0f175c0-11b2-438b-ab20-e41107c2c4fe" />

* A user can query previously ingested and indexed documents by submitting a query.
  * The query is then embedded as a vector representation to search for similar chunks in the vector database.
  * Similar content is then used as context and added to the prompt as augmentation.
  * The prompt is sent to an LLM, which can use that context to help answer the query.

* For example, if the user queries “capital of France,” that query is converted to a dense vector representation using an embedding model.
  * The vector is then used to find similar matches in a vector database.
  * When a match is found (“capital of France is Paris”), it is returned and added to the prompt fed to the LLM, which uses that context to give an answer that is correct and grounded in retrieved knowledge.

* A vector database is a specialized data store designed for similarity search over vectors rather than exact lookup over rows.
  * Traditional databases answer questions like “find the row where user_id equals 42.”
  * Vector databases answer questions like “find the rows whose vectors are most similar to this query vector,” ranked by similarity score.

* The “dense” in dense vector database refers to the embeddings themselves.
  * Dense vectors pack semantic meaning into every dimension (typically 384 to 3,072 floating-point numbers per vector), unlike sparse vectors which are mostly zeros.
  * Popular vector databases in 2026 include Pinecone, Qdrant, Weaviate, Turbopuffer, and pgvector (a Postgres extension that adds vector search to a database you may already be running).
 
#### Why do agents need knowledge?
* LLMs are trained on vast sources of information, but their internal knowledge is fixed at training time.
  * An agent built on a model with a 2025 training cutoff cannot tell you today’s stock price, the current weather in Calgary, the latest exchange rate between CAD and USD, last night’s game scores, the most recent version of your company’s pricing policy, or anything that happened after the cutoff.

* Retrieval-augmented generation closes this gap by allowing the agent to retrieve current information from external sources at query time.
  * The model is no longer the only source of knowledge in the system; it is the reasoning layer on top of knowledge retrieved from documents, databases, APIs, or anywhere else the agent can access.
  * This shifts the agent from “what the model remembers from training” to “what the model can reason about given the current context.”

* Unstructured memory and knowledge concepts often rely on semantic similarity search rather than keyword matching, following the retrieval pattern shown in figure 6.2.
  * Semantic search compares the meaning of a query to the meaning of stored content using dense vector embeddings, so a query about “vehicles” can match content about “cars” even though the words are different.
  
* Figure 6.3 shows how memory uses the same embedding and vector database components, but with conversations as input rather than preloaded documents.
  * Parts of a conversation are embedded and saved in the vector database, and later turns of the same conversation (or future conversations) can retrieve the relevant previous content based on semantic similarity.

  <img width="550" height="400" alt="image" src="https://github.com/user-attachments/assets/969c2eb6-586a-498d-b8c6-f638dbfb5233" />

### Delving into semantic search and document indexing
* Document indexing transforms a document’s information so it can be semantically recovered.
* Semantic search finds content that matches a query by meaning rather than by surface keywords
* Most vector searches return a fixed top-K, typically the five or ten most similar matches.
* The search itself is approximate rather than exact.
  * Vector databases use approximate nearest neighbor algorithms that trade some accuracy for speed, so the “most similar” result is “very likely the most similar” rather than guaranteed.
* For example, the search term “dog.” If we were searching for the word, we would only find documents that mention it.
  * Using a semantic representation of “dog” allows us to match documents that may mention dogs, It can also match particular breeds like a cockapoo, or even puppy care and related activities

### Applying vector similarity search
* Term Frequency-Inverse Document Frequency (TF-IDF) is a classic technique that converts text into a sparse vector based on which words appear and how distinctive each word is across a corpus.
  * It is not a semantic representation, but it is a useful starting point because the mechanics are easy to follow.

* TF-IDF measures term importance, not meaning.
  * A query about “vehicles” will not match a document about “cars” under TF-IDF because the words are different, even though the meaning is the same.
  * This is the limitation that semantic embeddings (covered in the next section) are designed to solve.

* Semantic embeddings come from NNs trained to map text into a dense vector space where similar meanings end up near each other regardless of surface vocabulary.

* Review document_vector_similarity.py file, This example uses TF-IDF.
  * This numerical statistic reflects how important a word is to a document in a collection or set of documents.
  * It increases proportionally to the number of times the word appears in the document and is offset by the word’s frequency in the document set.
  * TF-IDF is a classic measure for understanding the importance of a word within a set of documents.

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/4b78837f-d7f0-4b9e-b53c-9d2508f16ed8" />

* Let’s break down TF-IDF into its two components using the sample sentence “The sky is blue and beautiful” and focusing on the word blue.
#### Term Frequency (TF) measures how frequently a term occurs in a document.
* the TF for blue is the number of times blue appears in the document divided by the total number of words in the document
  * Let’s calculate it:
    ```
    Number of times blue appears in the document: 1
    Total number of words in the document: 6
    TF = 1 ÷ 6TF = .16
    ```
#### Inverse Document Frequency (IDF) measures how important a term is within the entire corpus. 
* It is calculated by dividing the total number of documents by the number of documents containing the term and then taking the logarithm of that quotient.
  * In practice, implementations add a small constant to the denominator (log(N/(n+ε))) to avoid division by zero when a term does not appear in any document:
  ``` IDF = log(Total number of documents ÷ Number of documents containing the word) ```
* In this example, the corpus is a small collection of eight documents, and blue appears in four of these documents: ``` IDF = log(8 ÷ 4) ```

#### TF-IDF calculation
* The exact TF-IDF score value for the word blue in the sentence “The sky is blue and beautiful”:
  ```
  TF–IDF = TF × IDF

  TF = 1 ÷ 6 =>  0.1667
  IDF = log10(8 ÷ 4) => log10(2) => 0.30103 # Assuming the base of the logarithm is 10 (commonly used)

  TF–IDF = 0.1667 * 0.30103 => 0.05017 approximately
  ```
* Higher TF-IDF scores imply greater importance.

* TF-IDF is used here because it is simple to apply and understand.
  * With elements represented as vectors, we can measure document similarity using cosine similarity, which measures the cosine of the angle between two nonzero vectors.
  * This indicates how similar they are regardless of vector magnitude.

* Cosine similarity is the default choice for both sparse vectors (TF-IDF) and dense vectors (semantic embeddings) because it ignores magnitude and focuses on direction.
  * Two documents that share the same proportional mix of features are treated as similar, even if one is much longer than the other, which aligns with what we usually want from retrieval.
  * The alternative metrics (Euclidean distance, dot product) are sensitive to magnitude, which can be useful in some retrieval setups but often introduces noise due to differences in document length.

* Cosine similarity works well on TF-IDF in practice but has known limitations when vectors are extremely sparse.
* Semantic embeddings are dense by design, which is part of why retrieval quality improves when we move from TF-IDF to semantic embeddings in the next section.

* Figure 6.4 shows how cosine distance compares the vector representations of two pieces of text or text documents. 
  * Cosine similarity returns a value from –1 (not similar) to 1 (identical).
  * Cosine distance is a normalized value ranging from 0 to 2, derived by subtracting the cosine similarity from 1.
  * A cosine distance of 0 means identical items, and 2 indicates complete opposites.
  * In this example, the vectors are nonnegative and lie in [0,1], so the similarities will be between 0 and 1.
 
  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/27ee15ff-9657-4467-995e-657b6d26f6be" />

* Each sentence in the corpus is converted into a vector by TF-IDF, where each position in the vector corresponds to one term in the corpus vocabulary.
  * The value at each position is the TF-IDF score for that term in that sentence, so a sentence with five hundred unique terms in a corpus of ten thousand unique terms becomes a vector of length ten thousand, mostly zeros, with values at the positions corresponding to the sentence’s terms.

* The cosine similarity function compares vectors pairwise.
  * Comparing every sentence against every other sentence produces a matrix where row i, column j contains the similarity score between sentence i and sentence j.
  * The matrix is symmetric (similarity from A to B equals similarity from B to A) and has ones on the diagonal (every sentence is identical to itself).

* Listing 6.2 shows this computation using the cosine_similarity function from scikit-learn.
  * The computed matrix is stored in the cosine_similarities variable, and the input loop allows the user to select a document to view its similarity scores relative to the others.
  * Looking at a row of the matrix tells you how similar one document is to every other document in the corpus.
  
  <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/f973b514-4aee-47c2-97a1-0f6813111ea6" />

* Figure 6.5 shows the output, After you select a document, you’ll see the similarities among the various documents in the set.
  * A document will have a cosine similarity of 1 with itself.
  * Note that you won’t see a negative similarity because of the TF-IDF vectorization.

  <img width="500" height="300" alt="image" src="https://github.com/user-attachments/assets/a9f338c1-2a88-401b-b61f-9779de2abef9" />

####  00_document_vector_similarity.py Explanation [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/00_document_vector_similarity.py)
* Cosine Similarity Matrix:
  ```
  Document 0: [1.         0.59249712 0.16727039 0.05660367 0.07364022 0.54192842  0.70483571 0.36245355]
  Document 1: [0.59249712 1.         0.         0.04770255 0.23661957 0.1427026   0.36091953 0.        ]
  Document 2: [0.16727039 0.         1.         0.         0.         0.64545484  0.15579297 0.62788146]
  Document 3: [0.05660367 0.04770255 0.         1.         0.49384118 0.03551232  0.02635988 0.        ]
  Document 4: [0.07364022 0.23661957 0.         0.49384118 1.         0.0462008   0.03429366 0.        ]
  Document 5: [0.54192842 0.1427026  0.64545484 0.03551232 0.0462008  1.          0.42588767 0.86943063]
  Document 6: [0.70483571 0.36091953 0.15579297 0.02635988 0.03429366 0.42588767  1.         0.33758345]
  Document 7: [0.36245355 0.         0.62788146 0.         0.         0.86943063  0.33758345 1.        ]
  ```

  |Image | Image | Image | Image |
  |-|-|-|-|
  | <img width="477" height="431" alt="image" src="https://github.com/user-attachments/assets/c556194b-7721-4c7e-9689-0b7f85df4e68" /> |   <img width="437" height="412" alt="image" src="https://github.com/user-attachments/assets/844c7863-9400-4a0c-a5fa-ae1feebc3039" /> | <img width="447" height="402" alt="image" src="https://github.com/user-attachments/assets/0ddd795f-2135-4b74-8e0a-48c660a46e39" /> | <img width="410" height="400" alt="image" src="https://github.com/user-attachments/assets/9b8ee299-ef42-4904-b45e-ab7a9cd8d4e5" />
  | <img width="422" height="402" alt="image" src="https://github.com/user-attachments/assets/e3622cff-8e34-48c6-b04f-4b04fdb36e8e" /> |   <img width="422" height="392" alt="image" src="https://github.com/user-attachments/assets/543ef520-1448-4be1-9641-810b3732eae3" /> | <img width="405" height="392" alt="image" src="https://github.com/user-attachments/assets/e7b9071a-bc70-462b-bc90-ec511992a33b" /> | <img width="437" height="411" alt="image" src="https://github.com/user-attachments/assets/979d32e1-34e2-47e8-af4b-2abfa4856d8e" />

| Code | Explanation | | 
| - | - | - |
| <img width="490" height="777" alt="image" src="https://github.com/user-attachments/assets/cb8f7324-cba4-42e7-9592-3526b98c3207" /> | <img width="452" height="746" alt="image" src="https://github.com/user-attachments/assets/28923b61-785a-41d3-bbea-accf8b67c5f4" /> | <img width="495" height="707" alt="image" src="https://github.com/user-attachments/assets/2b4e9ebc-ae69-4e8d-af76-530b4f629231" />

| NormalizedTFIDF   | Explanation | - |
| - | - | - |
| <img width="736" height="737" alt="image" src="https://github.com/user-attachments/assets/fb4f0427-2948-4b3c-9ac8-55619aa058f6" /> | <img width="650" height="746" alt="image" src="https://github.com/user-attachments/assets/b47793f4-5369-4eca-807a-a81e69c35f8d" /> | <img width="542" height="272" alt="image" src="https://github.com/user-attachments/assets/0563a26c-bec0-4ab6-944e-d23bb7743959" />

* Matrix Explanation for "0.59249712" from ```Document 0: [1. 0.59249712 0.16727039 0.05660367 0.07364022 0.54192842  0.70483571 0.36245355]```
  
| Matrix | Explanation |
| - | - |
| <img width="630" height="762" alt="image" src="https://github.com/user-attachments/assets/c635d91f-9a8e-4013-a3ed-bec4a62287e7" /> | <img width="496" height="656" alt="image" src="https://github.com/user-attachments/assets/562174a4-2e82-4624-a915-81d3bcb07852" />

| A=1, B= | how & explain | - |
| - | - | - |
| <img width="556" height="801" alt="image" src="https://github.com/user-attachments/assets/332d220f-34b2-4e81-ae73-b882afcc7688" /> | <img width="636" height="377" alt="image" src="https://github.com/user-attachments/assets/9638bb32-da45-41a3-9149-8d9d7577e36b" /> | <img width="462" height="832" alt="image" src="https://github.com/user-attachments/assets/3ee37e48-30aa-4f76-9da8-b41fa9094db5" />

  <img width="565" height="237" alt="image" src="https://github.com/user-attachments/assets/588521e5-f524-4891-adff-4a7bad776697" />

## Vector databases and similarity search
* After vectorizing documents, they can be stored in a vector database for later similarity searches.
   * document_vector_database.py, This code demonstrates creating a vector database in memory and allows users to enter text to search the database and return results.
   * The returned results show the document text and the similarity score.

   <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/5721a006-10ae-47e6-9c2d-3f3ae82d488c" />

### Demystifying document embeddings
* TF-IDF is a purely statistical method that captures word importance based on frequency.
   * It does not attempt to capture semantic meaning
   * For queries where the exact terms matter (looking up a specific name, code, or rare keyword), TF-IDF is fast, predictable, and often more accurate than semantic embeddings.

* The limitation is that TF-IDF cannot match by meaning.
   * A query about “vehicles” will not match a document about “cars” because the surface words differ, regardless of how related the concepts are.
   * Semantic embeddings address this by mapping text into a vector space where related meanings end up near each other

* In production, the strongest retrieval systems often combine both.
   * Hybrid retrieval, runs a TF-IDF (or BM25) search alongside a semantic embedding search and merges the results, giving the system both exact-keyword precision and meaning-based recall.

* Embedding networks are neural networks trained to map text into dense vectors where semantically similar text ends up near similar coordinates.
   * Pretrained models are available from OpenAI, Anthropic, Cohere, Hugging Face, and open-source projects like sentence-transformers.
   * The output is typically a vector of 384 to 3,072 floatingpoint numbers depending on the model.

* TF-IDF dimensions have human-readable meanings (each position corresponds to a known term), while neural embedding dimensions have learned meanings the network creates for itself.
   * The vectors are interpretable through their relationships (similarity, distance, direction) but not through their individual values.

* use an OpenAI embedding model, strong general-purpose embeddings that work well across a wide range of common content, though they are not perfect.
   * They encode biases from their training data, missnuances in specialized domains (legal, medical, code, languages with limited training data), and can behave inconsistently across very different content types.

* Listing 6.4, code that uses OpenAI to embed the documents into vectors, which are then reduced to three dimensions and rendered into a plot.

   <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/00cf93f4-4ca8-45d7-958d-58b37ebc5cd1" />

* When a document is embedded using an OpenAI model, the text is transformed into a 1536-dimensional vector.
   * We can’t visualize that many dimensions, so we use a dimensionality reduction technique, principal component analysis (PCA), to convert the 1536-dimensional vector to 3 dimensions.

* Figure 6.6, by reducing the embeddings to 3D, we can plot them to show how semantically similar documents are grouped.

  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/52701379-558b-497b-8e58-49320d5b9d86" />

  <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/bc9ac69a-c9e6-42d2-afff-13e8c2d1cb30" />

* 02_document_visualizing_embeddings.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/02_document_visualizing_embeddings.py)

### Querying document embeddings from Chroma DB
* Chroma DB is an excellent local vector store for development or small-scale projects
  
* Listing 6.5, document_query_chromadb.py file, the results are scored by distance and not by similarity.
   * Cosine distance is determined by this equation: Cosine Distance(A,B) = 1 – Cosine Similarity(A,B)
      * This means that cosine distance ranges from 0 for the most similar items to 2 for items that are semantically opposite in meaning.

   <img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/ed30636b-cc6d-4652-82db-ba4a5d73013b" />

* As the earlier scenario demonstrated, you can query the documents using semantic meaning rather than just key terms or phrases.
   * These scenarios should allow you to see how the retrieval pattern works.
   * With this background in place, let’s see how to build practical RAG agents.

* 03_document_query_chromadb.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/03_document_query_chromadb.py)

## Building practical RAG knowledge agents
### Everything begins with search and relevance
* Vector/similarity search works well because it generally returns documents with the same meaning.
   * Then we feed all documents with similar meanings into an LLM/agent, which sorts out the relevant information.
   * But this approach can create several problems.
   * Table 6.2 highlights several common problems with using only vector/similarity search for context retrieval.
 
  <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/15ba80e3-ad3b-4fa3-9a07-2597ce5ad3ac" />

* Table 6.3 describes the more common of these techniques, their pros and cons, and typical use cases.

   <img width="550" height="200" alt="image" src="https://github.com/user-attachments/assets/05f4a48e-439d-46a2-9024-3babfa606bd5" />

   <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/ca76cab0-38b0-4d11-839a-5b2054355faf" />

### Building a vector search RAG agent
*  create a simple agent that loads a movie script, chunks it into sections, and embeds those chunks into semantic vectors.
   *  Then we’ll feed those vectors into a vector database (Chroma DB) for later retrieval using a search_script tool.
   *  The result is a RAG agent that has knowledge of the particular movie script previously indexed.
 
* Provide the agent with a role, instructions, and a final directive to ensure all answers are grounded in the documents it finds.
   * <u>```Grounding```</u> means constraining the agent’s response to information that appears in the retrieved context, rather than letting the model fall back on its training data.
   * Without explicit grounding instructions, the model will often answer from its internal knowledge, which is what we call <u>```hallucination```</u> when the answer is wrong and contradicts the retrieved documents

* The agent designer’s job is to tell the model that the retrieved context is the authoritative source for this task and that the model should defer to it.

* Several prompt patterns reliably enforce grounding.
   * The strongest is an explicit instruction like “answer only using information from the provided context; if the context does not contain the answer, say so.”
   * Adding a citation requirement (“for each claim, cite the source document and quote”) reinforces grounding because the model has to commit to a retrieved source for every statement.
   * Asking the model to first quote the relevant passages and then answer (“first identify the passages that address the question, then write your answer based only on those passages”) makes the grounding step explicit in the reasoning trace.

<img width="350" height="400" alt="image" src="https://github.com/user-attachments/assets/ddc76ea8-b696-4130-85b5-e2a8e339512a" />

<img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/b8cb49f3-4a42-448b-ab76-f37ddec48b5b" />

* the agent can faithfully answer the first question.
   * But because it is prompted to be grounded, it cannot answer the second  question.
   * The reason it cannot answer the time question is that vector search is not granular enough to pick up this key term. Instead, we need to combine our agent with hybrid vector and keyword search.

* Why chunking?
   * Suppose the script contains 2,000 tokens, With a maximum of 200 tokens per chunk: 2000 / 200 = 10 chunks 
   * Because searching smaller sections of the script is more efficient than searching the entire movie script every time.

* 04_RAG_agent_vector.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/04_RAG_agent_vector.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/04_RAG_agent_vector_sd.md)
  
#### Grounding
* When developing RAG systems and agents, you almost always insist that the model ground its answers in the retrieved content.
   * Grounded answers reference and align with the source documents, knowledge, or memories the agent retrieved, rather than relying on the model’s training data.
   * Without grounding, the agent will often answer from its internal parameters, which may occasionally be correct but more often produce hallucinations that ignore or contradict the retrieved context.

* Grounding has degrees worth understanding.
   * Weak grounding means the answer is generally consistent with the retrieved content but may include outside information or loosely paraphrase.
   * Strong grounding means every claim in the answer can be traced back to a specific passage in the retrieved context, usually with explicit citations.
   * The right degree of grounding depends on the application.
   * Customer-facing assistants, legal and medical applications, and any system where wrong answers carry consequences need a strong grounding with verifiable citations.
   * Internal research tools, brainstorming assistants, and exploratory agents can usually run with weak grounding, where the retrieved content shapes the answer without strictly bounding it.

* Grounding is not just a prompt-level concern.
   * It runs through the whole retrieval stack:
      * the quality of the chunks (poorly segmented documents make grounding harder),
      * the relevance of the retrieval (irrelevant chunks force the model to either ignore them  or be misled by them),
      * and the evaluation framework (you cannot tell if grounding is working without measuring it).
   * Treating grounding as something you add at the prompt and stop thinking about is one of the most common RAG mistakes.
   * Always pair grounding instructions with a way to verify they are working.
   * Spot-checking outputs against the retrieved context, automated checks that every claim cites a source, and evaluation suites that test for hallucination rate are all common techniques.
   * The grounding instruction alone tells the model what you want; the verification tells you whether the model is actually doing it.
 
### Building a hybrid search RAG agent
* Many methods and tools provide hybrid search, and most embed the hybrid search mechanism within the tool.
   * A vector search and a keyword search run in tandem when a query arrives, each returning its own ranked list of results.
   * Because keyword and vector search scores are not directly comparable (BM25 scores and cosine similarity scores live on different scales), a fusion function combines the two ranked lists into a single ranked output.

* [Reciprocal Rank Fusion (RRF)] is the most common fusion function, it is the default in most production hybrid search systems.
   * RRF ignores the raw scores entirely and works only with each result’s rank position in its respective list.
   * The fused score for any document is calculated as the sum of 1/(k + rank) across both lists, where k is a small constant (typically 60).
   * Documents that appear high in both lists end up with the highest fused scores, which is the property hybrid search is designed to exploit.

* The advantage of RRF is that it does not care how the underlying scores were produced or how they are calibrated.
   * A document ranked first in keyword search and first in vector search will rank first in the fusion regardless of whether keyword search returned scores of 0.95 and 0.92 or vector search returned scores of 23.1 and 22.8.
   * This rank-only approach is what makes RRF robust across different search backends and tunable across different domains.

* Figure 6.7 demonstrates how this approach works with search tools, providers, and agents.
   * a query passed to a hybrid search tool that uses vector and keyword methods.
   * After the search is performed, the search service internally reranks the documents using a merged scoring mechanism called [Reciprocal Rank Fusion(RRF)].
   * The results with the new score are then returned.

   <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/64be688a-7d5a-49c1-a4c2-f9e59c287bf4" />

* When using agents, apply hybrid search by allowing the agent to decide when and how to use a vector search function and a keyword search function.
   * After the documents are returned from both functions, the agent determines their relevance and answers the query appropriately, given the context.
  
* Listing 6.7, agent for implementing a hybrid RAG agent with access to keyword and vector search tools.
   * Pay attention to the instructions provided to the agent and the addition of references for each answer, grounding the answer, provide references for each answer it gives.
   * This additional restriction enforces diligence in aligning the answer with the knowledge context.
   * Finally, we can see that the agent has the agency to determine which documents are relevant to answer and cite.

   <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/3d9bdd9c-4540-4799-b505-2d1651813a47" />

* Extend this hybrid example to support other search methods on the data or on complementary data, such as a relational or graph database.
   * Before MCP, building these hybrid search tools added complexity to the process of building an agent.
   * With MCP, we can easily add memory and knowledge to agents.

* 05_RAG_agent_hybrid.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/05_RAG_agent_hybrid.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/05_RAG_agent_hybrid_sd.md)

## Adding memory to agents with MCP
* RAG for knowledge or memory is a powerful concept that lets agents extend beyond their fixed model.
   * Implementing these systems effectively can be complex.
   * This is where MCP really shines, because it can provide numerous out-of-the-box tools to power agent knowledge and memory.

### Understanding memory form and agent function
* Memory in agents borrows vocabulary from human cognitive memory because the categories (short-term, long-term, episodic, semantic) are useful for organizing different storage and retrieval patterns.
   * The vocabulary is a tool, not a model.
   * Agent memory is built from databases, vector stores, and context windows, none of which behave like biological memory.
   
* Context window content is sometimes called [short-term memory], and external storage is sometimes called [long-term memory],
   * but distinction: what is bounded by the per-call context limit versus what lives outside it.

* [Sensory memory] in AI is a way of describing multimodal retrieval: the same retrieval mechanics applied to images, audio, and other modalities beyond text.
   * The agent can retrieve a similar image from a vector-indexed store of past images, or pull relevant audio from a sound database, using the same embed-and-search pattern as text retrieval.

* [Short-term/working memory] in AI acts as an active memory buffer for conversation history.
   * It holds a limited amount of recent input and context for immediate analysis and  response generation.
   * In agents and agent applications, short-term working memory is the workspace the agent or agents use.
   * This could be something as simple as the conversation thread or a more complex blackboard workspace.

* [Long-term memory] in AI is storage relevant to the agent’s or user’s life.
   * Semantic memory provides a robust capacity to store and retrieve global and local facts and concepts.
   * This form of memory may extend beyond semantics to include search mechanisms such as keyword, relational, and graph databases.

<img width="650" height="350" alt="image" src="https://github.com/user-attachments/assets/1129d92a-5fef-4aba-aae8-18f4fc34db88" />

<img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/51eb53e8-8680-41a1-81f4-c8b95da359c8" />

### Attaching a graph database for memory using MCP
* Graph databases and Graph RAG are excellent patterns for helping the agent understand relationships between entities, types of entities, and observations about them.
   * The flexibility of this knowledge and memory store allows the agent to query based on entities, entity types, and observations about those entities.
   * figure 6.10, this forms the original Back to the Future script’s basic graph (memory graph or knowledge graph).

<img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/88c3bafa-bd3c-4bf1-8e32-70f0d8f840e1" />

* Now the entities and relationships in the figure are more representative of the knowledge graph that represents the ```Back to the Future``` script.
   * But the entities, relationships, and observations could equally describe long-term memories of conversations or agent activity.


* Listing 6.8, the basic implementation of an agent that can use long-term memory.
   * Run the code, and you can chat with the agent, ask it to remember things, describe relationships, and make observations about entities.
   * To prepopulate the memory with the Back to the Future script, run the [03_create_memories_mcp.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/06_create_memories_mcp.py) OR [07_mcp_memory_agent.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/07_mcp_memory_agent.py) file to create graph memories (knowledge) you can explore.

<img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/8552b4fb-422c-4366-ac5d-4b04fcc29bb8" />

* Run the code, you can converse with the agent, and it will remember various facts, relationships, and observations.
   * The memory MCP server exposes a small set of tools (typically add_observation, add_relationship, query_facts, and similar) that the agent calls when something is worth remembering or worth looking up.
   * The agent decides what to store and when to retrieve based on the conversation and its system prompt.

* Underneath, the server stores observations in a graph database where nodes represent entities (people, places, concepts), and edges represent relationships between them.
   * Adding “Micheal lives in Calgary” creates two nodes (Micheal, Calgary) and an edge labeled “lives_in” between them.
   * Retrieving facts about Micheal traverses the graph from the Micheal node along its outgoing edges, which is efficient because the database is optimized for relationship traversal rather than row-by-row scanning.

* Using a graph database makes some queries fast (find everything connected to this entity) but has limitations.
   * It struggles with fuzzy matching (“does Micheal live somewhere cold” requires inference beyond the literal “lives_in” edge),
   * it requires the agent to extract structured facts cleanly (which the LLM does imperfectly), and
   * it scales differently than vector stores when relationships become numerous and densely connected.

* For example, if we started talking about Doc as an entity and discussed various observations, the agent would create an entity called Doc and add observations about it.
   * But the next time we talked to the agent, if we mentioned Doc Brown, the agent might rightly assume this was a new entity.

* The fix for this is to create a hybrid memory solution that stores and queries information using multiple forms of search and retrieval.
   * For instance, you could use a hybrid memory agent that uses both graph and semantic memory

* 08_mcp_memory_manage_agent.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/08_mcp_memory_manage_agent.py)

### Creating hybrid memory systems with MCP
* Use MCP servers for graph and semantic memory, agent to use both memory types is in the agent instructions.
   * Listing 6.8 shows the instructions provide to the hybrid memory agent to use both graph and semantic stores for memory.

* Make sure the agent uses both forms of memory in a structured way.

* This means that, unlike the hybrid knowledge agent, which decided which type of search to perform (semantic or keyword), the memory agent uses both for all interactions.
   * The following is the basic flow the hybrid memory agent follows when searching its memory:
      1. User enters a statement or query.
      2. The agent searches the semantic store for documents that match the same meaning.
      3. Agent interprets entities and observations from the returned semantic documents.
      4. The agent searches the graph memory for entities and observations found in semantic documents.
      5. Agent updates semantic and graph memory based on user statements or queries.
      6. Based on these retrieved semantic/graph memories, the agent responds.

* Combining these search and retrieval patterns makes the agent’s memory more useful for finding relevant information.
   * Extending it further with keyword search, relational databases, or other backends depends on use case.

* The memory examples in this chapter run in-memory or in local stores that disappear when the process stops, so they are useful for learning
   * The MCP server is a thin wrapper; the real work is in the storage backend, the extraction logic that decides what to remember, and the retrieval logic that decides what to surface.

* Production memory needs more than the examples show: persistent storage, access control, observability, eviction policies for stale facts, and evaluation for retrieval quality.

### Semantic augmented memory and applications to semantic, episodic, and procedural memory
* Psychologists categorize memory into multiple forms, depending on what information is remembered.
   * [Semantic], [episodic], and [procedural] memory all represent different types of information.
   * [Episodic] memories are about events, [procedural] memories are about processes or steps, and [semantic] memories represent meaning and can include feelings or emotions.
 
* Episodic and procedural memories fit well within the relational database search/retrieval pattern, where you can record events (episodic) and steps or processes (procedural).
   * But, like other hybrid forms, you may also want to record these memories in semantic/vector storage for more general retrieval.
   * Figure shows the semantic memory augmentation process that could be applied to episodic and procedural memories.
   
   <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/39c1cab2-6940-46ef-b28b-ea240dc26886" />

* Memory augmentation generates additional questions relating to the query or statement, event, or procedural step.
   * Essentially, we want to link these memories to the questions or statements a user may use to find them.
   * You can think of this as reverse engineering the meaning and projecting what questions a user may ask to retrieve these memories.
 
* 09_hybrid_memory_agent.py- [code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/09_hybrid_memory_agent.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/09_hybrid_memory_agent_sd.md) / [Improved Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/09_hybrid_memory_agent_improved.py)

### Uncluttering memory with compression and forgetting
* memory stores can become cluttered with redundant information and unrelated details over time.
   * Internally, our minds deal with memory clutter by compressing or summarizing memories.
   * Our minds remember more significant details over less important ones and memories accessed more frequently.

* We can apply similar principles of memory compression to agent memory and other retrieval systems to extract significant details.
   * The principle of compression is identical to semantic augmentation, but it adds another layer.
   * That layer collects memories into sets and then summarizes each set into a single memory.
   * This pattern works best with semantic memory, but there is no reason it could not be applied to graph knowledge, keywords, or relational databases.

* Figure 6.12 shows the process of memory/knowledge compression.
   * Memories or knowledge are first clustered using an algorithm such as k-means.
   * Then, the groups of memories are passed through a compression function, which summarizes and collects the items into more succinct representations.
 
<img width="550" height="300" alt="image" src="https://github.com/user-attachments/assets/dd1ef629-e87c-4721-8447-99ba4be6c8ce" />

* Compressing memories and even knowledge is generally recommended if the number of items in a cluster is large or unbalanced.
   * Generally, though, if an inspection of the items in a store reveals repetitive or duplicate information, it’s a good time for compression.

* The following is a summary of use cases for applications that would benefit from compression.

#### The case for knowledge compression
* Knowledge retrieval and augmentation have also been shown to benefit significantly from compression.
   * Results will vary by use case, but generally, the more verbose the source of knowledge, the more it will benefit from compression.
   * Documents that feature literary prose, such as stories and novels, will benefit more than, say, a codebase.
   * But if the code is likewise very repetitive, compression could also prove beneficial.

#### The case for how often you apply compression
* Memory often benefits from periodic compression, whereas knowledge stores typically help only on the first load.
   * How frequently you apply compression depends greatly on memory use, frequency, and quantity.
   * The case for applying compression more than once Multiple simultaneous passes of compression have been shown to improve retrieval performance.
   * Other patterns have also suggested using memory or knowledge at various compression levels. For example, a knowledge store is compressed twice, resulting in three different levels of expertise.

#### The case for blending knowledge and memory compression
* If a system is specialized to a particular source of knowledge and employs memories, there may be opportunities to further optimize and consolidate stores.
   * Another approach is to populate memory directly with a document’s starting knowledge.

#### The case for multiple memory or knowledge stores
* In more advanced systems, we’ll examine agents that employ multiple memory and knowledge stores relevant to their workflow.
   * For example, an agent could employ individual memory stores in its conversations with individual users.
   * It could also include the ability to share different groups of memories with different groups of individuals.
   * Memory and knowledge retrieval are cornerstones of agentic systems, and we can now summarize what we covered and review some learning exercises in the next section.

#### The case for forgetting
* Combining these search and retrieval patterns makes the agent’s memory more useful for finding relevant information.
   * Extending it further with keyword search, relational databases, or other backends depends on use case.

* Production memory needs more than the examples show: persistent storage, access control, observability, eviction policies for stale facts, and evaluation for retrieval quality.
   * In regulated industries like healthcare, finance, and law, eviction is also a compliance question, since data retention requirements can make aggressive pruning legally problematic, and over-eager forgetting can create as much risk as never forgetting.
   * The patterns here are the foundation; the operational work is its own project.

* Whether you apply memory compression or forgetting depends on your use case and the information you need your agent to remember.
* If an agent’s memory is filled with repetitive memories, forgetting can be beneficial.
* Compression is better suited when you have numerous similar memories with minor differences.
