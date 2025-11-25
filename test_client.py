"""
Test client for Study Material Generator API
Demonstrates all API endpoints with examples
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"


def print_section(title):
    """Print formatted section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_health_check():
    """Test health check endpoint"""
    print_section("1. Health Check")

    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

    return response.status_code == 200


def test_upload_document(file_path):
    """Test document upload"""
    print_section("2. Upload Document")

    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        print("Creating a sample text file for testing...")

        # Create sample content
        sample_content = """
        Introduction to Machine Learning

        Machine learning is a subset of artificial intelligence that focuses on building systems
        that can learn from and make decisions based on data. Unlike traditional programming,
        where explicit instructions are provided, machine learning algorithms identify patterns
        and make predictions.

        Types of Machine Learning:

        1. Supervised Learning: The algorithm learns from labeled data. Common examples include
        classification (predicting categories) and regression (predicting continuous values).

        2. Unsupervised Learning: The algorithm finds patterns in unlabeled data. Examples include
        clustering and dimensionality reduction.

        3. Reinforcement Learning: The algorithm learns through trial and error by receiving
        rewards or penalties for its actions.

        Key Concepts:

        - Training Data: The dataset used to train the model
        - Features: Input variables used for predictions
        - Labels: Output values we want to predict
        - Model: The mathematical representation of patterns in data
        - Overfitting: When a model performs well on training data but poorly on new data
        - Underfitting: When a model is too simple to capture underlying patterns

        Common Algorithms:

        Linear Regression: Predicts continuous values using a linear relationship
        Decision Trees: Uses tree-like decision structures
        Neural Networks: Inspired by biological neurons, capable of learning complex patterns
        Support Vector Machines: Finds optimal boundaries between classes
        K-Means Clustering: Groups similar data points together

        Applications:

        - Image Recognition: Identifying objects in photos
        - Natural Language Processing: Understanding and generating human language
        - Recommendation Systems: Suggesting products or content
        - Fraud Detection: Identifying suspicious transactions
        - Medical Diagnosis: Assisting doctors in identifying diseases
        - Autonomous Vehicles: Self-driving cars

        Best Practices:

        1. Start with clean, quality data
        2. Split data into training, validation, and test sets
        3. Choose appropriate evaluation metrics
        4. Regularly monitor model performance
        5. Consider ethical implications and bias

        Challenges:

        - Data Quality: Poor data leads to poor models
        - Computational Resources: Training complex models requires significant computing power
        - Interpretability: Understanding why a model makes certain predictions
        - Bias and Fairness: Ensuring models don't discriminate
        - Privacy Concerns: Protecting sensitive information in datasets
        """

        file_path = "sample_ml_notes.txt"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(sample_content)
        print(f"✅ Created sample file: {file_path}")

    with open(file_path, "rb") as f:
        files = {"file": (Path(file_path).name, f)}
        response = requests.post(f"{BASE_URL}/upload", files=files)

    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2, default=str)}")

    if response.status_code == 201:
        print(f"\n✅ Document uploaded successfully!")
        print(f"Document ID: {result['document_id']}")
        return result['document_id']
    else:
        print(f"\n❌ Upload failed")
        return None


def test_list_documents():
    """Test list documents endpoint"""
    print_section("3. List Documents")

    response = requests.get(f"{BASE_URL}/documents")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, default=str)}")


def test_generate_mcq(document_id):
    """Test MCQ generation"""
    print_section("4. Generate Multiple Choice Questions")

    payload = {
        "document_id": document_id,
        "content_type": "mcq",
        "learning_level": "intermediate",
        "num_items": 5
    }

    response = requests.post(f"{BASE_URL}/generate", json=payload)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print(f"Generated {result['total_items']} questions\n")

        for i, item in enumerate(result['items'][:3], 1):  # Show first 3
            print(f"Question {i}: {item['question']}")
            for opt in item.get('options', []):
                marker = "✓" if opt['option'] == item['correct_answer'] else " "
                print(f"  [{marker}] {opt['option']}) {opt['text']}")
            print(f"  Explanation: {item.get('explanation', 'N/A')}")
            print()
    else:
        print(f"Error: {response.json()}")


def test_generate_flashcards(document_id):
    """Test flashcard generation"""
    print_section("5. Generate Flashcards")

    payload = {
        "document_id": document_id,
        "content_type": "flashcards",
        "learning_level": "beginner",
        "num_items": 5
    }

    response = requests.post(f"{BASE_URL}/generate", json=payload)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print(f"Generated {result['total_items']} flashcards\n")

        for i, card in enumerate(result['items'][:3], 1):  # Show first 3
            print(f"Flashcard {i}:")
            print(f"  Front: {card['front']}")
            print(f"  Back: {card['back']}")
            print()
    else:
        print(f"Error: {response.json()}")


def test_generate_key_concepts(document_id):
    """Test key concepts extraction"""
    print_section("6. Extract Key Concepts")

    payload = {
        "document_id": document_id,
        "content_type": "key_concepts",
        "learning_level": "intermediate",
        "num_items": 3
    }

    response = requests.post(f"{BASE_URL}/generate", json=payload)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print(f"Extracted {result['total_items']} key concepts\n")

        for i, concept in enumerate(result['items'], 1):
            print(f"Concept {i}: {concept['concept']}")
            print(f"  Definition: {concept['definition']}")
            print(f"  Importance: {concept['importance']}")
            if concept.get('examples'):
                print(f"  Examples: {', '.join(concept['examples'][:2])}")
            print()
    else:
        print(f"Error: {response.json()}")


def test_semantic_search(document_id):
    """Test semantic search"""
    print_section("7. Semantic Search")

    payload = {
        "query": "what is supervised learning",
        "document_id": document_id,
        "top_k": 3
    }

    response = requests.post(f"{BASE_URL}/search", json=payload)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print(f"Query: '{result['query']}'")
        print(f"Found {result['total_results']} results\n")

        for i, res in enumerate(result['results'], 1):
            print(f"Result {i} (Score: {res['score']:.3f}):")
            print(f"  {res['content'][:200]}...")
            print()
    else:
        print(f"Error: {response.json()}")


def test_generate_summary(document_id):
    """Test summary generation"""
    print_section("8. Generate Summary")

    payload = {
        "document_id": document_id,
        "content_type": "summary",
        "learning_level": "intermediate",
        "num_items": 1
    }

    response = requests.post(f"{BASE_URL}/generate", json=payload)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        if result['items']:
            summary = result['items'][0]
            print(f"Title: {summary.get('title', 'N/A')}")
            print(f"\nMain Points:")
            for point in summary.get('main_points', []):
                print(f"  • {point}")
            print(f"\nSummary: {summary.get('summary', 'N/A')}")
    else:
        print(f"Error: {response.json()}")


def test_get_stats():
    """Test stats endpoint"""
    print_section("9. System Statistics")

    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  Study Material Generator API - Test Client")
    print("="*60)

    # Check if server is running
    try:
        if not test_health_check():
            print("\n❌ Server health check failed. Is the server running?")
            print("Start the server with: python -m app.main")
            return
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Cannot connect to {BASE_URL}")
        print("Please start the server first: python -m app.main")
        return

    # Upload document
    document_id = test_upload_document("sample_ml_notes.txt")

    if not document_id:
        print("\n❌ Document upload failed. Cannot continue tests.")
        return

    # Run all tests
    test_list_documents()
    test_generate_mcq(document_id)
    test_generate_flashcards(document_id)
    test_generate_key_concepts(document_id)
    test_semantic_search(document_id)
    test_generate_summary(document_id)
    test_get_stats()

    print_section("✅ All Tests Completed!")
    print(f"Document ID for further testing: {document_id}")
    print(f"\nAPI Documentation: {BASE_URL}/docs")


if __name__ == "__main__":
    main()
