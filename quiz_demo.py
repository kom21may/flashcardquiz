"""
Demo script showing how to use the quiz engine.
"""

from flashcard_loader import FlashcardLoader
from quiz_engine import QuizEngine, QuizModeFactory
import json


def create_sample_flashcards():
    """Create sample flashcard files for demonstration."""
    # Simple format
    simple_cards = [
        {"front": "What is Python?", "back": "A programming language"},
        {"front": "What is JSON?", "back": "JavaScript Object Notation"},
        {"front": "What is HTML?", "back": "HyperText Markup Language"},
        {"front": "What is CSS?", "back": "Cascading Style Sheets"},
        {"front": "What is SQL?", "back": "Structured Query Language"}
    ]
    
    # Wrapper format
    wrapper_cards = {
        "cards": [
            {"front": "What is Git?", "back": "Version control system"},
            {"front": "What is API?", "back": "Application Programming Interface"},
            {"front": "What is REST?", "back": "Representational State Transfer"},
            {"front": "What is HTTP?", "back": "HyperText Transfer Protocol"}
        ]
    }
    
    with open("/tmp/simple_cards.json", "w") as f:
        json.dump(simple_cards, f, indent=2)
    
    with open("/tmp/wrapper_cards.json", "w") as f:
        json.dump(wrapper_cards, f, indent=2)
    
    print("✅ Created sample flashcard files:")
    print("   - /tmp/simple_cards.json (simple format)")
    print("   - /tmp/wrapper_cards.json (wrapper format)\n")


def demo_quiz_modes():
    """Demonstrate different quiz modes."""
    print("🎯 Quiz Engine Demo")
    print("=" * 50)
    
    # Create sample files
    create_sample_flashcards()
    
    # Load flashcards
    loader = FlashcardLoader()
    cards = loader.load_from_file("/tmp/simple_cards.json")
    
    if not cards:
        print("❌ Failed to load flashcards")
        return
    
    print(f"📚 Loaded {len(cards)} flashcards\n")
    
    # Demo available modes
    print("Available quiz modes:")
    for mode in QuizModeFactory.get_available_modes():
        print(f"  - {mode}")
    print()
    
    # Demo each mode
    for mode in ['sequential', 'random', 'adaptive']:
        print(f"🎮 Demo: {mode.title()} Mode")
        print("-" * 30)
        
        quiz = QuizEngine(cards, mode)
        print(f"Created quiz with {quiz.quiz_mode.__class__.__name__}")
        
        # Show first few cards to demonstrate order
        print("First 3 cards in this mode:")
        for i in range(min(3, len(cards))):
            card = quiz.quiz_mode.get_next_card()
            if card:
                print(f"  {i+1}. {card.front}")
        
        # Reset for next demo
        quiz.quiz_mode.reset()
        print()


def demo_interactive_quiz():
    """Show how to run an interactive quiz (without actual interaction)."""
    print("🎮 Interactive Quiz Demo")
    print("=" * 30)
    print("To run an interactive quiz, you would use:")
    print()
    print("```python")
    print("from flashcard_loader import FlashcardLoader")
    print("from quiz_engine import QuizEngine")
    print()
    print("# Load cards")
    print("loader = FlashcardLoader()")
    print("cards = loader.load_from_file('your_cards.json')")
    print()
    print("# Create and start quiz")
    print("quiz = QuizEngine(cards, 'adaptive')  # or 'sequential', 'random'")
    print("quiz.start_quiz()  # This starts the interactive session")
    print("```")
    print()
    print("During the quiz, you can:")
    print("  - Type your answers")
    print("  - Type 'stats' to see current statistics")
    print("  - Type 'quit' to exit early")
    print()


def demo_adaptive_mode_features():
    """Demonstrate adaptive mode features."""
    print("🧠 Adaptive Mode Features")
    print("=" * 30)
    print("The adaptive mode has special features:")
    print()
    print("1. 🎯 Prioritizes cards you get wrong")
    print("2. 🔄 Repeats difficult cards until mastered")
    print("3. ✅ Each card must be answered correctly 2+ times")
    print("4. 📊 Tracks attempts and accuracy per card")
    print("5. 🎲 Initially shuffles cards for variety")
    print()
    print("Perfect for spaced repetition learning!")


if __name__ == "__main__":
    demo_quiz_modes()
    print()
    demo_interactive_quiz()
    print()
    demo_adaptive_mode_features()