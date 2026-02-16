"""
Integration tests for the complete flashcard quiz system.
Tests the full workflow from loading cards to completing quiz sessions.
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
from quiz_engine import QuizEngine, QuizResult


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_files = []
        
        # Create test flashcard data
        self.test_flashcard_data = [
            {"front": "What is Python?", "back": "A programming language"},
            {"front": "What is JSON?", "back": "JavaScript Object Notation"}, 
            {"front": "What is HTML?", "back": "HyperText Markup Language"}
        ]
        
        self.wrapper_flashcard_data = {
            "cards": [
                {"front": "What is Git?", "back": "Version control system"},
                {"front": "What is API?", "back": "Application Programming Interface"},
                {"front": "What is REST?", "back": "Representational State Transfer"}
            ]
        }
    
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
            json.dump(content, f, indent=2)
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
    
    def simulate_user_session(self, quiz_engine, answers):
        """
        Simulate a user answering questions in a quiz session.
        
        Args:
            quiz_engine: QuizEngine instance
            answers: List of user answers to give
            
        Returns:
            List of QuizResult objects
        """
        results = []
        answer_index = 0
        
        while not quiz_engine.quiz_mode.is_complete() and answer_index < len(answers):
            card = quiz_engine.quiz_mode.get_next_card()
            if card is None:
                break
            
            user_answer = answers[answer_index]
            answer_index += 1
            
            # Check if answer is correct
            is_correct = user_answer.lower().strip() == card.back.lower().strip()
            
            # Record the answer
            result = QuizResult(card, user_answer, is_correct)
            results.append(result)
            quiz_engine.results.append(result)
            quiz_engine.quiz_mode.record_answer(card, user_answer, is_correct)
        
        return results
    
    def test_full_session(self):
        """Test 1: Simulate a user answering 3 questions and checking the final stats calculation."""
        print("Testing full session integration...")
        
        # Step 1: Create and load flashcard file
        temp_file = self.create_temp_file(self.test_flashcard_data)
        loader = FlashcardLoader()
        
        cards, output = self.capture_print_output(loader.load_from_file, temp_file)
        
        self.assertIsNotNone(cards, "Should successfully load flashcard file")
        self.assertEqual(len(cards), 3, "Should load exactly 3 cards")
        
        # Step 2: Create quiz engine with sequential mode
        quiz_engine = QuizEngine(cards, 'sequential')
        self.assertIsNotNone(quiz_engine, "Should create quiz engine")
        
        # Step 3: Simulate user answering 3 questions
        # Answer pattern: Correct, Wrong, Correct
        user_answers = [
            "A programming language",     # Correct for Python
            "Wrong answer",               # Wrong for JSON
            "HyperText Markup Language"   # Correct for HTML
        ]
        
        session_results = self.simulate_user_session(quiz_engine, user_answers)
        
        # Verify we answered exactly 3 questions
        self.assertEqual(len(session_results), 3, "Should have answered exactly 3 questions")
        
        # Step 4: Check individual question results
        # Question 1: Python - should be correct
        self.assertEqual(session_results[0].flashcard.front, "What is Python?")
        self.assertEqual(session_results[0].user_answer, "A programming language")
        self.assertTrue(session_results[0].is_correct, "First answer should be correct")
        
        # Question 2: JSON - should be wrong
        self.assertEqual(session_results[1].flashcard.front, "What is JSON?")
        self.assertEqual(session_results[1].user_answer, "Wrong answer")
        self.assertFalse(session_results[1].is_correct, "Second answer should be wrong")
        
        # Question 3: HTML - should be correct
        self.assertEqual(session_results[2].flashcard.front, "What is HTML?")
        self.assertEqual(session_results[2].user_answer, "HyperText Markup Language")
        self.assertTrue(session_results[2].is_correct, "Third answer should be correct")
        
        # Step 5: Check final stats calculation
        final_stats = quiz_engine.get_stats()
        
        self.assertEqual(final_stats.total_cards, 3, "Should track 3 total cards")
        self.assertEqual(final_stats.total_attempts, 3, "Should track 3 total attempts")
        self.assertEqual(final_stats.correct_answers, 2, "Should have 2 correct answers")
        self.assertEqual(final_stats.wrong_answers, 1, "Should have 1 wrong answer")
        
        # Check accuracy calculation: 2 correct out of 3 = 66.67%
        expected_accuracy = (2 / 3) * 100
        self.assertAlmostEqual(final_stats.accuracy, expected_accuracy, places=2,
                              msg="Should calculate accuracy as 66.67%")
        
        # Check wrong cards tracking
        self.assertEqual(len(final_stats.wrong_cards), 1, "Should track 1 wrong card")
        self.assertEqual(final_stats.wrong_cards[0].front, "What is JSON?",
                        "Should track JSON card as wrong")
        
        print(f"   - Total attempts: {final_stats.total_attempts}")
        print(f"   - Correct answers: {final_stats.correct_answers}")
        print(f"   - Wrong answers: {final_stats.wrong_answers}")
        print(f"   - Accuracy: {final_stats.accuracy:.2f}%")
        print(f"   - Wrong cards: {len(final_stats.wrong_cards)}")
        print("✅ test_full_session: PASSED")
    
    def test_full_session_wrapper_format(self):
        """Test full session with wrapper format flashcards."""
        print("Testing full session with wrapper format...")
        
        # Create wrapper format file
        temp_file = self.create_temp_file(self.wrapper_flashcard_data)
        loader = FlashcardLoader()
        
        cards, _ = self.capture_print_output(loader.load_from_file, temp_file)
        self.assertIsNotNone(cards, "Should load wrapper format cards")
        self.assertEqual(len(cards), 3, "Should load 3 cards from wrapper format")
        
        # Test with random mode
        quiz_engine = QuizEngine(cards, 'random')
        
        # Answer all correctly
        correct_answers = [
            "Version control system",
            "Application Programming Interface", 
            "Representational State Transfer"
        ]
        
        # We need to get the actual cards in the order they appear
        session_results = []
        answer_index = 0
        
        while not quiz_engine.quiz_mode.is_complete() and answer_index < 3:
            card = quiz_engine.quiz_mode.get_next_card()
            if card is None:
                break
            
            # Find correct answer for this card
            if "Git" in card.front:
                user_answer = "Version control system"
            elif "API" in card.front:
                user_answer = "Application Programming Interface"
            elif "REST" in card.front:
                user_answer = "Representational State Transfer"
            else:
                user_answer = "Unknown"
            
            is_correct = user_answer.lower().strip() == card.back.lower().strip()
            result = QuizResult(card, user_answer, is_correct)
            session_results.append(result)
            quiz_engine.results.append(result)
            quiz_engine.quiz_mode.record_answer(card, user_answer, is_correct)
            answer_index += 1
        
        # Verify all answers were correct
        for result in session_results:
            self.assertTrue(result.is_correct, f"Answer for {result.flashcard.front} should be correct")
        
        # Check final stats
        final_stats = quiz_engine.get_stats()
        self.assertEqual(final_stats.correct_answers, 3, "Should have 3 correct answers")
        self.assertEqual(final_stats.wrong_answers, 0, "Should have 0 wrong answers")
        self.assertEqual(final_stats.accuracy, 100.0, "Should have 100% accuracy")
        
        print("✅ test_full_session_wrapper_format: PASSED")
    
    def test_full_session_adaptive_mode(self):
        """Test full session with adaptive mode showing repeated questions."""
        print("Testing full session with adaptive mode...")
        
        # Use simple format with fewer cards for clearer test
        simple_cards = [
            {"front": "What is Git?", "back": "Version control system"},
            {"front": "What is API?", "back": "Application Programming Interface"}
        ]
        
        temp_file = self.create_temp_file(simple_cards)
        loader = FlashcardLoader()
        cards, _ = self.capture_print_output(loader.load_from_file, temp_file)
        
        # Create adaptive quiz
        quiz_engine = QuizEngine(cards, 'adaptive')
        
        # Simulate getting first card wrong initially, then right
        questions_asked = []
        answers_given = []
        max_questions = 10
        question_count = 0
        
        while not quiz_engine.quiz_mode.is_complete() and question_count < max_questions:
            card = quiz_engine.quiz_mode.get_next_card()
            if card is None:
                break
            
            questions_asked.append(card.front)
            question_count += 1
            
            # Strategy: Get Git wrong first time, then right
            if "Git" in card.front and questions_asked.count(card.front) == 1:
                user_answer = "Wrong answer"
                is_correct = False
            else:
                # Answer correctly
                user_answer = card.back
                is_correct = True
            
            answers_given.append((card.front, user_answer, is_correct))
            
            result = QuizResult(card, user_answer, is_correct)
            quiz_engine.results.append(result)
            quiz_engine.quiz_mode.record_answer(card, user_answer, is_correct)
        
        # Verify adaptive behavior
        git_questions = [q for q in questions_asked if "Git" in q]
        self.assertGreater(len(git_questions), 1, 
                          "Git question should be asked multiple times due to wrong answer")
        
        # Verify final stats
        final_stats = quiz_engine.get_stats()
        self.assertGreater(final_stats.wrong_answers, 0, "Should have some wrong answers")
        self.assertGreater(final_stats.correct_answers, 0, "Should have some correct answers")
        self.assertGreater(len(final_stats.wrong_cards), 0, "Should track wrong cards")
        
        print(f"   - Total questions asked: {question_count}")
        print(f"   - Git questions asked: {len(git_questions)}")
        print(f"   - Final accuracy: {final_stats.accuracy:.1f}%")
        print("✅ test_full_session_adaptive_mode: PASSED")
    
    def test_error_handling_integration(self):
        """Test error handling in full workflow."""
        print("Testing error handling integration...")
        
        # Test loading invalid file and handling gracefully
        invalid_data = '{"invalid": "json"'  # Missing closing brace
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write(invalid_data)
            invalid_file = f.name
        self.temp_files.append(invalid_file)
        
        loader = FlashcardLoader()
        cards, output = self.capture_print_output(loader.load_from_file, invalid_file)
        
        self.assertIsNone(cards, "Should handle invalid JSON gracefully")
        self.assertIn("Invalid JSON", output, "Should show friendly error message")
        
        # Test quiz with empty card list
        try:
            quiz_engine = QuizEngine([], 'sequential')
            # This should work but quiz should complete immediately
            self.assertTrue(quiz_engine.quiz_mode.is_complete() or 
                          quiz_engine.quiz_mode.get_next_card() is None,
                          "Should handle empty card list")
        except Exception as e:
            self.fail(f"Should handle empty card list gracefully, got: {e}")
        
        print("✅ test_error_handling_integration: PASSED")
    
    def test_mode_switching_integration(self):
        """Test switching modes during a session."""
        print("Testing mode switching integration...")
        
        temp_file = self.create_temp_file(self.test_flashcard_data)
        loader = FlashcardLoader()
        cards, _ = self.capture_print_output(loader.load_from_file, temp_file)
        
        # Start with sequential mode
        quiz_engine = QuizEngine(cards, 'sequential')
        
        # Answer one question
        card1 = quiz_engine.quiz_mode.get_next_card()
        quiz_engine.quiz_mode.record_answer(card1, card1.back, True)
        
        # Switch to adaptive mode
        quiz_engine.change_mode('adaptive')
        
        # Verify mode changed and results were cleared
        self.assertEqual(quiz_engine.quiz_mode.__class__.__name__, 'AdaptiveMode')
        self.assertEqual(len(quiz_engine.results), 0, "Results should be cleared after mode change")
        
        # Continue with new mode
        card2 = quiz_engine.quiz_mode.get_next_card()
        self.assertIsNotNone(card2, "Should be able to continue with new mode")
        
        print("✅ test_mode_switching_integration: PASSED")


def run_integration_tests():
    """Run all integration tests."""
    print("🧪 Running Integration Tests")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestIntegration)
    
    # Run tests with minimal output
    runner = unittest.TextTestRunner(verbosity=1, stream=open(os.devnull, 'w'))
    result = runner.run(suite)
    
    # Show summary
    print(f"\n📊 Integration Test Results:")
    print(f"   Tests run: {result.testsRun}")
    print(f"   Failures: {len(result.failures)}")
    print(f"   Errors: {len(result.errors)}")
    
    if result.failures:
        print("❌ Failures:")
        for test, traceback in result.failures:
            print(f"   - {test}")
            print(f"     {traceback.strip()}")
    
    if result.errors:
        print("❌ Errors:")
        for test, traceback in result.errors:
            print(f"   - {test}")
            print(f"     {traceback.strip()}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\n{'✅ All tests PASSED!' if success else '❌ Some tests FAILED!'}")
    return success


if __name__ == "__main__":
    # Run individual tests to show progress
    test_instance = TestIntegration()
    test_instance.setUp()
    
    try:
        test_instance.test_full_session()
        test_instance.test_full_session_wrapper_format()
        test_instance.test_full_session_adaptive_mode()
        test_instance.test_error_handling_integration()
        test_instance.test_mode_switching_integration()
        
        print("\n🎉 All individual tests completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        test_instance.tearDown()
    
    print("\n" + "="*50)
    run_integration_tests()