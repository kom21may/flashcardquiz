"""
Test suite for flashcard loader functionality.
Tests data loading, validation, and error handling.
"""

import unittest
import json
import tempfile
import os
from io import StringIO
import sys

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flashcard_loader import FlashcardLoader, Flashcard


class TestFlashcardLoader(unittest.TestCase):
    """Test cases for FlashcardLoader class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.loader = FlashcardLoader()
        self.temp_files = []
    
    def tearDown(self):
        """Clean up temporary files."""
        for temp_file in self.temp_files:
            try:
                os.unlink(temp_file)
            except FileNotFoundError:
                pass
    
    def create_temp_file(self, content):
        """Create a temporary file with given content."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            if isinstance(content, dict) or isinstance(content, list):
                json.dump(content, f)
            else:
                f.write(content)
            temp_file = f.name
        self.temp_files.append(temp_file)
        return temp_file
    
    def capture_print_output(self, func, *args, **kwargs):
        """Capture print output from a function."""
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        try:
            result = func(*args, **kwargs)
            return result, captured_output.getvalue()
        finally:
            sys.stdout = old_stdout
    
    def test_load_valid_flashcards_array(self):
        """Test 1: Does it load a list correctly?"""
        # Test simple array format
        valid_array = [
            {"front": "What is Python?", "back": "A programming language"},
            {"front": "What is JSON?", "back": "JavaScript Object Notation"},
            {"front": "What is HTML?", "back": "HyperText Markup Language"}
        ]
        
        result, output = self.capture_print_output(
            self.loader.load_from_data, valid_array, "test array"
        )
        
        # Verify successful loading
        self.assertIsNotNone(result, "Should successfully load valid array")
        self.assertEqual(len(result), 3, "Should load all 3 flashcards")
        
        # Verify flashcard content
        self.assertEqual(result[0].front, "What is Python?")
        self.assertEqual(result[0].back, "A programming language")
        self.assertEqual(result[1].front, "What is JSON?")
        self.assertEqual(result[1].back, "JavaScript Object Notation")
        self.assertEqual(result[2].front, "What is HTML?")
        self.assertEqual(result[2].back, "HyperText Markup Language")
        
        # Verify success message
        self.assertIn("Successfully loaded 3 flashcards", output)
        
        print("✅ test_load_valid_flashcards_array: PASSED")
    
    def test_load_valid_flashcards_wrapper(self):
        """Test loading wrapper format {"cards": [...]}."""
        wrapper_format = {
            "cards": [
                {"front": "What is Git?", "back": "Version control system"},
                {"front": "What is API?", "back": "Application Programming Interface"}
            ]
        }
        
        result, output = self.capture_print_output(
            self.loader.load_from_data, wrapper_format, "test wrapper"
        )
        
        # Verify successful loading
        self.assertIsNotNone(result, "Should successfully load wrapper format")
        self.assertEqual(len(result), 2, "Should load all 2 flashcards")
        
        # Verify flashcard content
        self.assertEqual(result[0].front, "What is Git?")
        self.assertEqual(result[0].back, "Version control system")
        
        print("✅ test_load_valid_flashcards_wrapper: PASSED")
    
    def test_load_invalid_json(self):
        """Test 2: Does it gracefully handle bad syntax?"""
        # Test malformed JSON file
        invalid_json = '{"front": "Question", "back": "Answer"'  # Missing closing brace
        temp_file = self.create_temp_file(invalid_json)
        
        result, output = self.capture_print_output(
            self.loader.load_from_file, temp_file
        )
        
        # Verify graceful failure
        self.assertIsNone(result, "Should return None for invalid JSON")
        self.assertIn("Invalid JSON", output, "Should show JSON error message")
        self.assertIn("Please check the file format", output, "Should provide helpful message")
        
        # Test invalid JSON data directly
        result2, output2 = self.capture_print_output(
            self.loader.load_from_data, "not json data", "invalid data"
        )
        
        self.assertIsNone(result2, "Should return None for non-JSON data")
        
        print("✅ test_load_invalid_json: PASSED")
    
    def test_load_missing_required_field(self):
        """Test 3: Does it reject cards without a "back"?"""
        # Test missing "back" field
        missing_back = [
            {"front": "What is Python?"}  # Missing "back" field
        ]
        
        result, output = self.capture_print_output(
            self.loader.load_from_data, missing_back, "missing back test"
        )
        
        # Verify rejection
        self.assertIsNone(result, "Should reject cards missing 'back' field")
        self.assertIn("missing the 'back' field", output, "Should specify missing back field")
        self.assertIn("position 1", output, "Should indicate card position")
        
        # Test missing "front" field
        missing_front = [
            {"back": "A programming language"}  # Missing "front" field
        ]
        
        result2, output2 = self.capture_print_output(
            self.loader.load_from_data, missing_front, "missing front test"
        )
        
        # Verify rejection
        self.assertIsNone(result2, "Should reject cards missing 'front' field")
        self.assertIn("missing the 'front' field", output2, "Should specify missing front field")
        
        print("✅ test_load_missing_required_field: PASSED")
    
    def test_load_empty_fields(self):
        """Test rejection of empty or whitespace-only fields."""
        # Test empty front field
        empty_front = [
            {"front": "", "back": "Answer"}
        ]
        
        result, output = self.capture_print_output(
            self.loader.load_from_data, empty_front, "empty front test"
        )
        
        self.assertIsNone(result, "Should reject empty front field")
        self.assertIn("cannot be empty", output, "Should indicate empty field")
        
        # Test whitespace-only back field
        whitespace_back = [
            {"front": "Question", "back": "   "}
        ]
        
        result2, output2 = self.capture_print_output(
            self.loader.load_from_data, whitespace_back, "whitespace test"
        )
        
        self.assertIsNone(result2, "Should reject whitespace-only back field")
        
        print("✅ test_load_empty_fields: PASSED")
    
    def test_load_invalid_field_types(self):
        """Test rejection of non-string field types."""
        # Test numeric front field
        invalid_types = [
            {"front": 123, "back": "Answer"}
        ]
        
        result, output = self.capture_print_output(
            self.loader.load_from_data, invalid_types, "invalid types test"
        )
        
        self.assertIsNone(result, "Should reject non-string field types")
        self.assertIn("must be text", output, "Should indicate field must be text")
        
        print("✅ test_load_invalid_field_types: PASSED")
    
    def test_load_non_existent_file(self):
        """Test handling of non-existent files."""
        result, output = self.capture_print_output(
            self.loader.load_from_file, "/non/existent/file.json"
        )
        
        self.assertIsNone(result, "Should return None for non-existent file")
        self.assertIn("not found", output, "Should indicate file not found")
        
        print("✅ test_load_non_existent_file: PASSED")
    
    def test_load_from_valid_file(self):
        """Test loading from a valid file."""
        valid_data = [
            {"front": "Test question", "back": "Test answer"}
        ]
        temp_file = self.create_temp_file(valid_data)
        
        result, output = self.capture_print_output(
            self.loader.load_from_file, temp_file
        )
        
        self.assertIsNotNone(result, "Should load from valid file")
        self.assertEqual(len(result), 1, "Should load one flashcard")
        self.assertEqual(result[0].front, "Test question")
        self.assertEqual(result[0].back, "Test answer")
        
        print("✅ test_load_from_valid_file: PASSED")
    
    def test_validate_format(self):
        """Test format validation method."""
        # Valid format should return True
        valid_data = [{"front": "Q", "back": "A"}]
        self.assertTrue(self.loader.validate_format(valid_data), "Should validate correct format")
        
        # Invalid format should return False
        invalid_data = {"wrong": "format"}
        self.assertFalse(self.loader.validate_format(invalid_data), "Should reject invalid format")
        
        print("✅ test_validate_format: PASSED")


def run_data_loader_tests():
    """Run all data loader tests."""
    print("🧪 Running Data Loader Tests")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestFlashcardLoader)
    
    # Run tests with minimal output
    runner = unittest.TextTestRunner(verbosity=1, stream=open(os.devnull, 'w'))
    result = runner.run(suite)
    
    # Show summary
    print(f"\n📊 Data Loader Test Results:")
    print(f"   Tests run: {result.testsRun}")
    print(f"   Failures: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    
    if result.failures:
        print("❌ Failures:")
        for test, traceback in result.failures:
            print(f"   - {test}: {traceback}")
    
    if result.errors:
        print("❌ Errors:")
        for test, traceback in result.errors:
            print(f"   - {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\n{'✅ All tests PASSED!' if success else '❌ Some tests FAILED!'}")
    return success


if __name__ == "__main__":
    # Run individual tests to show progress
    test_instance = TestFlashcardLoader()
    test_instance.setUp()
    
    try:
        test_instance.test_load_valid_flashcards_array()
        test_instance.test_load_invalid_json()
        test_instance.test_load_missing_required_field()
        test_instance.test_load_empty_fields()
        test_instance.test_load_invalid_field_types()
        test_instance.test_load_non_existent_file()
        test_instance.test_load_from_valid_file()
        test_instance.test_validate_format()
        
        print("\n🎉 All individual tests completed successfully!")
        
    finally:
        test_instance.tearDown()
    
    print("\n" + "="*50)
    run_data_loader_tests()