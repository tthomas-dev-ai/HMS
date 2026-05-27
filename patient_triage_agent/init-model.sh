#!/bin/bash
# Script to initialize Ollama with Llama model

echo "Waiting for Ollama service to be ready..."
sleep 10

echo "Pulling Llama 3.2 3B model..."
ollama pull llama3.2:3b

echo "Model initialization complete!"
echo "Available models:"
ollama list

# Made with Bob
