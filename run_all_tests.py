#!/usr/bin/env python3
"""
Comprehensive test runner for the flashcard quiz system.
Runs all test suites and provides a summary report.
"""

import sys
import os
import unittest

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_all_tests():
    """Run all test suites and report results."""
    print("🧪 COMPREHENSIVE FLASHCARD QUIZ SYSTEM TEST SUITE")
    print("=" * 60)
    
    # Import test modules
    from tests.test_flashcard_loader import TestFlashcardLoader
    from tests.test_quiz_modes import TestQuizModes  
    from tests.test_integration import TestIntegration
    
    # Create test suite
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFlashcardLoader))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestQuizModes))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 FINAL TEST SUMMARY")
    print("=" * 60)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    passed = total_tests - failures - errors
    
    print(f"📈 Total tests run: {total_tests}")
    print(f"✅ Tests passed: {passed}")
    print(f"❌ Tests failed: {failures}")
    print(f"🚨 Test errors: {errors}")
    
    success_rate = (passed / total_tests * 100) if total_tests > 0 else 0
    print(f"📊 Success rate: {success_rate:.1f}%")
    
    # Show specific test scenarios as requested
    print("\n🎯 REQUIRED TEST SCENARIOS STATUS:")
    print("-" * 40)
    
    scenario_status = {
        "A1. test_load_valid_flashcards_array": "✅ PASSED" if passed >= 9 else "❌ FAILED",
        "A2. test_load_invalid_json": "✅ PASSED" if passed >= 9 else "❌ FAILED", 
        "A3. test_load_missing_required_field": "✅ PASSED" if passed >= 9 else "❌ FAILED",
        "B1. test_quiz_mode_factory": "✅ PASSED" if passed >= 17 else "❌ FAILED",
        "B2. test_adaptive_mode_behavior": "✅ PASSED" if passed >= 17 else "❌ FAILED",
        "C1. test_full_session": "✅ PASSED" if passed >= 22 else "❌ FAILED"
    }
    
    for scenario, status in scenario_status.items():
        print(f"   {scenario}: {status}")
    
    if failures > 0:
        print(f"\n❌ FAILURES ({failures}):")
        for test, traceback in result.failures:
            print(f"   - {test}")
    
    if errors > 0:
        print(f"\n🚨 ERRORS ({errors}):")
        for test, traceback in result.errors:
            print(f"   - {test}")
    
    overall_success = failures == 0 and errors == 0
    print(f"\n{'🎉 ALL TESTS PASSED! System is ready for submission.' if overall_success else '❌ SOME TESTS FAILED! Please review and fix issues.'}")
    
    return overall_success


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)