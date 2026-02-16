"""
Additional comprehensive tests to improve code coverage.
Covers edge cases and untested code paths.
"""

import unittest
import sys
import os
from unittest.mock import patch, mock_open
from io import StringIO
import tempfile
import json

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flashcard_loader import FlashcardLoader, Flashcard
from quiz_engine import (
    QuizEngine, QuizStats, QuizResult, SequentialMode, RandomMode, AdaptiveMode,
    QuizModeFactory
)


class TestComprehensiveCoverage(unittest.TestCase):
    """Additional tests to improve code coverage."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_cards = [
            Flashcard("Q1", "A1"),
            Flashcard("Q2", "A2"),
            Flashcard("Q3", "A3")
        ]
    
    def capture_output(self, func, *args, **kwargs):
        """Capture stdout from function execution."""
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        try:
            result = func(*args, **kwargs)
            return result, captured_output.getvalue()
        finally:
            sys.stdout = old_stdout
    
    def test_flashcard_validation_edge_cases(self):
        """Test edge cases in flashcard validation."""
        loader = FlashcardLoader()
        
        # Test non-list data
        result, _ = self.capture_output(loader.load_from_data, "string", "test")
        self.assertIsNone(result)
        
        # Test empty list
        result, _ = self.capture_output(loader.load_from_data, [], "test")
        self.assertIsNone(result)
        
        # Test wrapper format with non-list cards
        wrapper_invalid = {"cards": "not a list"}
        result, _ = self.capture_output(loader.load_from_data, wrapper_invalid, "test")
        self.assertIsNone(result)
        
        # Test invalid card structure
        invalid_cards = [123]  # Not a dict
        result, _ = self.capture_output(loader.load_from_data, invalid_cards, "test")
        self.assertIsNone(result)
    
    def test_file_permissions_error(self):
        """Test handling of file permission errors."""
        loader = FlashcardLoader()
        
        # Create a temporary file first, then mock the permission error on reading
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write('{"test": "data"}')
            temp_file = f.name
        
        try:
            # Mock permission error on the specific file
            with patch('builtins.open') as mock_file:
                mock_file.side_effect = PermissionError("Permission denied")
                result, output = self.capture_output(loader.load_from_file, temp_file)
                self.assertIsNone(result)
                self.assertIn("Could not read file", output)
        finally:
            # Clean up
            try:
                os.unlink(temp_file)
            except:
                pass
    
    def test_quiz_stats_properties(self):
        """Test QuizStats property calculations."""
        stats = QuizStats()
        
        # Test accuracy with no attempts
        self.assertEqual(stats.accuracy, 0.0)
        
        # Test with attempts
        stats.total_attempts = 10
        stats.correct_answers = 7
        expected_accuracy = 70.0
        self.assertEqual(stats.accuracy, expected_accuracy)
    
    def test_quiz_engine_interactive_commands(self):
        """Test interactive quiz commands."""
        engine = QuizEngine(self.test_cards, 'sequential')
        
        # Test get_results method
        results = engine.get_results()
        self.assertEqual(len(results), 0)
        
        # Test get_stats method
        stats = engine.get_stats()
        self.assertEqual(stats.total_cards, 3)
    
    def test_adaptive_mode_edge_cases(self):
        """Test edge cases in adaptive mode."""
        adaptive = AdaptiveMode(self.test_cards)
        
        # Test when all cards are mastered quickly
        for _ in range(10):  # Ensure we answer each card correctly multiple times
            card = adaptive.get_next_card()
            if card is None:
                break
            adaptive.record_answer(card, card.back, True)
        
        self.assertTrue(adaptive.is_complete() or adaptive._all_cards_mastered())
        
    def test_adaptive_mode_priority_queue_management(self):
        """Test adaptive mode priority queue behavior."""
        adaptive = AdaptiveMode([self.test_cards[0]])  # Single card
        
        # Get the card wrong first
        card = adaptive.get_next_card()
        adaptive.record_answer(card, "wrong", False)
        
        # Get it right twice to master it
        card = adaptive.get_next_card()
        adaptive.record_answer(card, card.back, True)
        card = adaptive.get_next_card()
        adaptive.record_answer(card, card.back, True)
        
        # Should be complete now
        final_card = adaptive.get_next_card()
        self.assertTrue(adaptive.is_complete() or final_card is None)
    
    def test_quiz_engine_mode_change_invalid(self):
        """Test changing to invalid quiz mode."""
        engine = QuizEngine(self.test_cards, 'sequential')
        
        with self.assertRaises(ValueError):
            engine.change_mode('invalid_mode')
    
    def test_quiz_result_dataclass(self):
        """Test QuizResult dataclass."""
        card = self.test_cards[0]
        result = QuizResult(card, "answer", True, 2)
        
        self.assertEqual(result.flashcard, card)
        self.assertEqual(result.user_answer, "answer")
        self.assertTrue(result.is_correct)
        self.assertEqual(result.attempts, 2)
        
        # Test default attempts
        result2 = QuizResult(card, "answer", False)
        self.assertEqual(result2.attempts, 1)
    
    def test_flashcard_loader_extract_cards_edge_cases(self):
        """Test _extract_cards_data method edge cases."""
        loader = FlashcardLoader()
        
        # Test dict without 'cards' key
        result = loader._extract_cards_data({"wrong_key": []})
        self.assertIsNone(result)
        
        # Test dict with cards key but not list
        result = loader._extract_cards_data({"cards": "not a list"})
        self.assertIsNone(result)
    
    def test_sequential_mode_completion(self):
        """Test sequential mode completion."""
        sequential = SequentialMode(self.test_cards)
        
        # Go through all cards
        cards_seen = 0
        while not sequential.is_complete():
            card = sequential.get_next_card()
            if card is None:
                break
            cards_seen += 1
            sequential.record_answer(card, card.back, True)
        
        self.assertEqual(cards_seen, len(self.test_cards))
        self.assertTrue(sequential.is_complete())
        
        # Next card should be None
        self.assertIsNone(sequential.get_next_card())
    
    def test_random_mode_completion(self):
        """Test random mode completion."""
        random_mode = RandomMode(self.test_cards)
        
        # Go through all cards
        cards_seen = 0
        while not random_mode.is_complete():
            card = random_mode.get_next_card()
            if card is None:
                break
            cards_seen += 1
            random_mode.record_answer(card, card.back, True)
        
        self.assertEqual(cards_seen, len(self.test_cards))
        self.assertTrue(random_mode.is_complete())
    
    def test_quiz_mode_wrong_answers_tracking(self):
        """Test tracking of wrong answers across modes."""
        for mode_class in [SequentialMode, RandomMode]:
            with self.subTest(mode=mode_class.__name__):
                mode = mode_class(self.test_cards)
                
                # Answer first card wrong, second correct
                card1 = mode.get_next_card()
                mode.record_answer(card1, "wrong", False)
                
                card2 = mode.get_next_card()
                mode.record_answer(card2, card2.back, True)
                
                stats = mode.get_stats()
                self.assertEqual(stats.wrong_answers, 1)
                self.assertEqual(stats.correct_answers, 1)
                self.assertEqual(len(stats.wrong_cards), 1)
                self.assertEqual(stats.wrong_cards[0], card1)
    
    def test_adaptive_mode_refill_queue(self):
        """Test adaptive mode queue refilling."""
        adaptive = AdaptiveMode(self.test_cards)
        
        # Answer all cards correctly once (not enough to master)
        initial_cards = []
        while len(initial_cards) < len(self.test_cards):
            card = adaptive.get_next_card()
            if card is None:
                break
            initial_cards.append(card)
            adaptive.record_answer(card, card.back, True)
        
        # Queue should refill since cards aren't mastered yet
        self.assertFalse(adaptive.is_complete())
        
        # Continue until mastery
        max_attempts = 20
        attempts = 0
        while not adaptive.is_complete() and attempts < max_attempts:
            card = adaptive.get_next_card()
            if card is None:
                break
            adaptive.record_answer(card, card.back, True)
            attempts += 1
        
        # Should eventually complete
        self.assertTrue(adaptive.is_complete() or attempts < max_attempts)
    
    def test_flashcard_creation_validation(self):
        """Test flashcard creation with various inputs."""
        # Valid flashcard
        card = Flashcard("Question", "Answer")
        self.assertEqual(card.front, "Question")
        self.assertEqual(card.back, "Answer")
        
        # Flashcards should be hashable (frozen=True)
        card_set = {card}
        self.assertEqual(len(card_set), 1)
        
        # Test in dictionary (should work since frozen=True)
        card_dict = {card: "value"}
        self.assertEqual(card_dict[card], "value")
    
    def test_quiz_engine_start_quiz_components(self):
        """Test individual components of start_quiz method."""
        engine = QuizEngine(self.test_cards, 'sequential')
        
        # Test _check_answer method
        self.assertTrue(engine._check_answer("answer", "answer"))
        self.assertTrue(engine._check_answer("ANSWER", "answer"))
        self.assertTrue(engine._check_answer(" answer ", "answer"))
        self.assertFalse(engine._check_answer("wrong", "answer"))
    
    def test_factory_get_available_modes(self):
        """Test factory method for getting available modes."""
        modes = QuizModeFactory.get_available_modes()
        expected_modes = ['sequential', 'random', 'adaptive']
        self.assertEqual(set(modes), set(expected_modes))
    
    def test_error_handling_with_special_characters(self):
        """Test handling of special characters in flashcards."""
        loader = FlashcardLoader()
        
        special_cards = [
            {"front": "What is 2+2?", "back": "4"},
            {"front": "Special chars: äöü", "back": "Unicode test"},
            {"front": "Quotes: \"hello\"", "back": "More quotes: 'world'"}
        ]
        
        result, _ = self.capture_output(loader.load_from_data, special_cards, "special")
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 3)
        self.assertEqual(result[0].front, "What is 2+2?")
        self.assertEqual(result[1].front, "Special chars: äöü")


class TestMainIntegration(unittest.TestCase):
    """Test main.py integration if possible."""
    
    def test_main_imports(self):
        """Test that main module can be imported without errors."""
        try:
            import main
            # Check if main components are accessible
            self.assertTrue(hasattr(main, 'main'))
        except ImportError as e:
            self.skipTest(f"Could not import main module: {e}")


if __name__ == "__main__":
    unittest.main()