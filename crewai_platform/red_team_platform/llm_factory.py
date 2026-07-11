"""
LLM Factory - LLaMA 3.3 70B FORCÉ en premier.
"""
import os
from crewai import LLM

FALLBACK_MODELS = [
    "groq/llama-3.3-70b-versatile", 
    "groq/qwen/qwen3-32b",           
]


def get_model_list() -> list:
    return FALLBACK_MODELS


def create_llm(model_index: int = 0, temperature: float = 0.1, max_completion_tokens: int = 4000) -> LLM:
    models = get_model_list()
    model = models[model_index % len(models)]
    
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY manquante")
    
    print(f"🤖 LLM: {model} (index={model_index})")
    
    kwargs = {
        "model": model,
        "api_key": api_key,
        "temperature": temperature,
        "max_completion_tokens": max_completion_tokens,
    }
    
    if "qwen" in model.lower():
        kwargs["reasoning_format"] = "hidden"
    
    return LLM(**kwargs)


def model_count() -> int:
    return len(get_model_list())