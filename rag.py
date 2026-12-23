
import os
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from similarity import cosine_similarity

class MenuAnswer(BaseModel):
    item_found: bool
    item_name: str | None
    price_inr: int | None
    response: str

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def load_document():
    with open("data/restaurant.txt", "r", encoding="utf-8") as file:
        return file.read()


def generate_structured_answer(query, results):

    context = "\n\n".join(
        result["text"] for result in results[:3]
    )

    prompt = f"""
    You are RestaurantOps AI.

    Answer using only the restaurant information below.

    If the requested item is not found:
    - item_found must be False
    - item_name must be None
    - price_inr must be None
    - Explain that the information is unavailable.

    Restaurant Information:
    {context}

    Customer Question:
    {query}
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": MenuAnswer
        }
    )

    return response.parsed

def chunk_document(text):
    chunks = []
    current_category = ""

    for line in text.split("\n"):
        line = line.strip()

        if not line:
            continue

        if line.endswith("MENU:"):
            current_category = line

        elif line.startswith("RESTAURANT NAME:"):
            chunks.append(line)

        elif " - Rs " in line:
            chunks.append(
                current_category + "\n" + line
            )

        else:
            chunks.append(line)

    return chunks

def create_embeddings(chunks):
    embeddings = []

    for chunk in chunks:
        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk
        )

        vector = response.embeddings[0].values

        embeddings.append({
            "text": chunk,
            "vector": vector
        })

    return embeddings

def generate_answer(query, results):

    context = "\n\n".join(
        result["text"] for result in results[:3]
    )

    prompt = f"""
    You are RestaurantOps AI, a restaurant assistant.

    Answer the customer using ONLY the restaurant
    information provided below.

    Rules:
    1. Do not invent prices or menu items.
    2. If information is unavailable, clearly say so.
    3. Keep answers short and polite.

    Restaurant Information:
    {context}

    Customer Question:
    {query}

    Answer:
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    return response.text

def search(query, embedded_chunks):
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=query
    )

    query_vector = response.embeddings[0].values

    results = []

    for item in embedded_chunks:
        score = cosine_similarity(
            query_vector,
            item["vector"]
        )

        results.append({
            "text": item["text"],
            "score": score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results

data = load_document()
chunks = chunk_document(data)

embedded_chunks = create_embeddings(chunks)



query = "What is the price of Paneer Tikka?"

results = search(query, embedded_chunks)

answer = generate_structured_answer(query, results)

print(answer.model_dump_json(indent=2))

