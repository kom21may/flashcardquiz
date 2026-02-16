"""
Test suite for quiz modes and factory functionality.
Tests quiz logic, mode behavior, and factory pattern.
"""

import unittest
from unittest.mock import patch
import random
import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flashcard_loader import Flashcard
from quiz_engine import (
    QuizMode, SequentialMode, RandomMode, AdaptiveMode, 
    QuizModeFactory, QuizEngine, QuizStats
)


class TestQuizModes(unittest.TestCase):
    """Test cases for quiz modes and factory."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_cards = [
            Flashcard("What is Python?", "A programming language"),
            Flashcard("What is JSON?", "JavaScript Object Notation"),
            Flashcard("What is HTML?", "HyperText Markup Language"),
            Flashcard("What is CSS?", "Cascading Style Sheets"),
            Flashcard("What is SQL?", "Structured Query Language")
        ]
    
    def test_quiz_mode_factory(self):
        """Test 1: Does the factory return the correct class object?"""
        print("Testing QuizModeFactory...")
        
        # Test sequential mode creation
        sequential_mode = QuizModeFactory.create_mode('sequential', self.test_cards)
        self.assertIsInstance(sequential_mode, SequentialMode, 
                            "Factory should create SequentialMode for 'sequential'")
        
        # Test random mode creation  
        random_mode = QuizModeFactory.create_mode('random', self.test_cards)
        self.assertIsInstance(random_mode, RandomMode,
                            "Factory should create RandomMode for 'random'")
        
        # Test adaptive mode creation
        adaptive_mode = QuizModeFactory.create_mode('adaptive', self.test_cards)
        self.assertIsInstance(adaptive_mode, AdaptiveMode,
                            "Factory should create AdaptiveMode for 'adaptive'")
        
        # Test case insensitive mode creation
        sequential_upper = QuizModeFactory.create_mode('SEQUENTIAL', self.test_cards)
        self.assertIsInstance(sequential_upper, SequentialMode,
                            "Factory should handle uppercase mode names")
        
        # Test with whitespace
        random_space = QuizModeFactory.create_mode(' random ', self.test_cards)
        self.assertIsInstance(random_space, RandomMode,
                            "Factory should handle whitespace in mode names")
        
        # Test invalid mode
        with self.assertRaises(ValueError) as context:
            QuizModeFactory.create_mode('invalid_mode', self.test_cards)
        
        self.assertIn("Unknown quiz mode: invalid_mode", str(context.exception),
                     "Factory should raise ValueError for invalid modes")
        
        # Test get_available_modes
        available_modes = QuizModeFactory.get_available_modes()
        expected_modes = ['sequential', 'random', 'adaptive']
        self.assertEqual(set(available_modes), set(expected_modes),
                        "Factory should return correct available modes")
        
        print("✅ test_quiz_mode_factory: PASSED")
    
    def test_sequential_mode_behavior(self):
        """Test sequential mode presents cards in order."""
        print("Testing SequentialMode behavior...")
        
        sequential = SequentialMode(self.test_cards)
        
        # Test cards are returned in original order
        expected_order = [card.front for card in self.test_cards]
        actual_order = []
        
        while not sequential.is_complete():
            card = sequential.get_next_card()
            if card:
                actual_order.append(card.front)
                # Record a dummy answer
                sequential.record_answer(card, "dummy", True)
        
        self.assertEqual(actual_order, expected_order,
                        "Sequential mode should return cards in original order")
        
        print("✅ test_sequential_mode_behavior: PASSED")
    
    def test_random_mode_behavior(self):
        """Test random mode shuffles cards."""
        print("Testing RandomMode behavior...")
        
        # Test multiple times to ensure shuffling happens
        orders = []
        original_order = [card.front for card in self.test_cards]
        
        for _ in range(5):
            random_mode = RandomMode(self.test_cards)
            order = []
            
            while not random_mode.is_complete():
                card = random_mode.get_next_card()
                if card:
                    order.append(card.front)
                    random_mode.record_answer(card, "dummy", True)
            
            orders.append(order)
        
        # At least one order should be different from original
        # (with 5! = 120 permutations, this is very likely)
        different_orders = [order for order in orders if order != original_order]
        self.assertTrue(len(different_orders) > 0,
                       "Random mode should produce different orders")
        
        # All orders should contain the same cards
        for order in orders:
            self.assertEqual(set(order), set(original_order),
                           "Random mode should contain all original cards")
        
        print("✅ test_random_mode_behavior: PASSED")
    
    def test_adaptive_mode_behavior(self):
        """Test 2: Does it actually repeat incorrect questions?"""
        print("Testing AdaptiveMode behavior...")
        
        adaptive = AdaptiveMode(self.test_cards)
        
        # Track which cards we've seen and their correctness
        cards_seen = []
        answers_given = []
        
        # Simulate getting the first two cards wrong, others right
        wrong_card_fronts = [self.test_cards[0].front, self.test_cards[1].front]
        
        question_count = 0
        max_questions = 20  # Prevent infinite loop
        
        while not adaptive.is_complete() and question_count < max_questions:
            card = adaptive.get_next_card()
            if card is None:
                break
                
            cards_seen.append(card.front)
            question_count += 1
            
            # Decide if answer is correct based on our strategy
            if card.front in wrong_card_fronts and cards_seen.count(card.front) <= 2:
                # Get it wrong first time or two
                is_correct = False
                user_answer = "wrong answer"
            else:
                # Get it right
                is_correct = True
                user_answer = card.back
            
            answers_given.append((card.front, is_correct))
            adaptive.record_answer(card, user_answer, is_correct)
        
        # Verify adaptive behavior
        # The cards we got wrong should appear more than once
        python_count = cards_seen.count(self.test_cards[0].front)
        json_count = cards_seen.count(self.test_cards[1].front)
        
        self.assertGreater(python_count, 1,
                          "Adaptive mode should repeat incorrectly answered cards")
        self.assertGreater(json_count, 1,
                          "Adaptive mode should repeat incorrectly answered cards")
        
        # Check that we have wrong answers recorded
        stats = adaptive.get_stats()
        self.assertGreater(stats.wrong_answers, 0,
                          "Should have recorded wrong answers")
        self.assertGreater(len(stats.wrong_cards), 0,
                          "Should track cards that were answered incorrectly")
        
        print(f"   - Python card appeared {python_count} times")
        print(f"   - JSON card appeared {json_count} times")
        print(f"   - Total questions asked: {question_count}")
        print(f"   - Wrong answers recorded: {stats.wrong_answers}")
        print("✅ test_adaptive_mode_behavior: PASSED")
    
    def test_adaptive_mode_mastery(self):
        """Test adaptive mode stops when cards are mastered."""
        print("Testing AdaptiveMode mastery behavior...")
        
        # Use fewer cards for faster test
        small_deck = self.test_cards[:2]  
        adaptive = AdaptiveMode(small_deck)
        
        question_count = 0
        max_questions = 20
        
        while not adaptive.is_complete() and question_count < max_questions:
            card = adaptive.get_next_card()
            if card is None:
                break
            
            question_count += 1
            # Always answer correctly
            adaptive.record_answer(card, card.back, True)
        
        self.assertTrue(adaptive.is_complete(),
                       "Adaptive mode should complete when all cards are mastered")
        
        # Each card should have been answered correctly at least twice
        for card in small_deck:
            correct_count = adaptive.card_correct[card]
            self.assertGreaterEqual(correct_count, 2,
                                  f"Card '{card.front}' should be answered correctly at least twice")
        
        print("✅ test_adaptive_mode_mastery: PASSED")
    
    def test_quiz_stats(self):
        """Test quiz statistics tracking."""
        print("Testing QuizStats functionality...")
        
        sequential = SequentialMode(self.test_cards)
        
        # Answer some questions correctly and incorrectly
        card1 = sequential.get_next_card()
        sequential.record_answer(card1, card1.back, True)  # Correct
        
        card2 = sequential.get_next_card()
        sequential.record_answer(card2, "wrong", False)  # Wrong
        
        card3 = sequential.get_next_card()
        sequential.record_answer(card3, card3.back, True)  # Correct
        
        stats = sequential.get_stats()
        
        self.assertEqual(stats.total_attempts, 3, "Should track total attempts")
        self.assertEqual(stats.correct_answers, 2, "Should track correct answers")
        self.assertEqual(stats.wrong_answers, 1, "Should track wrong answers")
        self.assertAlmostEqual(stats.accuracy, (2/3)*100, places=2, msg="Should calculate accuracy correctly")
        self.assertEqual(len(stats.wrong_cards), 1, "Should track wrong cards")
        self.assertEqual(stats.wrong_cards[0], card2, "Should track specific wrong card")
        
        print("✅ test_quiz_stats: PASSED")
    
    def test_quiz_mode_reset(self):
        """Test quiz mode reset functionality."""
        print("Testing QuizMode reset...")
        
        sequential = SequentialMode(self.test_cards)
        
        # Get a few cards and record answers
        card1 = sequential.get_next_card()
        sequential.record_answer(card1, "wrong", False)
        card2 = sequential.get_next_card() 
        sequential.record_answer(card2, card2.back, True)
        
        # Check state before reset
        stats_before = sequential.get_stats()
        self.assertEqual(stats_before.total_attempts, 2)
        self.assertEqual(sequential.current_index, 2)
        
        # Reset
        sequential.reset()
        
        # Check state after reset
        stats_after = sequential.get_stats()
        self.assertEqual(stats_after.total_attempts, 0, "Should reset attempts")
        self.assertEqual(stats_after.correct_answers, 0, "Should reset correct answers")
        self.assertEqual(stats_after.wrong_answers, 0, "Should reset wrong answers")
        self.assertEqual(len(stats_after.wrong_cards), 0, "Should reset wrong cards")
        self.assertEqual(sequential.current_index, 0, "Should reset current index")
        self.assertFalse(sequential.is_complete(), "Should not be complete after reset")
        
        print("✅ test_quiz_mode_reset: PASSED")
    
    def test_quiz_engine_initialization(self):
        """Test QuizEngine initialization with different modes."""
        print("Testing QuizEngine initialization...")
        
        # Test default mode (sequential)
        engine1 = QuizEngine(self.test_cards)
        self.assertIsInstance(engine1.quiz_mode, SequentialMode,
                            "Default mode should be sequential")
        
        # Test specific mode
        engine2 = QuizEngine(self.test_cards, 'adaptive')
        self.assertIsInstance(engine2.quiz_mode, AdaptiveMode,
                            "Should create adaptive mode when specified")
        
        # Test mode changing
        engine2.change_mode('random')
        self.assertIsInstance(engine2.quiz_mode, RandomMode,
                            "Should change to random mode")
        self.assertEqual(len(engine2.results), 0,
                        "Should clear results when changing mode")
        
        print("✅ test_quiz_engine_initialization: PASSED")


def run_quiz_logic_tests():
    """Run all quiz logic tests."""
    print("🧪 Running Quiz Logic Tests")
    print("=" * 50)
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestQuizModes)
    
    # Run tests with minimal output
    import os
    runner = unittest.TextTestRunner(verbosity=1, stream=open(os.devnull, 'w'))
    result = runner.run(suite)
    
    # Show summary
    print(f"\n📊 Quiz Logic Test Results:")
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
    test_instance = TestQuizModes()
    test_instance.setUp()
    
    try:
        test_instance.test_quiz_mode_factory()
        test_instance.test_sequential_mode_behavior()
        test_instance.test_random_mode_behavior()
        test_instance.test_adaptive_mode_behavior()
        test_instance.test_adaptive_mode_mastery()
        test_instance.test_quiz_stats()
        test_instance.test_quiz_mode_reset()
        test_instance.test_quiz_engine_initialization()
        
        print("\n🎉 All individual tests completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*50)
    run_quiz_logic_tests()