"""
Evaluation system for AgentBase.
This script runs through dataset.csv and evaluates the agent's responses to each question.
"""
import csv
import json
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List

# Add agent_service to path for imports
agent_service_path = str(Path(__file__).parent.parent / "agent_service")
sys.path.insert(0, agent_service_path)

# Also add agent_service/src to path for imports
agent_service_src_path = str(Path(__file__).parent.parent / "agent_service" / "src")
sys.path.insert(0, agent_service_src_path)

# Now import after path setup
from main import run_agent


def save_results_to_file(results: Dict, output_path: str) -> None:
    """Save results to JSON file."""
    with open(output_path, 'w', encoding='utf-8') as file:
        json.dump(results, file, indent=2, ensure_ascii=False)


def extract_answer_and_reasoning(response) -> tuple[str, str]:
    """
    Extract answer and reasoning from agent response.
    Returns (reasoning, answer) tuple.
    """
    reasoning = "No reasoning provided"
    answer = "No answer provided"
    
    try:
        if hasattr(response, 'answer') and hasattr(response, 'reasoning'):
            return response.reasoning, response.answer
    except Exception as e:
        reasoning = f"Error parsing response: {str(e)}"
        answer = str(response)
    
    return reasoning, answer


def load_dataset(csv_path: str) -> List[Dict[str, str]]:
    """Load the evaluation dataset from CSV file."""
    questions = []
    
    with open(csv_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Skip empty rows
            if row['Question'].strip():
                questions.append({
                    'category': row['Category'],
                    'difficulty': row['Difficulty'],
                    'question': row['Question']
                })
    
    return questions


def evaluate_agent(questions: List[Dict[str, str]], output_path: str) -> None:
    """Evaluate the agent on all questions and save responses."""
    print("=" * 60)
    print("AGENT EVALUATION SYSTEM")
    print("=" * 60)
    
    results = {
        "metadata": {
            "evaluation_date": datetime.now().isoformat(),
            "total_questions": len(questions),
            "agent_config": "OlistDataAnalyst + GeneralAssistant team"
        },
        "results": []
    }
    
    
    print(f"Starting evaluation of {len(questions)} questions...\n")
    
    for i, question_data in enumerate(questions, 1):
        start_time = time.time()
        try:
            response = run_agent(question_data['question'])
            
            # Extract reasoning and answer using the new parsing function
            reasoning, answer = extract_answer_and_reasoning(response.content)
            
            # TODO: Implement an evaluation Agent that check the answer and reasoning
            # To be able to determinate if the answer is correct and the reasoning is correct


            end_time = time.time()
            response_time = end_time - start_time
            
            result = {
                "question_id": i,
                "category": question_data['category'],
                "difficulty": question_data['difficulty'],
                "question": question_data['question'],
                "reasoning": reasoning,
                "answer": answer,
                "response_time_seconds": round(response_time, 2),
                "status": "success"
            }
            
        except Exception as e:
            print(f"ERROR: {str(e)}")
            result = {
                "question_id": i,
                "category": question_data['category'],
                "difficulty": question_data['difficulty'],
                "question": question_data['question'],
                "reasoning": f"Error occurred: {str(e)}",
                "answer": "Unable to generate answer due to error",
                "error": str(e),
                "response_time_seconds": None,
                "status": "error"
            }
        
        results["results"].append(result)
        
        # Save results after each question
        save_results_to_file(results, output_path)
        print(f"✓ Saved result to {output_path}")
        print("-" * 40)
        
        time.sleep(1)
        
def main():
    """Main function to run the evaluation."""
    # Define paths
    current_dir = Path(__file__).parent
    dataset_path = current_dir / "dataset.csv"
    output_path = current_dir / "answers.json"
    
    # Check if dataset exists
    if not dataset_path.exists():
        print(f"Error: Dataset file not found at {dataset_path}")
        return
    
    try:
        # Load questions from dataset
        questions = load_dataset(str(dataset_path))
        
        if not questions:
            print("No questions found in dataset!")
            return
        
        # Run evaluation
        evaluate_agent(questions, str(output_path))
        
    except Exception as e:
        print(f"Error during evaluation: {str(e)}")
        return


if __name__ == "__main__":
    main()
