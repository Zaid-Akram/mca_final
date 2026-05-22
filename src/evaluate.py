import os
from typing_extensions import Annotated, TypedDict
from dotenv import load_dotenv
from langsmith import Client, traceable
from langchain_google_genai import ChatGoogleGenerativeAI
try:
    from src.rag_backend import get_rag_response_with_details
except ModuleNotFoundError:
    from rag_backend import get_rag_response_with_details

load_dotenv()

# 1. Initialize LangSmith Client
client = Client()
dataset_name = "AMU Admission RAG Evaluation"

# 2. Define Golden Dataset (Questions & Correct Answers for Evaluation)
examples = [
    {
        "inputs": {"question": "What is the qualifying examination for MCA?"},
        "outputs": {"answer": "BCA/Bachelor Degree in CSE OR B.Sc./B.Com./B.A. with Mathematics at 10+2 level or at Graduation level with at least 50% marks."},
    },
    {
        "inputs": {"question": "What is the age limit for B.Sc. (Hons.) admissions?"},
        "outputs": {"answer": "Not more than 24 years as on 01st July in the year of admission."},
    },
    {
        "inputs": {"question": "Is there a PhD in Computer Science at AMU?"},
        "outputs": {"answer": "Yes, AMU offers a Doctor of Philosophy (Ph.D.) in Computer Science under the Faculty of Science."},
    },
    {
        "inputs": {"question": "What are the components of the PhD selection process?"},
        "outputs": {"answer": "The selection process usually involves a Departmental Test followed by an interview for shortlisted candidates."},
    }
]

def prepare_dataset():
    """Create the dataset in LangSmith if it doesn't exist"""
    try:
        if not any(d.name == dataset_name for d in client.list_datasets()):
            dataset = client.create_dataset(dataset_name=dataset_name)
            client.create_examples(dataset_id=dataset.id, examples=examples)
            print(f"Created dataset: {dataset_name}")
        else:
            print(f"ℹ Dataset {dataset_name} already exists.")
    except Exception as e:
        print(f" Error creating dataset: {e}")

from pydantic import BaseModel, Field

# 3. Define Evaluation Schemas (Pydantic Models work better with Gemini)
class CorrectnessGrade(BaseModel):
    explanation: str = Field(description="Explain your reasoning for the score")
    correct: bool = Field(description="True if the answer is correct, False otherwise.")

class RelevanceGrade(BaseModel):
    explanation: str = Field(description="Explain your reasoning for the score")
    relevant: bool = Field(description="True if the answer addresses the question")

class GroundedGrade(BaseModel):
    explanation: str = Field(description="Explain your reasoning for the score")
    grounded: bool = Field(description="True if the answer is based only on the facts")

from langsmith.evaluation import evaluate

# 4. Initialize Grader LLMs (Using LITE models to avoid quota limits)
try:
    grader_llm = ChatGoogleGenerativeAI(model="gemini-flash-lite-latest", temperature=0)
    grader_llm.invoke("test")
    print("✅ Evaluator LLM connected (gemini-flash-lite-latest).")
except Exception:
    grader_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)
    grader_llm.invoke("test")
    print("✅ Evaluator LLM connected (gemini-2.0-flash).")

correctness_grader = grader_llm.with_structured_output(CorrectnessGrade)
relevance_grader = grader_llm.with_structured_output(RelevanceGrade)
grounded_grader = grader_llm.with_structured_output(GroundedGrade)

# 5. Define Evaluator Functions
def evaluate_correctness(run, example) -> dict:
    prompt = f"QUESTION: {example.inputs['question']}\nGROUND TRUTH: {example.outputs['answer']}\nSTUDENT ANSWER: {run.outputs['answer']}"
    grade = correctness_grader.invoke([{"role": "system", "content": "Grade accuracy relative to ground truth."}, {"role": "user", "content": prompt}])
    return {
        "key": "answer_correctness", 
        "score": 1.0 if grade.correct else 0.0,
        "comment": grade.explanation
    }

def evaluate_relevance(run, example) -> dict:
    prompt = f"QUESTION: {example.inputs['question']}\nANSWER: {run.outputs['answer']}"
    grade = relevance_grader.invoke([{"role": "system", "content": "Grade if the answer addresses the question."}, {"role": "user", "content": prompt}])
    return {
        "key": "answer_relevance", 
        "score": 1.0 if grade.relevant else 0.0,
        "comment": grade.explanation
    }

def evaluate_groundedness(run, example) -> dict:
    doc_string = "\n\n".join(doc.page_content for doc in run.outputs["documents"])
    prompt = f"FACTS: {doc_string}\nANSWER: {run.outputs['answer']}"
    grade = grounded_grader.invoke([{"role": "system", "content": "Check for hallucinations. Answer must only use FACTS."}, {"role": "user", "content": prompt}])
    return {
        "key": "answer_groundedness", 
        "score": 1.0 if grade.grounded else 0.0,
        "comment": grade.explanation
    }

# 6. Target Function for Evaluation
def target_rag_bot(inputs: dict) -> dict:
    # Ensure this returns BOTH 'answer' and 'documents'
    res = get_rag_response_with_details(inputs["question"])
    return res

# 7. Run the Evaluation
def run_evaluation():
    print("🚀 Starting Modern RAG Evaluation...")
    prepare_dataset()
    
    results = evaluate(
        target_rag_bot,
        data=dataset_name,
        evaluators=[evaluate_correctness, evaluate_relevance, evaluate_groundedness],
        experiment_prefix="amu-rag-final-test",
        metadata={
            "version": "1.2", 
            "engine": "Llama-3.1-8B",
            "retriever_k": 5,
            "embedding_model": "BAAI/bge-small-en-v1.5",
            "grader": grader_llm.model
        }
    )
    print("🎉 Evaluation Complete! View results in your LangSmith Dashboard.")
    return results

if __name__ == "__main__":
    run_evaluation()
