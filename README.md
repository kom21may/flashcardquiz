# Flashcard Quiz System - AI-Assisted Development Project

A comprehensive flashcard quiz application built with Python, demonstrating effective AI-assisted development practices, design patterns, and test-driven development. This project showcases Strategy and Factory patterns with three distinct quiz modes and robust data validation.

## 🎯 Project Overview

This flashcard quiz system allows users to study with different learning strategies:
- **Sequential Mode**: Study cards in order (1, 2, 3...)
- **Random Mode**: Shuffled card presentation for variety  
- **Adaptive Mode**: Prioritizes cards you get wrong for spaced repetition learning

## ✨ Features

- **Dual JSON Format Support**: Load flashcards from simple arrays or wrapper objects
- **Three Quiz Modes**: Sequential, Random, and Adaptive learning strategies
- **Friendly Error Handling**: No raw Python tracebacks, clear user guidance
- **Comprehensive Statistics**: Track accuracy, attempts, and cards needing review
- **Design Patterns**: Strategy pattern for quiz modes, Factory pattern for mode selection
- **Interactive Sessions**: Type answers, view stats, quit anytime

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation & Setup

1. **Clone and navigate to project:**
   ```bash
   cd /path/to/project/starter
   ```

2. **Install dependencies:**
   ```bash
   pip install pytest pytest-cov
   ```

3. **Run the demo:**
   ```bash
   python flashcard_demo.py
   ```

4. **Run tests:**
   ```bash
   python -m pytest tests/ --cov=flashcard_loader --cov=quiz_engine --cov-report=term-missing
   ```

## 📚 Usage Examples

### Creating Flashcard Files

**Simple Format:**
```json
[
  {"front": "What is Python?", "back": "A programming language"},
  {"front": "What is JSON?", "back": "JavaScript Object Notation"}
]
```

**Wrapper Format:**
```json
{
  "cards": [
    {"front": "What is Git?", "back": "Version control system"},
    {"front": "What is API?", "back": "Application Programming Interface"}
  ]
}
```

### Basic Usage

```python
from flashcard_loader import FlashcardLoader
from quiz_engine import QuizEngine

# Load flashcards
loader = FlashcardLoader()
cards = loader.load_from_file("my_flashcards.json")

# Create quiz with adaptive mode
quiz = QuizEngine(cards, 'adaptive')

# Start interactive quiz
quiz.start_quiz()
```

### Programmatic Usage

```python
# Load cards and create quiz
cards = loader.load_from_file("flashcards.json")
quiz = QuizEngine(cards, 'sequential')

# Simulate answering questions
while not quiz.quiz_mode.is_complete():
    card = quiz.quiz_mode.get_next_card()
    if card:
        user_answer = input(f"Q: {card.front}\nA: ")
        is_correct = user_answer.lower() == card.back.lower()
        quiz.quiz_mode.record_answer(card, user_answer, is_correct)

# View final statistics  
stats = quiz.get_stats()
print(f"Accuracy: {stats.accuracy:.1f}%")
```

## 🧪 Testing

The project includes comprehensive testing with **81% code coverage** (exceeds 80% requirement).

### Run Tests

```bash
# All tests with coverage
python -m pytest tests/ --cov=flashcard_loader --cov=quiz_engine --cov-report=term-missing

# Use the convenience script
./test_coverage.sh

# Run specific test categories
python -m pytest tests/test_flashcard_loader.py -v  # Data loading tests
python -m pytest tests/test_quiz_modes.py -v        # Quiz logic tests  
python -m pytest tests/test_integration.py -v       # Integration tests
```

### Test Coverage Results

- **flashcard_loader.py**: 92% coverage
- **quiz_engine.py**: 76% coverage  
- **Total main modules**: 81% coverage
- **Tests passing**: 55/55 ✅

### Key Test Scenarios ✅

- **A1. test_load_valid_flashcards_array**: Loads list format correctly
- **A2. test_load_invalid_json**: Handles bad JSON gracefully  
- **A3. test_load_missing_required_field**: Rejects cards without required fields
- **B1. test_quiz_mode_factory**: Factory returns correct class objects
- **B2. test_adaptive_mode_behavior**: Repeats incorrect questions (verified)
- **C1. test_full_session**: Full workflow with statistics validation

## 🏗️ Architecture & Design Patterns

### Strategy Pattern (Quiz Modes)
```python
# Abstract base class
class QuizMode(ABC):
    @abstractmethod
    def get_next_card(self) -> Optional[Flashcard]:
        pass

# Concrete implementations
class SequentialMode(QuizMode): # 1, 2, 3...
class RandomMode(QuizMode):     # Shuffled order  
class AdaptiveMode(QuizMode):   # Prioritizes wrong answers
```

### Factory Pattern (Mode Selection)
```python
class QuizModeFactory:
    @staticmethod
    def create_mode(mode_type: str, flashcards: List[Flashcard]) -> QuizMode:
        if mode_type == 'sequential':
            return SequentialMode(flashcards)
        elif mode_type == 'adaptive':  
            return AdaptiveMode(flashcards)
        # etc...
```

## 📁 Project Structure

```
starter/
├── flashcard_loader.py           # Data loading & validation
├── quiz_engine.py                # Quiz system with Strategy & Factory patterns
├── flashcard_demo.py             # Complete system demonstration
├── main.py                       # Original task management demo
├── run_all_tests.py             # Comprehensive test runner
├── test_coverage.sh             # Coverage analysis script
├── tests/                       # Comprehensive test suite
│   ├── test_flashcard_loader.py  # Data loader tests
│   ├── test_quiz_modes.py        # Quiz logic tests
│   ├── test_integration.py       # Integration tests
│   ├── test_comprehensive_coverage.py # Edge cases & coverage
│   └── [other existing tests]
├── docs/
│   ├── ai_edit_log.md           # AI collaboration documentation
│   └── [other docs]
├── utils/                       # Original utility modules
└── requirements.txt             # Dependencies
```

## 🤖 AI-Assisted Development

This project was built using AI-assisted development practices, demonstrating effective human-AI collaboration:

### Key AI Collaboration Examples

1. **Data Loader Implementation**: AI provided initial structure, human added hashability and enhanced error handling
2. **Strategy Pattern Design**: AI generated design patterns, human refined adaptive mode logic  
3. **Comprehensive Testing**: AI created test framework, human added edge cases for >80% coverage
4. **Error Handling**: AI provided basic validation, human enhanced with user-friendly messages

See `docs/ai_edit_log.md` for detailed documentation of 5+ AI collaboration examples with prompts, improvements, and lessons learned.

### AI Collaboration Statistics
- **Total interactions**: 5 major documented sessions
- **AI-generated code**: ~800 lines across core modules
- **Human modifications**: ~150 lines of improvements and fixes
- **Coverage achieved**: 81% (target: >80%)

## 🛠️ Development Tools

- **Testing**: pytest with coverage analysis
- **Code Quality**: Following Python best practices
- **Error Handling**: Graceful degradation with user-friendly messages
- **Documentation**: Comprehensive inline docs and external documentation

## 🎯 Key Learning Outcomes

- ✅ **Design Patterns**: Strategy and Factory patterns in real application
- ✅ **AI Collaboration**: Effective human-AI development workflow  
- ✅ **Test-Driven Development**: 81% coverage with comprehensive edge case testing
- ✅ **Error Handling**: User-friendly error messages without raw tracebacks
- ✅ **Code Quality**: Well-structured, maintainable, and documented code

## 📊 Performance Metrics

- **Test Coverage**: 81% (exceeds 80% requirement)
- **Test Results**: 55/55 tests passing
- **Error Handling**: 100% graceful error handling, no raw tracebacks
- **Design Pattern Implementation**: Strategy + Factory patterns fully functional
- **Adaptive Learning**: Verified to repeat incorrect answers for spaced repetition

## 🚀 Demo Commands

```bash
# See the full system in action
python flashcard_demo.py

# Run interactive quiz (when implemented)
python -c "
from flashcard_loader import FlashcardLoader
from quiz_engine import QuizEngine
cards = FlashcardLoader().load_from_file('demo_simple.json')  
quiz = QuizEngine(cards, 'adaptive')
print('Quiz created! Use quiz.start_quiz() for interactive session')
"

# Run comprehensive tests
python run_all_tests.py
```

## 🤝 Contributing

This project demonstrates AI-assisted development practices. Key principles:

1. **AI provides scaffolding**, humans add domain expertise
2. **Test thoroughly** - AI code needs comprehensive validation  
3. **User experience matters** - improve error messages and workflows
4. **Document decisions** - track AI interactions and modifications

## 📄 License

This project is part of an educational AI-assisted development curriculum.

---

**🎉 Achievement Unlocked**: Built a complete flashcard quiz system with design patterns, comprehensive testing (81% coverage), and effective AI collaboration - demonstrating modern software engineering practices!