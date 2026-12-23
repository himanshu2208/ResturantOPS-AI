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
from rag import load_document, chunk_document

def evaluate_data():
    text = load_document()
    chunks = chunk_document(text)

    correct = 0

    for case in test_cases:
        found = False

        for chunk in chunks:
            if case["expected"].lower() in chunk.lower():
                found = True
                break

        if found:
            correct += 1
            print("PASS:", case["question"])
        else:
            print("FAIL:", case["question"])

    accuracy = (correct / len(test_cases)) * 100

    print("\nEvaluation Results")
    print("Correct:", correct)
    print("Total:", len(test_cases))
    print("Accuracy:", accuracy, "%")


evaluate_data()