def load_document():
    with open("data/restaurant.txt", "r", encoding="utf-8") as file:
        return file.read()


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
            chunks.append(current_category + "\n" + line)

        else:
            chunks.append(line)

    return chunks


test_cases = [
    {
        "question": "What is the price of Paneer Tikka?",
        "expected": "Paneer Tikka - Rs 250"
    },
    {
        "question": "What is the price of Veg Biryani?",
        "expected": "Veg Biryani - Rs 220"
    },
    {
        "question": "Is outside food allowed?",
        "expected": "Outside food is not allowed."
    },
    {
        "question": "What is the price of Chicken Biryani?",
        "expected": "Chicken Biryani - Rs 280"
    }
]



def load_document():
    with open("data/restaurant.txt", "r", encoding="utf-8") as file:
        return file.read()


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
            chunks.append(current_category + "\n" + line)

        else:
            chunks.append(line)

    return chunks


def retrieve(query, chunks):
    query_words = query.lower().replace("?", "").split()

    results = []

    for chunk in chunks:
        chunk_lower = chunk.lower()

        score = 0

        for word in query_words:
            if word in chunk_lower:
                score += 1

        results.append({
            "text": chunk,
            "score": score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results


test_cases = [
    {
        "question": "What is the price of Paneer Tikka?",
        "expected": "Paneer Tikka - Rs 250"
    },
    {
        "question": "What is the price of Veg Biryani?",
        "expected": "Veg Biryani - Rs 220"
    },
    {
        "question": "Is outside food allowed?",
        "expected": "Outside food is not allowed."
    },
    {
        "question": "What is the price of Chicken Biryani?",
        "expected": "Chicken Biryani - Rs 280"
    }
]


chunks = chunk_document(load_document())

correct = 0

for case in test_cases:
    results = retrieve(case["question"], chunks)

    top_result = results[0]["text"]

    if case["expected"].lower() in top_result.lower():
        correct += 1
        print("PASS:", case["question"])
    else:
        print("FAIL:", case["question"])
        print("Retrieved:", top_result)

accuracy = (correct / len(test_cases)) * 100

print("\nRetrieval Evaluation Results")
print("Correct:", correct)
print("Total:", len(test_cases))
print("Accuracy:", accuracy, "%")
