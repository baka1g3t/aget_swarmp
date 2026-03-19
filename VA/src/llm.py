from crewai import LLM

def get_google_llm(api_key: str, model: str = "gemini-1.5-flash"):
    return LLM(
        model=f"google/{model}",
        api_key=api_key
    )