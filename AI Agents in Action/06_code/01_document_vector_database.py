import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Sample Documents
documents = [
    "The sky is blue and beautiful.",
    "Love this blue and beautiful sky!",
    "The quick brown fox jumps over the lazy dog.",
    "A king's breakfast has sausages, ham, bacon, eggs, toast, and beans",
    "I love green eggs, ham, sausages and bacon!",
    "The brown fox is quick and the blue dog is lazy!",
    "The sky is very blue and the sky is very beautiful today",
    "The dog is lazy but the brown fox is quick!"
]

# Step 1: Vectorize with TF-IDF Vectorizer
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(documents)

# Step 2: Store vectors in a simple vector database (here, a list)
vector_database = X.toarray()

# Step 3: Cosine Similarity Search Function
def cosine_similarity_search(query, database, vectorizer, top_n=5):
    query_vec = vectorizer.transform([query]).toarray()
    print("Query Vector:", query_vec)
    similarities = cosine_similarity(query_vec, database)[0]
    print("Similarities:", similarities)
    top_indices = np.argsort(-similarities)[:top_n]  # Top n indices
    return [(idx, similarities[idx]) for idx in top_indices]

# Input Loop for Search Queries
while True:
    query = input("Enter a search query (or 'exit' to stop): ")
    if query.lower() == 'exit':
        break
    top_n = int(input("How many top matches do you want to see? "))
    search_results = cosine_similarity_search(query, vector_database, vectorizer, top_n)
    
    print("Top Matched Documents:")
    for idx, score in search_results:
        print(f"- {documents[idx]} (Score: {score:.4f})")

    print("\n")

'''
Enter a search query (or 'exit' to stop): blue
How many top matches do you want to see? 3
Query Vector: [[0. 0. 0. 0. 1. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0.]]
Similarities: [0.40803537 0.34387041 0.         0.         0.         0.25599545  0.19001881 0.        ]
Top Matched Documents:
- The sky is blue and beautiful. (Score: 0.4080)
- Love this blue and beautiful sky! (Score: 0.3439)
- The brown fox is quick and the blue dog is lazy! (Score: 0.2560)

Enter a search query (or 'exit' to stop): java
How many top matches do you want to see? 3
Query Vector: [[0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0.  0. 0. 0. 0.]]
Similarities: [0. 0. 0. 0. 0. 0. 0. 0.]
Top Matched Documents:
- The sky is blue and beautiful. (Score: 0.0000)
- Love this blue and beautiful sky! (Score: 0.0000)
- The quick brown fox jumps over the lazy dog. (Score: 0.0000)

Enter a search query (or 'exit' to stop): is
How many top matches do you want to see? 3
Top Matched Documents:
- The brown fox is quick and the blue dog is lazy! (Score: 0.5120)
- The dog is lazy but the brown fox is quick! (Score: 0.4981)
- The sky is blue and beautiful. (Score: 0.4080)
'''
