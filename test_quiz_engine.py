"""
Test script for the quiz engine with all modes.
"""

from flashcard_loader import FlashcardLoader, Flashcard
from quiz_engine import QuizEngine, QuizModeFactory


def test_quiz_modes():
    """Test the quiz engine with different modes."""
    # Create test flashcards
    test_cards = [
        Flashcard("What is Python?", "A programming language"),
        Flashcard("What is JSON?", "JavaScript Object Notation"),
        Flashcard("What is HTML?", "HyperText Markup Language"),
        Flashcard("What is CSS?", "Cascading Style Sheets"),
        Flashcard("What is SQL?", "Structured Query Language")
    ]
    
    print("🧪 Testing Quiz Engine\n")
    
    # Test Factory pattern
    print("Test 1: QuizModeFactory")
    print(f"Available modes: {QuizModeFactory.get_available_modes()}")
    
    try:
        sequential = QuizModeFactory.create_mode('sequential', test_cards)
        print(f"✅ Created SequentialMode: {sequential.__class__.__name__}")
        
        random_mode = QuizModeFactory.create_mode('random', test_cards)
        print(f"✅ Created RandomMode: {random_mode.__class__.__name__}")
        
        adaptive = QuizModeFactory.create_mode('adaptive', test_cards)
        print(f"✅ Created AdaptiveMode: {adaptive.__class__.__name__}")
        
        # Test invalid mode
        try:
            QuizModeFactory.create_mode('invalid', test_cards)
        except ValueError as e:
            print(f"✅ Factory correctly rejected invalid mode: {e}")
        
    except Exception as e:
        print(f"❌ Factory test failed: {e}")
    
    print("\nTest 2: Sequential Mode Simulation")
    sequential_quiz = QuizEngine(test_cards, 'sequential')
    simulate_quiz(sequential_quiz, "sequential")
    
    print("\nTest 3: Random Mode Simulation")
    random_quiz = QuizEngine(test_cards, 'random')
    simulate_quiz(random_quiz, "random")
    
    print("\nTest 4: Adaptive Mode Simulation")
    adaptive_quiz = QuizEngine(test_cards, 'adaptive')
    simulate_adaptive_quiz(adaptive_quiz)


def simulate_quiz(quiz_engine, mode_name):
    """Simulate a quiz with predefined answers."""
    print(f"🎯 Simulating {mode_name} mode quiz")
    
    # Predefined answers (some correct, some wrong)
    answers = [
        "A programming language",  # Correct
        "wrong answer",           # Wrong
        "HyperText Markup Language",  # Correct
        "wrong answer",           # Wrong
        "Structured Query Language"  # Correct
    ]
    
    answer_index = 0
    question_count = 0
    
    while not quiz_engine.quiz_mode.is_complete() and question_count < 10:
        card = quiz_engine.quiz_mode.get_next_card()
        if card is None:
            break
        
        print(f"  Q: {card.front}")
        
        # Use predefined answer or cycle through them
        user_answer = answers[answer_index % len(answers)]
        answer_index += 1
        question_count += 1
        
        print(f"  A: {user_answer}")
        
        is_correct = user_answer.lower().strip() == card.back.lower().strip()
        quiz_engine.quiz_mode.record_answer(card, user_answer, is_correct)
        quiz_engine.results.append(
            type('QuizResult', (), {
                'flashcard': card, 
                'user_answer': user_answer, 
                'is_correct': is_correct
            })()
        )
        
        print(f"  {'✅ Correct' if is_correct else '❌ Wrong'}")
        print()
        
        if question_count >= 5:  # Limit for demo
            break
    
    # Show final stats
    stats = quiz_engine.get_stats()
    print(f"📊 Final Stats for {mode_name} mode:")
    print(f"   Questions: {question_count}")
    print(f"   Correct: {stats.correct_answers}")
    print(f"   Wrong: {stats.wrong_answers}")
    print(f"   Accuracy: {stats.accuracy:.1f}%")


def simulate_adaptive_quiz(quiz_engine):
    """Simulate adaptive quiz showing how it prioritizes wrong answers."""
    print("🎯 Simulating adaptive mode quiz")
    print("   (This mode will repeat cards you get wrong)")
    
    # Simulate getting some answers wrong initially, then right
    wrong_cards = []
    question_count = 0
    
    while not quiz_engine.quiz_mode.is_complete() and question_count < 15:
        card = quiz_engine.quiz_mode.get_next_card()
        if card is None:
            break
        
        print(f"  Q{question_count + 1}: {card.front}")
        
        # Strategy: Get Python and HTML wrong first few times, then correct
        if "Python" in card.front or "HTML" in card.front:
            if card not in wrong_cards:
                # First time seeing this card - get it wrong
                user_answer = "wrong answer"
                wrong_cards.append(card)
            else:
                # We've seen this before - get it right now
                user_answer = card.back
        else:
            # Get other cards right immediately
            user_answer = card.back
        
        question_count += 1
        print(f"  A: {user_answer}")
        
        is_correct = user_answer.lower().strip() == card.back.lower().strip()
        quiz_engine.quiz_mode.record_answer(card, user_answer, is_correct)
        
        print(f"  {'✅ Correct' if is_correct else '❌ Wrong'}")
        
        # Show which cards are in priority queue
        if hasattr(quiz_engine.quiz_mode, 'priority_queue'):
            queue_fronts = [c.front[:20] + "..." if len(c.front) > 20 else c.front 
                           for c in quiz_engine.quiz_mode.priority_queue[:3]]
            print(f"  Priority queue: {queue_fronts}")
        print()
    
    # Show final stats
    stats = quiz_engine.get_stats()
    print("📊 Final Stats for adaptive mode:")
    print(f"   Total attempts: {stats.total_attempts}")
    print(f"   Correct: {stats.correct_answers}")
    print(f"   Wrong: {stats.wrong_answers}")
    print(f"   Accuracy: {stats.accuracy:.1f}%")
    print(f"   Cards that needed review: {len(stats.wrong_cards)}")


def demo_interactive_features():
    """Demo the interactive features without actual input."""
    print("\n🎮 Interactive Features Demo")
    print("   (In real use, these would be interactive)")
    
    # Load flashcards from file
    loader = FlashcardLoader()
    
    # Create a sample file
    import json
    sample_data = [
        {"front": "What is Python?", "back": "A programming language"},
        {"front": "What is Git?", "back": "Version control system"}
    ]
    
    with open("/tmp/sample_cards.json", "w") as f:
        json.dump(sample_data, f, indent=2)
    
    cards = loader.load_from_file("/tmp/sample_cards.json")
    if cards:
        print(f"✅ Loaded {len(cards)} cards from file")
        
        # Demo mode switching
        quiz = QuizEngine(cards, 'sequential')
        print(f"✅ Created quiz in sequential mode")
        
        quiz.change_mode('adaptive')
        print(f"✅ Switched to adaptive mode")
        
        print("✅ All interactive features working")


if __name__ == "__main__":
    test_quiz_modes()
    demo_interactive_features()