"""
Test script to demonstrate the flashcard loader functionality.
"""

import json
from flashcard_loader import FlashcardLoader


def test_flashcard_loader():
    """Test the flashcard loader with different formats and error cases."""
    loader = FlashcardLoader()
    
    print("🧪 Testing Flashcard Loader\n")
    
    # Test 1: Simple list format (Format A)
    print("Test 1: Simple list format")
    simple_format = [
        {"front": "What is Python?", "back": "A programming language"},
        {"front": "What is JSON?", "back": "JavaScript Object Notation"}
    ]
    
    result = loader.load_from_data(simple_format, "simple format test")
    if result:
        for i, card in enumerate(result, 1):
            print(f"  Card {i}: {card.front} → {card.back}")
    print()
    
    # Test 2: Object wrapper format (Format B)
    print("Test 2: Object wrapper format")
    wrapper_format = {
        "cards": [
            {"front": "What is HTML?", "back": "HyperText Markup Language"},
            {"front": "What is CSS?", "back": "Cascading Style Sheets"}
        ]
    }
    
    result = loader.load_from_data(wrapper_format, "wrapper format test")
    if result:
        for i, card in enumerate(result, 1):
            print(f"  Card {i}: {card.front} → {card.back}")
    print()
    
    # Test 3: Error cases
    print("Test 3: Error handling")
    
    # Missing 'back' field
    print("- Missing 'back' field:")
    invalid_data = [{"front": "Question without answer"}]
    loader.load_from_data(invalid_data, "missing back test")
    print()
    
    # Empty front field
    print("- Empty 'front' field:")
    empty_front = [{"front": "", "back": "Answer"}]
    loader.load_from_data(empty_front, "empty front test")
    print()
    
    # Invalid format (not list or object with cards)
    print("- Invalid format:")
    invalid_format = {"wrong_key": "wrong_value"}
    loader.load_from_data(invalid_format, "invalid format test")
    print()
    
    # Test 4: File operations
    print("Test 4: File operations")
    
    # Create test files
    with open("/tmp/test_simple.json", "w") as f:
        json.dump(simple_format, f, indent=2)
    
    with open("/tmp/test_wrapper.json", "w") as f:
        json.dump(wrapper_format, f, indent=2)
    
    with open("/tmp/test_invalid.json", "w") as f:
        f.write("invalid json content {")
    
    # Test loading from files
    print("- Loading valid simple format file:")
    loader.load_from_file("/tmp/test_simple.json")
    print()
    
    print("- Loading valid wrapper format file:")
    loader.load_from_file("/tmp/test_wrapper.json")
    print()
    
    print("- Loading invalid JSON file:")
    loader.load_from_file("/tmp/test_invalid.json")
    print()
    
    print("- Loading non-existent file:")
    loader.load_from_file("/tmp/does_not_exist.json")
    print()


if __name__ == "__main__":
    test_flashcard_loader()