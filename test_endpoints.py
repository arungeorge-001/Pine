"""
Comprehensive endpoint testing script
Tests all API endpoints with the frontend
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def print_success(text):
    """Print success message"""
    print(f"✅ {text}")

def print_error(text):
    """Print error message"""
    print(f"❌ {text}")

def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")

def test_frontend():
    """Test if frontend is accessible"""
    print_header("TEST 1: Frontend Access")

    try:
        response = requests.get(BASE_URL)
        if response.status_code == 200 and "Study Material Generator" in response.text:
            print_success("Frontend is accessible")
            print_info(f"URL: {BASE_URL}")
            print_info("Open this in your browser!")
            return True
        else:
            print_error("Frontend returned unexpected content")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server")
        print_info("Please start the server with: python -m app.main")
        return False

def test_health_check():
    """Test health check endpoint"""
    print_header("TEST 2: Health Check")

    try:
        response = requests.get(f"{BASE_URL}/health")
        data = response.json()

        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2, default=str)}")

        if response.status_code == 200:
            print_success("Health check passed")
            print_info(f"API Status: {data['status']}")
            print_info(f"Pinecone: {'Connected' if data['pinecone_connected'] else 'Disconnected'}")
            print_info(f"AI Provider: {data['ai_provider']}")
            return True, data
        else:
            print_error("Health check failed")
            return False, None
    except Exception as e:
        print_error(f"Error: {e}")
        return False, None

def test_upload_document():
    """Test document upload"""
    print_header("TEST 3: Document Upload")

    # Create a test document
    test_content = """
    Introduction to Artificial Intelligence

    Artificial Intelligence (AI) is a branch of computer science that aims to create
    intelligent machines that can perform tasks that typically require human intelligence.

    Key Concepts:

    1. Machine Learning: A subset of AI that enables systems to learn from data
    2. Neural Networks: Computing systems inspired by biological neural networks
    3. Deep Learning: ML technique that uses multiple layers of neural networks
    4. Natural Language Processing: Enables computers to understand human language

    Applications:
    - Image Recognition
    - Voice Assistants
    - Autonomous Vehicles
    - Recommendation Systems
    - Medical Diagnosis

    Machine learning algorithms can be categorized into:
    - Supervised Learning: Learning from labeled data
    - Unsupervised Learning: Finding patterns in unlabeled data
    - Reinforcement Learning: Learning through trial and error

    Deep learning has revolutionized AI by enabling:
    - Better accuracy in image classification
    - Advanced natural language understanding
    - Complex decision making in games
    - Realistic text and image generation
    """

    test_file = Path("test_ai_document.txt")
    test_file.write_text(test_content)

    try:
        with open(test_file, "rb") as f:
            files = {"file": (test_file.name, f, "text/plain")}
            response = requests.post(f"{BASE_URL}/upload", files=files)

        data = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(data, indent=2, default=str)}")

        if response.status_code == 201:
            print_success("Document uploaded successfully")
            print_info(f"Document ID: {data['document_id']}")
            print_info(f"Chunks Created: {data['chunks_created']}")
            test_file.unlink()  # Clean up
            return True, data['document_id']
        else:
            print_error("Upload failed")
            test_file.unlink()  # Clean up
            return False, None
    except Exception as e:
        print_error(f"Error: {e}")
        if test_file.exists():
            test_file.unlink()
        return False, None

def test_list_documents():
    """Test listing documents"""
    print_header("TEST 4: List Documents")

    try:
        response = requests.get(f"{BASE_URL}/documents")
        data = response.json()

        print(f"Status Code: {response.status_code}")
        print(f"Number of documents: {len(data)}")

        if response.status_code == 200:
            print_success("Document list retrieved")
            for doc in data[:3]:  # Show first 3
                print_info(f"  - {doc['filename']} (ID: {doc['document_id'][:8]}...)")
            return True, data
        else:
            print_error("Failed to list documents")
            return False, None
    except Exception as e:
        print_error(f"Error: {e}")
        return False, None

def test_generate_mcq(document_id):
    """Test MCQ generation"""
    print_header("TEST 5: Generate Multiple Choice Questions")

    payload = {
        "document_id": document_id,
        "content_type": "mcq",
        "learning_level": "intermediate",
        "num_items": 3
    }

    try:
        print_info("Generating content... (this may take 30-60 seconds)")
        response = requests.post(
            f"{BASE_URL}/generate",
            json=payload,
            timeout=120
        )

        data = response.json()
        print(f"\nStatus Code: {response.status_code}")

        if response.status_code == 200:
            print_success(f"Generated {data['total_items']} MCQs")

            # Show first question
            if data['items']:
                q = data['items'][0]
                print("\n" + "-"*70)
                print(f"Sample Question: {q['question']}")
                for opt in q['options']:
                    marker = "✓" if opt['option'] == q['correct_answer'] else " "
                    print(f"  [{marker}] {opt['option']}) {opt['text']}")
                print(f"\nExplanation: {q['explanation']}")
                print("-"*70)
            return True
        else:
            print_error("Generation failed")
            print(f"Error: {data.get('detail', 'Unknown error')}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_generate_flashcards(document_id):
    """Test flashcard generation"""
    print_header("TEST 6: Generate Flashcards")

    payload = {
        "document_id": document_id,
        "content_type": "flashcards",
        "learning_level": "beginner",
        "num_items": 3
    }

    try:
        print_info("Generating flashcards...")
        response = requests.post(
            f"{BASE_URL}/generate",
            json=payload,
            timeout=120
        )

        data = response.json()
        print(f"\nStatus Code: {response.status_code}")

        if response.status_code == 200:
            print_success(f"Generated {data['total_items']} flashcards")

            # Show first flashcard
            if data['items']:
                card = data['items'][0]
                print("\n" + "-"*70)
                print(f"Front: {card['front']}")
                print(f"Back: {card['back']}")
                print("-"*70)
            return True
        else:
            print_error("Generation failed")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_semantic_search(document_id):
    """Test semantic search"""
    print_header("TEST 7: Semantic Search")

    payload = {
        "query": "What is machine learning?",
        "document_id": document_id,
        "top_k": 3
    }

    try:
        response = requests.post(
            f"{BASE_URL}/search",
            json=payload,
            timeout=30
        )

        data = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Query: '{data['query']}'")

        if response.status_code == 200:
            print_success(f"Found {data['total_results']} results")

            # Show first result
            if data['results']:
                result = data['results'][0]
                print("\n" + "-"*70)
                print(f"Top Result (Score: {result['score']:.3f}):")
                print(f"{result['content'][:200]}...")
                print("-"*70)
            return True
        else:
            print_error("Search failed")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_get_stats():
    """Test stats endpoint"""
    print_header("TEST 8: System Statistics")

    try:
        response = requests.get(f"{BASE_URL}/stats")
        data = response.json()

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            print_success("Statistics retrieved")
            print_info(f"Documents: {data['documents_count']}")
            print_info(f"Vectors: {data['vector_store'].get('total_vectors', 'N/A')}")
            print_info(f"AI Provider: {data['ai_provider']}")
            return True
        else:
            print_error("Failed to get statistics")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("  Study Material Generator - Comprehensive Endpoint Tests")
    print("="*70)

    results = []
    document_id = None

    # Test 1: Frontend
    results.append(("Frontend Access", test_frontend()))

    # Test 2: Health Check
    success, health_data = test_health_check()
    results.append(("Health Check", success))

    if not success or not health_data.get('pinecone_connected'):
        print("\n⚠️  WARNING: Pinecone not connected. Some tests may fail.")
        print("Please check your .env configuration.")
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            return

    # Test 3: Upload Document
    success, document_id = test_upload_document()
    results.append(("Document Upload", success))

    if not document_id:
        print("\n❌ Cannot continue without a document. Tests stopped.")
        print_summary(results)
        return

    # Test 4: List Documents
    success, docs = test_list_documents()
    results.append(("List Documents", success))

    # Test 5: Generate MCQs
    results.append(("Generate MCQs", test_generate_mcq(document_id)))

    # Test 6: Generate Flashcards
    results.append(("Generate Flashcards", test_generate_flashcards(document_id)))

    # Test 7: Semantic Search
    results.append(("Semantic Search", test_semantic_search(document_id)))

    # Test 8: Statistics
    results.append(("System Stats", test_get_stats()))

    # Summary
    print_summary(results)

    # Frontend instructions
    print_frontend_instructions()

def print_summary(results):
    """Print test summary"""
    print_header("TEST SUMMARY")

    passed = sum(1 for _, success in results if success)
    total = len(results)

    print(f"Tests Passed: {passed}/{total}\n")

    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")

    if passed == total:
        print("\n🎉 All tests passed! System is fully operational.")
    elif passed > 0:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the errors above.")
    else:
        print("\n❌ All tests failed. Please check your configuration.")

def print_frontend_instructions():
    """Print frontend usage instructions"""
    print_header("FRONTEND INTERFACE")

    print("The frontend is now accessible! Open your browser and visit:")
    print(f"\n  🌐 {BASE_URL}\n")
    print("You can:")
    print("  • Upload documents (PDF, DOCX, TXT)")
    print("  • Generate study materials (MCQs, flashcards, notes)")
    print("  • Search your documents semantically")
    print("  • View and manage your documents")
    print("  • Monitor system health")
    print("\nAPI Documentation:")
    print(f"  📚 {BASE_URL}/docs")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTests cancelled by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
