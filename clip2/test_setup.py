#!/usr/bin/env python3
"""
Test setup script - verify environment and dependencies
Run with: python test_setup.py
"""

import os
import sys
import json

def test_imports():
    """Test all required imports"""
    print("🔍 Testing imports...")
    
    try:
        from utils import load_env, read_jsonl, write_jsonl, write_junit, verify_signature
        print("✅ utils.py imports successful")
    except ImportError as e:
        print(f"❌ utils.py import failed: {e}")
        return False
    
    try:
        from openai import OpenAI
        print("✅ OpenAI import successful")
    except ImportError as e:
        print(f"❌ OpenAI import failed: {e}")
        return False
    
    try:
        from fastapi import FastAPI
        print("✅ FastAPI import successful")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        from junitparser import TestSuite, TestCase, Failure
        print("✅ junitparser import successful")
    except ImportError as e:
        print(f"❌ junitparser import failed: {e}")
        return False
    
    return True

def test_files():
    """Test required files exist"""
    print("\n📁 Testing required files...")
    
    required_files = ['utils.py', 'main.py', 'cases.jsonl', 'requirements.txt']
    
    for file in required_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"✅ {file} ({size} bytes)")
        else:
            print(f"❌ {file} (missing)")
            return False
    
    return True

def test_cases():
    """Test cases.jsonl is valid"""
    print("\n📋 Testing cases.jsonl...")
    
    try:
        from utils import read_jsonl
        cases = read_jsonl("cases.jsonl")
        print(f"✅ Loaded {len(cases)} test cases")
        
        # Check structure
        required_fields = ['id', 'input', 'reference', 'rubric']
        for i, case in enumerate(cases):
            for field in required_fields:
                if field not in case:
                    print(f"❌ Case {i} missing field: {field}")
                    return False
        
        print("✅ All cases have required fields")
        return True
        
    except Exception as e:
        print(f"❌ Error reading cases: {e}")
        return False

def test_env():
    """Test environment setup"""
    print("\n🔧 Testing environment...")
    
    # Test .env loading
    try:
        from utils import load_env
        load_env()
        print("✅ Environment loaded")
    except Exception as e:
        print(f"❌ Environment loading failed: {e}")
        return False
    
    # Check for API key
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key and api_key != 'your_openai_api_key_here':
        print("✅ OpenAI API key found")
    else:
        print("⚠️  OpenAI API key not set (will need to set in .env)")
    
    # Check for webhook secret
    webhook_secret = os.getenv('WEBHOOK_SECRET')
    if webhook_secret and webhook_secret != 'your_webhook_secret_here':
        print("✅ Webhook secret found")
    else:
        print("⚠️  Webhook secret not set (will need to set in .env)")
    
    return True

def test_utils():
    """Test utility functions"""
    print("\n🛠️  Testing utility functions...")
    
    try:
        from utils import write_jsonl, read_jsonl, write_junit
        
        # Test JSONL functions
        test_data = [{'id': 'test1', 'value': 42}]
        write_jsonl(test_data, 'test_output.jsonl')
        loaded_data = read_jsonl('test_output.jsonl')
        
        if loaded_data == test_data:
            print("✅ JSONL read/write working")
        else:
            print("❌ JSONL read/write failed")
            return False
        
        # Test JUnit function
        test_results = [
            {'id': 'test1', 'name': 'Test 1', 'score': 0.9, 'threshold': 0.8, 'passed': True},
            {'id': 'test2', 'name': 'Test 2', 'score': 0.6, 'threshold': 0.8, 'passed': False}
        ]
        write_junit(test_results, 'test_junit.xml')
        
        if os.path.exists('test_junit.xml'):
            print("✅ JUnit writing working")
        else:
            print("❌ JUnit writing failed")
            return False
        
        # Cleanup test files
        os.remove('test_output.jsonl')
        os.remove('test_junit.xml')
        
        return True
        
    except Exception as e:
        print(f"❌ Utility function test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Evaluation System Setup Test")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Files", test_files),
        ("Cases", test_cases),
        ("Environment", test_env),
        ("Utilities", test_utils)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Set your OpenAI API key in .env file")
        print("2. Set your webhook secret in .env file")
        print("3. Run: python main.py evals")
        print("4. Or run the full demo: python demo.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 