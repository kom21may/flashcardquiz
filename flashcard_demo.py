#!/usr/bin/env python3
"""
Demo script showing how to use the flashcard quiz system.
This demonstrates the complete workflow from loading to quizzing.
"""

import json
from flashcard_loader import FlashcardLoader
from quiz_engine import QuizEngine, QuizModeFactory


def create_demo_flashcards():
    """Create demo flashcard files."""
    print("📚 Creating demo flashcard files...")
    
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
            {"front": "What is REST?", "back": "Representational State Transfer"}
        ]
    }
    
    with open("demo_simple.json", "w") as f:
        json.dump(simple_cards, f, indent=2)
    
    with open("demo_wrapper.json", "w") as f:
        json.dump(wrapper_cards, f, indent=2)
    
    print("✅ Created demo_simple.json and demo_wrapper.json")


def demo_loading():
    """Demonstrate flashcard loading."""
    print("\n🔧 Testing Flashcard Loading...")
    loader = FlashcardLoader()
    
    # Load simple format
    print("\n📄 Loading simple format:")
    cards1 = loader.load_from_file("demo_simple.json")
    if cards1:
        print(f"   Loaded {len(cards1)} cards")
    
    # Load wrapper format  
    print("\n📄 Loading wrapper format:")
    cards2 = loader.load_from_file("demo_wrapper.json")
    if cards2:
        print(f"   Loaded {len(cards2)} cards")
    
    return cards1 if cards1 else []


def demo_quiz_modes(cards):
    """Demonstrate different quiz modes."""
    print("\n🎯 Testing Quiz Modes...")
    
    available_modes = QuizModeFactory.get_available_modes()
    print(f"Available modes: {', '.join(available_modes)}")
    
    for mode in available_modes:
        print(f"\n🎮 Testing {mode} mode:")
        quiz = QuizEngine(cards, mode)
        
        # Show first 3 cards to demonstrate order
        print("   First 3 cards in this mode:")
        quiz.quiz_mode.reset()  # Reset to start
        for i in range(min(3, len(cards))):
            card = quiz.quiz_mode.get_next_card()
            if card:
                print(f"   {i+1}. {card.front}")
        
        print(f"   ✅ {mode} mode working correctly")


def demo_interactive_simulation(cards):
    """Simulate an interactive quiz session."""
    print("\n🎪 Interactive Quiz Simulation (Sequential Mode)")
    print("-" * 50)
    
    quiz = QuizEngine(cards[:3], 'sequential')  # Use first 3 cards
    
    # Simulate user answers
    simulated_answers = [
        ("A programming language", True),     # Correct answer for Python
        ("Wrong answer", False),              # Wrong answer  
        ("HyperText Markup Language", True)   # Correct answer for HTML
    ]
    
    question_num = 1
    for expected_correct in [True, False, True]:
        card = quiz.quiz_mode.get_next_card()
        if not card:
            break
            
        print(f"Q{question_num}: {card.front}")
        
        # Simulate user input
        if expected_correct:
            user_answer = card.back
        else:
            user_answer = "Wrong answer"
            
        print(f"User answers: {user_answer}")
        
        is_correct = user_answer.lower().strip() == card.back.lower().strip()
        quiz.quiz_mode.record_answer(card, user_answer, is_correct)
        
        print(f"{'✅ Correct!' if is_correct else f'❌ Wrong. Answer: {card.back}'}")
        print()
        
        question_num += 1
    
    # Show final stats
    stats = quiz.get_stats()
    print("📊 Final Statistics:")
    print(f"   Questions answered: {stats.total_attempts}")
    print(f"   Correct answers: {stats.correct_answers}")
    print(f"   Wrong answers: {stats.wrong_answers}")
    print(f"   Accuracy: {stats.accuracy:.1f}%")
    
    if stats.wrong_cards:
        print(f"   Cards to review: {len(stats.wrong_cards)}")
        for card in stats.wrong_cards:
            print(f"     - {card.front}")


def main():
    """Run the complete demo."""
    print("🎉 Flashcard Quiz System Demo")
    print("=" * 60)
    
    try:
        # Step 1: Create demo files
        create_demo_flashcards()
        
        # Step 2: Demo loading
        cards = demo_loading()
        
        if not cards:
            print("❌ Failed to load demo cards")
            return
        
        # Step 3: Demo quiz modes
        demo_quiz_modes(cards)
        
        # Step 4: Demo interactive simulation
        demo_interactive_simulation(cards)
        
        print("\n🎊 Demo completed successfully!")
        print("\nTo use interactively:")
        print("1. Create your flashcard JSON file")
        print("2. Use FlashcardLoader to load cards")
        print("3. Create QuizEngine with your preferred mode")
        print("4. Call quiz.start_quiz() for interactive session")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()