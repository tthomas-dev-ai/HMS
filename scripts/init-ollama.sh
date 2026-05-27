#!/bin/bash
# Script to initialize Ollama with Llama 3.2 model
# Run this after docker-compose up -d

echo "🔄 Initializing Ollama with Llama 3.2 model..."
echo ""

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama service to be ready..."
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if docker exec hospital_ollama ollama list > /dev/null 2>&1; then
        echo "✅ Ollama service is ready!"
        break
    fi
    attempt=$((attempt + 1))
    echo "   Attempt $attempt/$max_attempts..."
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ Ollama service failed to start after $max_attempts attempts"
    exit 1
fi

echo ""
echo "📥 Pulling Llama 3.2 3B model (this may take 2-5 minutes)..."
docker exec hospital_ollama ollama pull llama3.2:3b

echo ""
echo "✅ Model initialization complete!"
echo ""
echo "📋 Available models:"
docker exec hospital_ollama ollama list

echo ""
echo "🎉 Ollama is ready to use!"
echo "   Test it: curl http://localhost:11434/api/tags"

# Made with Bob