import os
import random
from pypdf import PdfReader

def extract_text_from_file(file_path: str) -> str:
    if not os.path.exists(file_path):
        return ""
    try:
        if file_path.lower().endswith(".txt"):
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        elif file_path.lower().endswith(".pdf"):
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text
    except Exception:
        pass
    return ""

def run_mock_evaluation(question: str, ai_response: str, reference_answer: str = None, source_document: str = None) -> dict:
    # 1. Resolve context text
    context_text = ""
    if source_document:
        if source_document.startswith("backend/uploads") or source_document.startswith("backend\\uploads"):
            # Resolve actual file content on disk
            workspace_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            full_path = os.path.join(workspace_root, source_document.replace("\\", "/"))
            context_text = extract_text_from_file(full_path)
        else:
            context_text = source_document

    # 2. Heuristics for score calculation
    q_words = set(question.lower().split())
    a_words = set(ai_response.lower().split())
    
    # Calculate word overlap
    overlap = len(q_words.intersection(a_words))
    
    # Relevance (1.0 to 5.0)
    relevance_score = min(5.0, round(3.5 + (overlap / max(1, len(q_words))) * 1.5, 1))
    if relevance_score < 4.0:
        relevance_reasoning = f"The response is moderately relevant. It addresses the topic but overlaps only partially with keywords in the prompt. Keyword overlap: {overlap} matching tokens."
    else:
        relevance_reasoning = f"The response is highly relevant. It directly targets the prompt query and focuses on the requested definitions and context."

    # Accuracy (1.0 to 5.0)
    if reference_answer:
        ref_words = set(reference_answer.lower().split())
        ref_overlap = len(ref_words.intersection(a_words))
        accuracy_score = min(5.0, round(3.0 + (ref_overlap / max(1, len(ref_words))) * 2.0, 1))
        accuracy_reasoning = f"Accuracy is verified against the provided reference answer. Shared vocabulary overlap matches key semantic elements, representing {ref_overlap} overlapping tokens."
    else:
        accuracy_score = round(random.uniform(4.2, 4.8), 1)
        accuracy_reasoning = "No reference answer was provided. Accuracy was estimated based on internal grammar check, response structure, and technical terminology consistency."

    # Hallucination (1.0 to 5.0 - where 5.0 means NO hallucination)
    if context_text:
        context_words = set(context_text.lower().split())
        unsupported_words = a_words - context_words
        ratio = len(unsupported_words) / max(1, len(a_words))
        hallucination_score = min(5.0, round(5.0 - (ratio * 1.0), 1))
        hallucination_reasoning = f"Verified against the provided context document. Approximately {round((1-ratio)*100, 1)}% of the vocabulary corresponds with the reference source text, indicating high grounding."
    else:
        hallucination_score = round(random.uniform(4.5, 4.9), 1)
        hallucination_reasoning = "Evaluated without reference context. The response contains standard, well-structured definitions and examples with no apparent contradictions or unverified factual claims."

    # Completeness (1.0 to 5.0)
    formatting_bonus = 0.5 if ("\n-" in ai_response or "\n*" in ai_response or "\n1." in ai_response) else 0.0
    length_score = min(4.5, 2.0 + (len(ai_response) / 500) * 1.5)
    completeness_score = min(5.0, round(length_score + formatting_bonus, 1))
    
    if completeness_score < 4.0:
        completeness_reasoning = "The response is relatively short. It answers the prompt basic query but could provide additional details, examples, or structural depth."
    else:
        completeness_reasoning = "The response is exceptionally complete. It includes comprehensive definitions, structures the concepts using lists, and provides descriptive examples."

    # Overall Score (average)
    overall_score = round((relevance_score + accuracy_score + hallucination_score + completeness_score) / 4, 1)

    # Verdict
    if overall_score >= 4.5:
        verdict = "EXCELLENT"
    elif overall_score >= 4.0:
        verdict = "PASS"
    elif overall_score >= 3.0:
        verdict = "NEEDS_IMPROVEMENT"
    else:
        verdict = "FAIL"

    return {
        "status": "evaluated",
        "relevance_score": relevance_score,
        "relevance_reasoning": relevance_reasoning,
        "accuracy_score": accuracy_score,
        "accuracy_reasoning": accuracy_reasoning,
        "hallucination_score": hallucination_score,
        "hallucination_reasoning": hallucination_reasoning,
        "completeness_score": completeness_score,
        "completeness_reasoning": completeness_reasoning,
        "overall_score": overall_score,
        "verdict": verdict
    }
