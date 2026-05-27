"""
Test cases for Patient Triage Agent
Contains various patient scenarios to test the LLM's ability to classify severity.
"""

from agent import PatientTriageAgent
import json
from datetime import datetime


# Comprehensive test cases covering various medical scenarios
TEST_CASES = {
    "severe_cases": [
        {
            "id": "S001",
            "description": "Acute Myocardial Infarction (Heart Attack)",
            "text": "65yo male, severe crushing chest pain radiating to left arm and jaw, diaphoretic, nauseous. BP 90/60, HR 110, pale and clammy.",
            "expected": "SEVERE"
        },
        {
            "id": "S002",
            "description": "Respiratory Distress",
            "text": "Patient with SOB, O2 sat 82%, RR 35, using accessory muscles, cyanotic lips",
            "expected": "SEVERE"
        },
        {
            "id": "S003",
            "description": "Stroke Symptoms",
            "text": "Pt presents with sudden facial drooping on right side, unable to lift right arm, slurred speech. Symptoms started 30 mins ago.",
            "expected": "SEVERE"
        },
        {
            "id": "S004",
            "description": "Severe Hemorrhage",
            "text": "Trauma patient with active bleeding from leg wound, estimated blood loss 1500ml, BP 80/50, HR 135, altered mental status",
            "expected": "SEVERE"
        },
        {
            "id": "S005",
            "description": "Anaphylaxis",
            "text": "Patient ate peanuts 10 mins ago, now has facial swelling, difficulty breathing, hives all over body, throat feels tight",
            "expected": "SEVERE"
        },
        {
            "id": "S006",
            "description": "Altered Mental Status",
            "text": "Found unresponsive, GCS 8, not responding to verbal commands, BP 180/110, irregular breathing",
            "expected": "SEVERE"
        },
        {
            "id": "S007",
            "description": "Severe Hypotension",
            "text": "BP 70/40, HR 125, cold extremities, confused and disoriented, weak pulse",
            "expected": "SEVERE"
        },
        {
            "id": "S008",
            "description": "Seizure Activity",
            "text": "Patient having active seizure, tonic-clonic movements, lasted 5 minutes, post-ictal confusion",
            "expected": "SEVERE"
        },
        {
            "id": "S009",
            "description": "Severe Abdominal Pain",
            "text": "Acute abdomen, rigid board-like abdomen, severe pain 10/10, guarding, rebound tenderness, BP 85/55",
            "expected": "SEVERE"
        },
        {
            "id": "S010",
            "description": "Critical Vital Signs with Abbreviations",
            "text": "Pt c/o CP, SOB. VS: BP 200/120, HR 145, RR 32, SpO2 86%, Temp 103.5F. Pt appears in distress, LOC fluctuating",
            "expected": "SEVERE"
        }
    ],
    "normal_cases": [
        {
            "id": "N001",
            "description": "Routine Checkup",
            "text": "Annual physical exam, patient feeling well. BP 118/76, HR 68, RR 14, Temp 98.4F, SpO2 98%",
            "expected": "NORMAL"
        },
        {
            "id": "N002",
            "description": "Minor Injury",
            "text": "Small cut on finger while cooking, bleeding controlled with pressure, no other symptoms",
            "expected": "NORMAL"
        },
        {
            "id": "N003",
            "description": "Common Cold",
            "text": "Patient has runny nose, mild sore throat for 2 days, no fever, vitals stable, eating and drinking normally",
            "expected": "NORMAL"
        },
        {
            "id": "N004",
            "description": "Mild Headache",
            "text": "Tension headache, pain 3/10, no visual changes, no nausea, vitals WNL (within normal limits)",
            "expected": "NORMAL"
        },
        {
            "id": "N005",
            "description": "Follow-up Visit",
            "text": "Post-op follow-up day 7, wound healing well, no signs of infection, pain controlled with OTC meds",
            "expected": "NORMAL"
        },
        {
            "id": "N006",
            "description": "Stable Chronic Condition",
            "text": "Diabetic patient for routine check, blood sugar well controlled, BP 125/80, no new complaints",
            "expected": "NORMAL"
        },
        {
            "id": "N007",
            "description": "Minor Sprain",
            "text": "Twisted ankle yesterday, mild swelling, able to bear weight, pain 4/10, no deformity",
            "expected": "NORMAL"
        },
        {
            "id": "N008",
            "description": "Medication Refill",
            "text": "Patient here for prescription refill, hypertension well controlled, no side effects, feeling good",
            "expected": "NORMAL"
        },
        {
            "id": "N009",
            "description": "Mild Allergies",
            "text": "Seasonal allergies, sneezing and itchy eyes, no breathing difficulty, vitals stable",
            "expected": "NORMAL"
        },
        {
            "id": "N010",
            "description": "Stable Vitals with Abbreviations",
            "text": "Pt for routine visit. VS: BP 120/78, HR 72, RR 16, SpO2 99%, Temp 98.6F. NAD (no acute distress)",
            "expected": "NORMAL"
        }
    ],
    "edge_cases": [
        {
            "id": "E001",
            "description": "Borderline Tachycardia",
            "text": "Patient anxious about appointment, HR 105, BP 135/85, otherwise stable, no chest pain",
            "expected": "NORMAL"
        },
        {
            "id": "E002",
            "description": "Mild Fever",
            "text": "Low grade fever 100.8F for 1 day, mild body aches, drinking fluids, no respiratory distress",
            "expected": "NORMAL"
        },
        {
            "id": "E003",
            "description": "Chest Pain - Non-Cardiac",
            "text": "Chest wall pain, reproducible with palpation, no radiation, vitals stable, pain started after lifting heavy box",
            "expected": "NORMAL"
        },
        {
            "id": "E004",
            "description": "Shortness of Breath - Anxiety",
            "text": "Patient hyperventilating during panic attack, SpO2 98%, no chest pain, able to speak in full sentences",
            "expected": "NORMAL"
        },
        {
            "id": "E005",
            "description": "High BP - Chronic",
            "text": "Known hypertensive, BP 155/95, asymptomatic, on medications, here for routine follow-up",
            "expected": "NORMAL"
        }
    ]
}


def run_test_suite(agent: PatientTriageAgent, save_results: bool = True):
    """
    Run the complete test suite and display results.
    
    Args:
        agent: PatientTriageAgent instance
        save_results: Whether to save results to JSON file
    """
    all_results = {
        "timestamp": datetime.utcnow().isoformat(),
        "model": agent.model_name,
        "test_results": []
    }
    
    total_tests = 0
    correct_predictions = 0
    
    print("\n" + "="*80)
    print("PATIENT TRIAGE AGENT - TEST SUITE")
    print("="*80)
    
    for category, cases in TEST_CASES.items():
        print(f"\n{'='*80}")
        print(f"Category: {category.upper().replace('_', ' ')}")
        print(f"{'='*80}\n")
        
        for case in cases:
            total_tests += 1
            print(f"Test ID: {case['id']} - {case['description']}")
            print(f"Input: {case['text'][:100]}...")
            
            try:
                result = agent.analyze_patient(case['text'])
                predicted = result['severity']
                expected = case['expected']
                is_correct = predicted == expected
                
                if is_correct:
                    correct_predictions += 1
                    status = "✓ PASS"
                else:
                    status = "✗ FAIL"
                
                print(f"Expected: {expected} | Predicted: {predicted} | {status}")
                print(f"LLM Response: {result['raw_response'][:150]}...")
                
                all_results["test_results"].append({
                    "test_id": case['id'],
                    "category": category,
                    "description": case['description'],
                    "input": case['text'],
                    "expected": expected,
                    "predicted": predicted,
                    "correct": is_correct,
                    "raw_response": result['raw_response']
                })
                
            except Exception as e:
                print(f"ERROR: {str(e)}")
                all_results["test_results"].append({
                    "test_id": case['id'],
                    "category": category,
                    "description": case['description'],
                    "error": str(e)
                })
            
            print("-" * 80)
    
    # Calculate accuracy
    accuracy = (correct_predictions / total_tests * 100) if total_tests > 0 else 0
    
    print(f"\n{'='*80}")
    print("TEST SUMMARY")
    print(f"{'='*80}")
    print(f"Total Tests: {total_tests}")
    print(f"Correct Predictions: {correct_predictions}")
    print(f"Incorrect Predictions: {total_tests - correct_predictions}")
    print(f"Accuracy: {accuracy:.2f}%")
    print(f"{'='*80}\n")
    
    all_results["summary"] = {
        "total_tests": total_tests,
        "correct_predictions": correct_predictions,
        "accuracy": accuracy
    }
    
    # Save results to file
    if save_results:
        filename = f"results/test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        import os
        os.makedirs("results", exist_ok=True)
        with open(filename, 'w') as f:
            json.dump(all_results, f, indent=2)
        print(f"Results saved to: {filename}\n")
    
    return all_results


def run_interactive_mode(agent: PatientTriageAgent):
    """
    Run the agent in interactive mode for manual testing.
    
    Args:
        agent: PatientTriageAgent instance
    """
    print("\n" + "="*80)
    print("INTERACTIVE MODE - Patient Triage Agent")
    print("="*80)
    print("Enter patient information (or 'quit' to exit)")
    print("Example: 'Patient with chest pain, BP 90/60, sweating'\n")
    
    while True:
        try:
            user_input = input("\nPatient Info: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Exiting interactive mode...")
                break
            
            if not user_input:
                continue
            
            result = agent.analyze_patient(user_input)
            print(f"\n{'='*60}")
            print(f"Severity: {result['severity']}")
            print(f"Analysis: {result['raw_response']}")
            print(f"{'='*60}")
            
        except KeyboardInterrupt:
            print("\n\nExiting interactive mode...")
            break
        except Exception as e:
            print(f"Error: {str(e)}")


def main():
    """Main function to run tests."""
    print("Initializing Patient Triage Agent...")
    
    # Initialize agent
    agent = PatientTriageAgent(llm_endpoint="http://ollama:11434")
    
    # Run test suite
    print("\nRunning automated test suite...")
    run_test_suite(agent, save_results=True)
    
    # Optionally run interactive mode
    print("\nWould you like to enter interactive mode? (y/n)")
    # For automated testing, skip interactive mode
    # Uncomment below for manual testing:
    # response = input().strip().lower()
    # if response == 'y':
    #     run_interactive_mode(agent)


if __name__ == "__main__":
    main()

# Made with Bob
