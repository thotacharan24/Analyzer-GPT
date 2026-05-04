import openai
import os

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def get_openai_client():
    return openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def challenge_insights(insights: str, data_summary: str) -> str:
    prompt = f"""
You are a critical reviewer. Given the insights and data summary, identify potential flaws, biases, or missing considerations.

Insights:
{insights}

Data Summary:
{data_summary}

Provide constructive criticism and suggest improvements.
"""
    response = get_openai_client().chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content