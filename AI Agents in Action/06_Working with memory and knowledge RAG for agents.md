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











