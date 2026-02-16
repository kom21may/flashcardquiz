"""
Quiz engine implementation using Strategy pattern.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict
import random
from dataclasses import dataclass, field
from flashcard_loader import Flashcard


@dataclass
class QuizResult:
    """Represents the result of answering a quiz question."""
    flashcard: Flashcard
    user_answer: str
    is_correct: bool
    attempts: int = 1


@dataclass
class QuizStats:
    """Tracks quiz statistics."""
    total_cards: int = 0
    correct_answers: int = 0
    wrong_answers: int = 0
    total_attempts: int = 0
    wrong_cards: List[Flashcard] = field(default_factory=list)
    
    @property
    def accuracy(self) -> float:
        """Calculate accuracy percentage."""
        if self.total_attempts == 0:
            return 0.0
        return (self.correct_answers / self.total_attempts) * 100


class QuizMode(ABC):
    """Abstract base class for quiz modes using Strategy pattern."""
    
    def __init__(self, flashcards: List[Flashcard]):
        """
        Initialize quiz mode with flashcards.
        
        Args:
            flashcards: List of flashcards to quiz on
        """
        self.flashcards = flashcards.copy()
        self.stats = QuizStats(total_cards=len(flashcards))
        self.current_index = 0
        self.quiz_complete = False
    
    @abstractmethod
    def get_next_card(self) -> Optional[Flashcard]:
        """
        Get the next flashcard for the quiz.
        
        Returns:
            Next flashcard or None if quiz is complete
        """
        pass
    
    @abstractmethod
    def record_answer(self, flashcard: Flashcard, user_answer: str, is_correct: bool) -> None:
        """
        Record the user's answer and update internal state.
        
        Args:
            flashcard: The flashcard that was answered
            user_answer: User's answer
            is_correct: Whether the answer was correct
        """
        pass
    
    def is_complete(self) -> bool:
        """Check if the quiz is complete."""
        return self.quiz_complete
    
    def get_stats(self) -> QuizStats:
        """Get current quiz statistics."""
        return self.stats
    
    def reset(self) -> None:
        """Reset the quiz to start over."""
        self.current_index = 0
        self.quiz_complete = False
        self.stats = QuizStats(total_cards=len(self.flashcards))


class SequentialMode(QuizMode):
    """Sequential quiz mode - presents cards in order 1, 2, 3..."""
    
    def get_next_card(self) -> Optional[Flashcard]:
        """Get next card in sequential order."""
        if self.current_index >= len(self.flashcards):
            self.quiz_complete = True
            return None
        
        card = self.flashcards[self.current_index]
        self.current_index += 1
        return card
    
    def record_answer(self, flashcard: Flashcard, user_answer: str, is_correct: bool) -> None:
        """Record answer and update stats."""
        self.stats.total_attempts += 1
        
        if is_correct:
            self.stats.correct_answers += 1
        else:
            self.stats.wrong_answers += 1
            if flashcard not in self.stats.wrong_cards:
                self.stats.wrong_cards.append(flashcard)


class RandomMode(QuizMode):
    """Random quiz mode - shuffles card order."""
    
    def __init__(self, flashcards: List[Flashcard]):
        """Initialize with shuffled flashcards."""
        super().__init__(flashcards)
        random.shuffle(self.flashcards)
    
    def get_next_card(self) -> Optional[Flashcard]:
        """Get next card in random order."""
        if self.current_index >= len(self.flashcards):
            self.quiz_complete = True
            return None
        
        card = self.flashcards[self.current_index]
        self.current_index += 1
        return card
    
    def record_answer(self, flashcard: Flashcard, user_answer: str, is_correct: bool) -> None:
        """Record answer and update stats."""
        self.stats.total_attempts += 1
        
        if is_correct:
            self.stats.correct_answers += 1
        else:
            self.stats.wrong_answers += 1
            if flashcard not in self.stats.wrong_cards:
                self.stats.wrong_cards.append(flashcard)


class AdaptiveMode(QuizMode):
    """Adaptive quiz mode - prioritizes cards the user gets wrong."""
    
    def __init__(self, flashcards: List[Flashcard]):
        """Initialize adaptive mode."""
        super().__init__(flashcards)
        self.card_attempts: Dict[Flashcard, int] = {card: 0 for card in flashcards}
        self.card_correct: Dict[Flashcard, int] = {card: 0 for card in flashcards}
        self.priority_queue = flashcards.copy()
        random.shuffle(self.priority_queue)
        self.min_correct_per_card = 2  # Each card must be answered correctly at least twice
    
    def get_next_card(self) -> Optional[Flashcard]:
        """Get next card prioritizing incorrectly answered cards."""
        if not self.priority_queue:
            # Check if all cards have been mastered
            if self._all_cards_mastered():
                self.quiz_complete = True
                return None
            else:
                # Refill queue with cards that need more practice
                self._refill_priority_queue()
        
        if not self.priority_queue:
            self.quiz_complete = True
            return None
        
        # Get card with highest priority (most mistakes or least correct answers)
        card = self._get_highest_priority_card()
        return card
    
    def record_answer(self, flashcard: Flashcard, user_answer: str, is_correct: bool) -> None:
        """Record answer and update adaptive priorities."""
        self.stats.total_attempts += 1
        self.card_attempts[flashcard] += 1
        
        if is_correct:
            self.stats.correct_answers += 1
            self.card_correct[flashcard] += 1
            
            # Remove from priority queue if mastered
            if (self.card_correct[flashcard] >= self.min_correct_per_card and 
                flashcard in self.priority_queue):
                self.priority_queue.remove(flashcard)
        else:
            self.stats.wrong_answers += 1
            if flashcard not in self.stats.wrong_cards:
                self.stats.wrong_cards.append(flashcard)
            
            # Add back to priority queue with higher priority
            if flashcard not in self.priority_queue:
                self.priority_queue.insert(0, flashcard)
    
    def _all_cards_mastered(self) -> bool:
        """Check if all cards have been mastered."""
        return all(self.card_correct[card] >= self.min_correct_per_card 
                  for card in self.flashcards)
    
    def _refill_priority_queue(self) -> None:
        """Refill priority queue with cards that need practice."""
        self.priority_queue = [
            card for card in self.flashcards 
            if self.card_correct[card] < self.min_correct_per_card
        ]
        # Sort by number of correct answers (ascending) and attempts (descending)
        self.priority_queue.sort(key=lambda c: (self.card_correct[c], -self.card_attempts[c]))
    
    def _get_highest_priority_card(self) -> Flashcard:
        """Get the card with highest priority (needs most practice)."""
        if not self.priority_queue:
            return None
        
        # Sort by priority: fewest correct answers first, then most attempts
        self.priority_queue.sort(key=lambda c: (self.card_correct[c], -self.card_attempts[c]))
        return self.priority_queue.pop(0)


class QuizModeFactory:
    """Factory class to create quiz modes based on user input."""
    
    @staticmethod
    def create_mode(mode_type: str, flashcards: List[Flashcard]) -> QuizMode:
        """
        Create a quiz mode based on the specified type.
        
        Args:
            mode_type: Type of quiz mode ('sequential', 'random', 'adaptive')
            flashcards: List of flashcards for the quiz
            
        Returns:
            QuizMode instance
            
        Raises:
            ValueError: If mode_type is not recognized
        """
        mode_type = mode_type.lower().strip()
        
        if mode_type == 'sequential':
            return SequentialMode(flashcards)
        elif mode_type == 'random':
            return RandomMode(flashcards)
        elif mode_type == 'adaptive':
            return AdaptiveMode(flashcards)
        else:
            raise ValueError(f"Unknown quiz mode: {mode_type}. "
                           f"Available modes: 'sequential', 'random', 'adaptive'")
    
    @staticmethod
    def get_available_modes() -> List[str]:
        """Get list of available quiz modes."""
        return ['sequential', 'random', 'adaptive']


class QuizEngine:
    """Main quiz engine that orchestrates the quiz using different modes."""
    
    def __init__(self, flashcards: List[Flashcard], mode_type: str = 'sequential'):
        """
        Initialize quiz engine.
        
        Args:
            flashcards: List of flashcards for the quiz
            mode_type: Quiz mode type
        """
        self.flashcards = flashcards
        self.quiz_mode = QuizModeFactory.create_mode(mode_type, flashcards)
        self.results: List[QuizResult] = []
    
    def start_quiz(self) -> None:
        """Start the interactive quiz."""
        print(f"🎯 Starting quiz with {len(self.flashcards)} flashcards")
        print(f"📝 Mode: {self.quiz_mode.__class__.__name__}")
        print("💡 Type 'quit' to exit, 'stats' to see statistics\n")
        
        while not self.quiz_mode.is_complete():
            card = self.quiz_mode.get_next_card()
            if card is None:
                break
            
            # Present the question
            print(f"❓ {card.front}")
            user_answer = input("Your answer: ").strip()
            
            # Handle special commands
            if user_answer.lower() == 'quit':
                print("👋 Quiz ended by user")
                break
            elif user_answer.lower() == 'stats':
                self._show_stats()
                continue
            
            # Check answer
            is_correct = self._check_answer(user_answer, card.back)
            
            # Record result
            result = QuizResult(card, user_answer, is_correct)
            self.results.append(result)
            self.quiz_mode.record_answer(card, user_answer, is_correct)
            
            # Show feedback
            if is_correct:
                print("✅ Correct!\n")
            else:
                print(f"❌ Incorrect. The answer is: {card.back}\n")
        
        # Show final results
        self._show_final_results()
    
    def _check_answer(self, user_answer: str, correct_answer: str) -> bool:
        """Check if user answer is correct (case-insensitive)."""
        return user_answer.lower().strip() == correct_answer.lower().strip()
    
    def _show_stats(self) -> None:
        """Show current quiz statistics."""
        stats = self.quiz_mode.get_stats()
        print("\n📊 Quiz Statistics:")
        print(f"   Total attempts: {stats.total_attempts}")
        print(f"   Correct: {stats.correct_answers}")
        print(f"   Wrong: {stats.wrong_answers}")
        print(f"   Accuracy: {stats.accuracy:.1f}%")
        if stats.wrong_cards:
            print(f"   Cards to review: {len(stats.wrong_cards)}")
        print()
    
    def _show_final_results(self) -> None:
        """Show final quiz results."""
        stats = self.quiz_mode.get_stats()
        print("🏁 Quiz Complete!")
        print("=" * 40)
        self._show_stats()
        
        if stats.wrong_cards:
            print("📚 Cards to review:")
            for i, card in enumerate(stats.wrong_cards, 1):
                print(f"   {i}. {card.front} → {card.back}")
    
    def change_mode(self, mode_type: str) -> None:
        """Change quiz mode and reset."""
        self.quiz_mode = QuizModeFactory.create_mode(mode_type, self.flashcards)
        self.results.clear()
        print(f"🔄 Switched to {self.quiz_mode.__class__.__name__}")
    
    def get_results(self) -> List[QuizResult]:
        """Get quiz results."""
        return self.results.copy()
    
    def get_stats(self) -> QuizStats:
        """Get current quiz statistics."""
        return self.quiz_mode.get_stats()