import requests
import math

url = "http://localhost:11434/api/embed"

# Convert two texts into vectors
def get_embeddings(expected, predicted):
    payload = {
        "model": "bge-m3",
        "input": [expected, predicted]
    }

    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()

    return response.json()["embeddings"]


# Calculate cosine similarity
def cosine_similarity(vector_a, vector_b):
    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    norm_a = math.sqrt(sum(a * a for a in vector_a))
    norm_b = math.sqrt(sum(b * b for b in vector_b))

    return dot_product / (norm_a * norm_b)

if __name__ == "__main__":
    # Reuse the same four evaluation cases
    cases = [
        {
            "expected": "AI chatbot development",
            "predicted": "Development of an AI chatbot"
        },
        {
            "expected": "Automated invoice processing",
            "predicted": "Invoice processing automation"
        },
        {
            "expected": "Automated invoice processing",
            "predicted": "Automated payment processing"
        },
        {
            "expected": "Customer service chatbot",
            "predicted": "Customer data analytics platform"
        }
    ]

    for i, case in enumerate(cases, start=1):

        vectors = get_embeddings(
            case["expected"],
            case["predicted"]
        )

        score = cosine_similarity(vectors[0], vectors[1])

        print(f"Case {i}: {score:.4f}")


    case_2 = [
        {   
            "expected": "My cat called Coco.She is so cute.",
            "predicted": "My cat is Coco and she's very cute."
        },
        {
            "expected": "I'm currently live in Guilin. But I'm a student from Monash Univeristy.",
            "predicted": "I'm from Guilin and a student from Monash Uni."
        }
    ]

    for i,case in enumerate(case_2, start= 1):
        vectors = get_embeddings(
            case["expected"],
            case["predicted"]
        )

        score = cosine_similarity(vectors[0],vectors[1])
        print(f"""
            Number of vectors: {len(vectors)}
            Vector A dimensions: {len(vectors[0])}
            Vector B dimensions: {len(vectors[1])}
            First five values of Vector A: {vectors[0][:5]}
            First five values of Vector B: {vectors[1][:5]}
            Case {i}: {score:.4f}
        """)