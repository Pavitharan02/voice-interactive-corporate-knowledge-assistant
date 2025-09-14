#!/usr/bin/env python3
"""
Simple Ollama Test - Just 15 lines!
Prerequisites: 
1. Install Ollama from https://ollama.ai/
2. Run: ollama pull llama3.2:3b
3. pip install ollama
"""

import ollama

def test_ollama():
    client = ollama.Client()
    
    response = client.chat(
        model='deepseek-r1:8b',
        messages=[{'role': 'user', 'content': 'What is AI in 20 words?'}]
    )
    
    print("Response:", response['message']['content'])

if __name__ == "__main__":
    test_ollama()
