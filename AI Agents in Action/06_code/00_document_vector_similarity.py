import plotly.graph_objects as go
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

# Vectorization using TF-IDF
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(documents)

#print("TF-IDF Feature Names:")
#print(vectorizer.get_feature_names_out())

#print("TF-IDF Matrix:")
#print(X.toarray())

# Calculating Cosine Similarity
cosine_similarities = cosine_similarity(X)

#print("Cosine Similarity Matrix:")
#for i, row in enumerate(cosine_similarities):
#    print(f"Document {i}: {row}")

while True:
    # User input for selecting a document
    selected_document_index = input(f"Enter a document number (0-{len(documents)-1}) or 'exit' to quit: ").strip()
    
    if selected_document_index.lower() == 'exit':
        break

    if not selected_document_index.isdigit() or not 0 <= int(selected_document_index) < len(documents):
        print("Invalid input. Please enter a valid document number.")
        continue

    selected_document_index = int(selected_document_index)

    # Extracting similarity scores for the selected document
    selected_document_similarities = cosine_similarities[selected_document_index]

    # Truncate long document texts for x-axis labels
    x_axis_labels = [doc[:50] + "..." if len(doc) > 50 else doc for doc in documents]

    # Plotting the cosine similarity
    fig = go.Figure([go.Bar(x=x_axis_labels, 
                            y=selected_document_similarities)])

    fig.update_layout(title=f"Cosine Similarities of '{documents[selected_document_index][:50] + '...' if len(documents[selected_document_index]) > 50 else documents[selected_document_index]}' with Others",
                      xaxis_title="Document",
                      yaxis_title="Cosine Similarity",
                      xaxis={'tickangle': 45})  # Rotate x-axis labels for better readability

    fig.show()

'''
TF-IDF Matrix: Explanation
The TF-IDF Matrix tells you how important each word is in each document.

In your example:
- Rows represent documents (8 documents).
- Columns represent unique words (28 words => "TF-IDF Feature Names:").
- Each value represents the TF-IDF score of a particular word in a particular document.
Let's understand it step by step

1. How to read the matrix
  For example, the first row represents:   Document 0:   "The sky is blue and beautiful."   Its TF-IDF values are:
  Word	    TF-IDF score
  and	      0.3216
  bacon	    0
  beautiful	0.4654
  blue	    0.4080
  is	      0.4080
  sky	      0.4654
  the	      0.3612
  
  All other words have a score of 0.
  
  Why are some values zero?  Because those words do not appear in Document 0.
    For example:
    - bacon = 0 because Document 0 doesn't contain bacon.
    - sky = 0.4654 because Document 0 contains sky.
    - beautiful = 0.4654 because Document 0 contains beautiful.

2. Why is the TF-IDF score different for each word?

  TF-IDF = TF × IDF
    Where:
    - TF (Term Frequency): How frequently a word appears in a document.
    - IDF (Inverse Document Frequency): How rare or common that word is across all documents.
    
  The formula used by scikit-learn is: IDF(t)= ( log( (N+1) / (DF(t)+1) ) ) + 1
    Where:
    - N = Total number of documents (8).
    - DF = Number of documents containing that word.
  
  For example:
    Word: blue, It appears in documents 0, 1, 5 and 6.
      DF(blue)=4
      IDF(blue)=log(9/5)+1
      IDF(blue) = approx 1.588
  
    Word: beautiful, It appears in documents 0, 1 and 6.
      DF(beautiful)=3
      IDF(beautiful)=log(9/5)+1
      IDF(beautiful)\approx 1.811
  
  Beautiful gets a higher IDF because it appears in fewer documents.

3. NormalizedTFIDF 
  Scikit-learn's TfidfVectorizer() applies L2 normalization by default.
  This means it adjusts the TF-IDF scores so that the total squared values in each row add up to 1.
  Formula:  NormalizedTFIDF = TFIDF(t,d) / sqrt(sum_{t in d} TFIDF(t,d)^2)
  
  Let's calculate Normalized TF-IDF for blue and beautiful in Document 0.
  
  Document 0:   "The sky is blue and beautiful."
  Step 1: Calculate TF-IDF before normalization,   Using your scikit-learn results:
    Word	    TF	IDF	  TF × IDF
    blue	    1/6	1.588	0.2647
    beautiful	1/6	1.811	0.3018
    Here:
    - TF = 1/6 because each word appears once in a document containing 6 words.
    - IDF is higher for beautiful because it appears in fewer documents.

  Step 2: Calculate the normalization denominator, First, calculate the TF-IDF scores for all six words in Document 0:
    Word	    TF-IDF
    and	      0.2083
    beautiful	0.3018
    blue	    0.2647
    is	      0.2647
    sky	      0.3018
    the	      0.2342

    Now square each value, add them, and take the square root: D= sqrt(sum TFIDF^2) => D=sqrt(0.2083^2+0.3018^2+0.2647^2+0.2647^2+0.3018^2+0.2342^2) => D = 0.6487 approx 

  Step 3: Normalize BLUE, NormalizedTFIDF(blue)= 0.2647/ 0.6487 => 0.4080
  Step 4: Normalize BEAUTIFUL, NormalizedTFIDF(beautiful)=0.3018/0.6487 => 0.4654
  
'''
'''
Cosine Similarity Matrix: Explanation

Step 1: Take the two documents 
  Document 0: "The sky is blue and beautiful."
  Document 1: "Love this blue and beautiful sky!"
  They share four words: blue, beautiful, sky, and

Step 2: Get their TF-IDF vectors, From your TF-IDF matrix, the vectors are:
  Document 0: A=[0.321567, 0.465380, 0.408035, 0.465380] These correspond to and, beautiful, blue, and sky.
  Document 1: B=[0.270999, 0.392197, 0.343870, 0.392197] These are the corresponding values for the same four words in Document 1.
  The other words have zero values in one of the documents, so they contribute nothing to the calculation.

Step 3: Multiply corresponding values
  Cosine similarity uses the dot product: A . B= sum (A_i *  B_i) =>  (0.321567 * 0.270999) + (0.465380 * 0.392197) + (0.408035 * 0.343870) + (0.465380 * 0.392197) => 0.5925

  The individual results are approximately:
  Word	    Multiplication	      Result
  and	      0.321567 × 0.270999	  0.0871
  beautiful	0.465380 × 0.392197	  0.1825
  blue	    0.408035 × 0.343870	  0.1403
  sky	      0.465380 × 0.392197	  0.1825
  Total		0.5925

Step 4: Apply the cosine similarity formula
  Normally: Cosine(A,B)=(A.B)/(||A|| * ||B||) => (0.592497)/(1 * 1) => 0.592497
  Because TF-IDF vectors are already L2-normalized: ||A||=1, ||B||=1

  Document 0: [1.         "0.59249712" 0.16727039 0.05660367 0.07364022 0.54192842  0.70483571 0.36245355]

||A||=1, ||B||=1 Explanation

  1. What does ||A|| mean?
    The symbol ||A|| means the magnitude (length) of vector A.
    To calculate vector length, we use: ||A||= sqrt{a_1^2+a_2^2+a_3^2+...+a_n^2}
        Let's take Document 0, Its TF-IDF vector has 6 non-zero values: A=[0.321567, 0.465380, 0.408035, 0.465380, 0.408035, 0.361182]

  2. Calculate the length of Document 0,  Square each value, add them, and take the square root:
    ||A||=sqrt(0.321567^2+0.465380^2+0.408035^2+0.465380^2+0.408035^2+0.361182^2) =>  sqrt(1.0000) => 1

  3. What about Document 1? 
    B    = [0.270999, 0.392197, 0.343870, 0.392197, 0.454501, 0.542313]
    ||B||= sqrt(0.270999^2+0.392197^2+0.343870^2+0.392197^2+0.454501^2+0.542313^2) => 1
'''
'''
TF-IDF Feature Names: 
['and'      'bacon'    'beans'    'beautiful' 'blue'   'breakfast' 'brown'    'but'       'dog'      'eggs'     'fox'      'green'      'ham'      'has'      'is'       'jumps'    'king'     'lazy'     'love'     'over'     'quick'       'sausages' 'sky'      'the'      'this'      'toast'  'today'      'very'    ]

TF-IDF Matrix:
[
[0.32156747 0.         0.         0.46537964 0.40803537 0.          0.         0.         0.         0.         0.         0.           0.         0.         0.40803537 0.         0.         0.         0.         0.         0.            0.         0.46537964 0.36118169 0.         0.         0.          0.        ]

[0.27099988 0.         0.         0.39219709 0.34387041 0.          0.         0.         0.         0.         0.         0.           0.         0.         0.         0.         0.         0.          0.45450102 0.         0.           0.         0.39219709 0.         0.54231348 0.         0.          0.        ]

[0.         0.         0.         0.         0.         0.          0.29836301 0.         0.29836301 0.         0.29836301 0.           0.         0.         0.         0.41256371 0.         0.29836301  0.         0.41256371 0.29836301   0.         0.         0.46311979 0.         0.         0.          0.        ]

[0.17602424 0.29521487 0.35225224 0.         0.         0.35225224  0.         0.         0.         0.29521487 0.         0.           0.29521487 0.35225224 0.         0.         0.35225224 0.          0.         0.         0.           0.29521487 0.         0.         0.         0.35225224 0.          0.        ]
 
[0.22900393 0.38406851 0.         0.         0.         0.          0.         0.         0.         0.38406851 0.         0.45827296   0.38406851 0.         0.         0.         0.         0.           0.38406851 0.         0.          0.38406851 0.         0.         0.         0.         0.          0.        ]
 
[0.20174675 0.         0.         0.         0.25599545 0.          0.2919724  0.         0.2919724  0.         0.2919724  0.           0.         0.         0.51199089 0.         0.         0.2919724    0.         0.         0.2919724   0.         0.         0.45320027 0.         0.         0.          0.        ]
 
[0.14975141 0.         0.         0.21672358 0.19001881 0.          0.         0.         0.         0.         0.         0.           0.         0.         0.38003763 0.         0.         0.           0.         0.         0.          0.         0.43344716 0.33639886 0.         0.         0.29967616 0.59935233 ]

[0.         0.         0.         0.         0.         0.          0.28402306 0.39273503 0.28402306 0.         0.28402306 0.           0.         0.         0.49805125 0.         0.         0.28402306   0.         0.         0.28402306  0.         0.         0.44086127 0.         0.         0.          0.        ]]

Cosine Similarity Matrix:
Document 0: [1.         0.59249712 0.16727039 0.05660367 0.07364022 0.54192842  0.70483571 0.36245355]
Document 1: [0.59249712 1.         0.         0.04770255 0.23661957 0.14270260  0.36091953 0.        ]
Document 2: [0.16727039 0.         1.         0.         0.         0.64545484  0.15579297 0.62788146]
Document 3: [0.05660367 0.04770255 0.         1.         0.49384118 0.03551232  0.02635988 0.        ]
Document 4: [0.07364022 0.23661957 0.         0.49384118 1.         0.04620080  0.03429366 0.        ]
Document 5: [0.54192842 0.1427026  0.64545484 0.03551232 0.0462008  1.          0.42588767 0.86943063]
Document 6: [0.70483571 0.36091953 0.15579297 0.02635988 0.03429366 0.42588767  1.         0.33758345]
Document 7: [0.36245355 0.         0.62788146 0.         0.         0.86943063  0.33758345 1.        ]

Enter a document number (0-7) or 'exit' to quit: 

'''
