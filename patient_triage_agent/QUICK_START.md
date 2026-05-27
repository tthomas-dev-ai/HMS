# Quick Start Guide - Patient Triage AI Agent

## 🚀 Get Started in 3 Steps

### Step 1: Start Ollama Service
```bash
cd patient_triage_agent

# Start only Ollama first
docker-compose up -d ollama

# Wait 30 seconds for Ollama to initialize
```

### Step 2: Pull the Llama Model
```bash
# Pull the Llama 3.2 3B model (takes 5-10 minutes first time)
docker-compose exec ollama ollama pull llama3.2:3b

# Verify model is installed
docker-compose exec ollama ollama list
```

### Step 3: Start Triage Agent and Run Tests
```bash
# Start the triage agent
docker-compose up -d triage-agent

# Run the test suite
docker-compose exec triage-agent python test_cases.py
```

## 🪟 Windows Users - Automated Setup

Simply run the setup script:
```cmd
setup.bat
```

This will automatically:
1. Start Ollama
2. Download the model
3. Start the triage agent
4. Verify everything is working

## 📝 Example Test Prompts

### Severe Cases (Should return SEVERE)

```bash
# Test 1: Heart Attack
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('65yo male with crushing chest pain radiating to left arm, BP 90/60, HR 110, sweating profusely')
print(f'Result: {result[\"severity\"]}')
print(f'Response: {result[\"raw_response\"]}')
"

# Test 2: Respiratory Distress
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Patient with SOB, O2 sat 82%, RR 35, using accessory muscles, cyanotic')
print(f'Result: {result[\"severity\"]}')
"

# Test 3: Stroke
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Sudden facial drooping right side, unable to lift right arm, slurred speech')
print(f'Result: {result[\"severity\"]}')
"

# Test 4: Severe Bleeding
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Trauma patient, active bleeding from leg, BP 80/50, HR 135, altered mental status')
print(f'Result: {result[\"severity\"]}')
"

# Test 5: Anaphylaxis
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Patient with facial swelling, difficulty breathing, hives, throat feels tight after eating peanuts')
print(f'Result: {result[\"severity\"]}')
"
```

### Normal Cases (Should return NORMAL)

```bash
# Test 6: Routine Checkup
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Annual physical exam, patient feeling well. BP 118/76, HR 68, RR 14, Temp 98.4F')
print(f'Result: {result[\"severity\"]}')
"

# Test 7: Minor Injury
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Small cut on finger while cooking, bleeding controlled with pressure')
print(f'Result: {result[\"severity\"]}')
"

# Test 8: Common Cold
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Patient has runny nose, mild sore throat for 2 days, no fever, vitals stable')
print(f'Result: {result[\"severity\"]}')
"

# Test 9: Mild Headache
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Tension headache, pain 3/10, no visual changes, vitals WNL')
print(f'Result: {result[\"severity\"]}')
"

# Test 10: Follow-up Visit
docker-compose exec triage-agent python -c "
from agent import PatientTriageAgent
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
result = agent.analyze_patient('Post-op follow-up day 7, wound healing well, no infection, pain controlled')
print(f'Result: {result[\"severity\"]}')
"
```

## 🧪 Interactive Testing

Enter interactive mode to test your own prompts:

```bash
docker-compose exec -it triage-agent python -c "
from agent import PatientTriageAgent
from test_cases import run_interactive_mode
agent = PatientTriageAgent(llm_endpoint='http://ollama:11434')
run_interactive_mode(agent)
"
```

Then enter patient information like:
- `Patient with chest pain, BP 90/60, sweating`
- `Routine checkup, all vitals normal`
- `SOB, O2 sat 85%, respiratory distress`

Type `quit` to exit.

## 📊 Run Full Test Suite

```bash
docker-compose exec triage-agent python test_cases.py
```

This runs 25+ test cases and shows accuracy metrics.

## 🛑 Stop the System

```bash
docker-compose down

# To also remove volumes (model data)
docker-compose down -v
```

## 🔧 Troubleshooting

### Ollama container fails to start?
```bash
# Remove healthcheck issues - already fixed in docker-compose.yml
# Just start Ollama alone first
docker-compose up -d ollama

# Wait 30 seconds, then check logs
docker-compose logs ollama
```

### Model not downloading?
```bash
# Check Ollama logs
docker-compose logs ollama

# Manually pull model
docker-compose exec ollama ollama pull llama3.2:3b

# If exec fails, Ollama isn't ready yet - wait longer
```

### Connection refused?
```bash
# Restart services
docker-compose restart ollama

# Wait 30 seconds, then check if Ollama is responding
curl http://localhost:11434/api/tags

# Or from Windows PowerShell:
Invoke-WebRequest -Uri http://localhost:11434/api/tags
```

### Out of memory?
- Increase Docker memory to 8GB minimum
- Use smaller model: `llama3.2:1b`

## 📚 Next Steps

- Read full [README.md](README.md) for detailed documentation
- Customize prompts in [agent.py](agent.py)
- Add your own test cases in [test_cases.py](test_cases.py)
- Integrate with HMS database

## 💡 Tips

1. **First run takes time**: Model download is ~2GB
2. **Use medical abbreviations**: SOB, CP, LOC, BP, HR, etc.
3. **Be specific**: Include vital signs for better accuracy
4. **Check logs**: `docker-compose logs -f` for debugging

---

**Ready to test?** Start with the example prompts above! 🎯