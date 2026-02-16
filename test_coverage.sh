#!/bin/bash
# Simple script to run pytest with coverage

# Add local bin to PATH
export PATH="/voc/work/.local/bin:$PATH"

echo "🧪 Running tests with coverage analysis..."
echo "============================================="

# Run pytest with coverage
/voc/work/.local/bin/pytest tests/ --cov=flashcard_loader --cov=quiz_engine --cov-report=term-missing --cov-report=html

echo ""
echo "📊 Coverage report generated!"
echo "   - Terminal report shown above"
echo "   - HTML report: htmlcov/index.html"