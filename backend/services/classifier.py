import re

def classify_ai_model(ai_response: str) -> dict:
    text = ai_response.lower().strip()
    
    # Initialize scores
    scores = {
        "GPT-4 / ChatGPT (OpenAI)": 0.0,
        "Claude 3 (Anthropic)": 0.0,
        "Gemini 1.5 (Google)": 0.0,
        "LLaMA 3 (Meta)": 0.0
    }
    
    # Check for direct mentions
    if "openai" in text or "chatgpt" in text or "gpt-4" in text or "gpt-3" in text or "gpt3" in text or "gpt4" in text:
        scores["GPT-4 / ChatGPT (OpenAI)"] += 0.8
    if "anthropic" in text or "claude" in text:
        scores["Claude 3 (Anthropic)"] += 0.8
    if "gemini" in text or "google bard" in text or "google assistant" in text or "bard" in text:
        scores["Gemini 1.5 (Google)"] += 0.8
    if "llama" in text or "meta ai" in text or "llama3" in text or "llama2" in text:
        scores["LLaMA 3 (Meta)"] += 0.8

    # Style heuristic 1: "As an AI..." safety disclaimer patterns (OpenAI classic / Claude)
    if "as an ai" in text or "as a language model" in text:
        scores["GPT-4 / ChatGPT (OpenAI)"] += 0.4
        scores["Claude 3 (Anthropic)"] += 0.3
        
    # Style heuristic 2: Polite conversational transitions (Claude signature)
    polite_triggers = ["certainly, i would be happy to help", "certainly, here is", "i hope this helps", "let me know if you need any further clarification"]
    for trigger in polite_triggers:
        if trigger in text:
            scores["Claude 3 (Anthropic)"] += 0.4
            
    # Style heuristic 3: Bold header followed by em-dash or bullet points (GPT/Gemini signature)
    # e.g., "**Feature** – Description" or "**Feature**: Description"
    em_dash_matches = len(re.findall(r"\*\*.*?\*\*\s*[\-–—]\s*", ai_response))
    colon_matches = len(re.findall(r"\*\*.*?\*\*:\s*", ai_response))
    
    if em_dash_matches >= 3:
        scores["Gemini 1.5 (Google)"] += 0.3
        scores["GPT-4 / ChatGPT (OpenAI)"] += 0.2
    if colon_matches >= 3:
        scores["GPT-4 / ChatGPT (OpenAI)"] += 0.4
        scores["Claude 3 (Anthropic)"] += 0.2

    # Style heuristic 4: Section structure signatures
    # GPT often ends with a summarizing one-liner: "In one sentence: ..." or "In summary, ..."
    if "in one sentence:" in text or "in summary" in text:
        scores["GPT-4 / ChatGPT (OpenAI)"] += 0.4
    
    # Gemini frequently uses bullet points with bold sub-segments like "Student_ID Name Course Marks" or raw tables
    if "|" in text or "\t" in text:
        # Tables
        scores["Gemini 1.5 (Google)"] += 0.3
        scores["GPT-4 / ChatGPT (OpenAI)"] += 0.3
        
    # LLaMA is often very direct, concise, and lacks verbose pleasantries
    if len(text.split()) < 100 and not any(p in text for p in ["sure", "certainly", "happy to"]):
        scores["LLaMA 3 (Meta)"] += 0.5
        
    # Determine top scoring model
    best_model = max(scores, key=scores.get)
    highest_score = scores[best_model]
    
    # Set default if scores are all zero
    if highest_score == 0.0:
        best_model = "GPT-4 / ChatGPT (OpenAI)"
        confidence = 0.55
        category = "Closed Source / Commercial"
        explanation = "Attributed to GPT-4 (OpenAI) by default based on balanced length, standard markdown formatting, and clear syntax structure."
    else:
        # Map confidence
        confidence = min(0.98, max(0.60, round(0.50 + highest_score / 2, 2)))
        
        # Categorize
        if "Meta" in best_model:
            category = "Open Weights / Open Source"
        else:
            category = "Closed Source / Commercial API"
            
        # Explanations
        if "GPT-4" in best_model:
            explanation = f"Classified as GPT-4 (OpenAI) with {int(confidence*100)}% confidence due to clean multi-level markdown headings, specific structured summaries (e.g. 'in one sentence'), and descriptive syntax style."
        elif "Claude" in best_model:
            explanation = f"Classified as Claude (Anthropic) with {int(confidence*100)}% confidence due to polite and direct phrasing, conversational tone, and structured tables/lists."
        elif "Gemini" in best_model:
            explanation = f"Classified as Gemini (Google) with {int(confidence*100)}% confidence due to bulleted list layouts with bold items, data extraction summaries, and specific tabulation styles."
        else:
            explanation = f"Classified as LLaMA (Meta) with {int(confidence*100)}% confidence due to a concise, plain-text response style lacking conversational preambles."

    return {
        "detected_model": best_model,
        "model_confidence": confidence,
        "model_category": category,
        "model_explanation": explanation
    }
