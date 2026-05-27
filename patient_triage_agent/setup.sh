#!/bin/bash
# Setup script for Patient Triage Agent

echo "=========================================="
echo "Patient Triage Agent Setup"
echo "=========================================="

# Step 1: Start Ollama
echo ""
echo "Step 1: Starting Ollama service..."
docker-compose up -d ollama

# Wait for Ollama to be ready
echo "Waiting for Ollama to start (30 seconds)..."
sleep 30

# Step 2: Pull the model
echo ""
echo "Step 2: Pulling Llama 3.2 3B model (this may take 5-10 minutes)..."
docker-compose exec ollama ollama pull llama3.2:3b

# Step 3: Verify model
echo ""
echo "Step 3: Verifying model installation..."
docker-compose exec ollama ollama list

# Step 4: Start triage agent
echo ""
echo "Step 4: Starting triage agent..."
docker-compose up -d triage-agent

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To run tests:"
echo "  docker-compose exec triage-agent python test_cases.py"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""

# Made with Bob
