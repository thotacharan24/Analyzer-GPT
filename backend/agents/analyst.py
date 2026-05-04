import openai
import os

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def get_openai_client():
    return openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_insights(question: str, data_summary: str, simulation_note: str | None = None) -> str:
    simulation_text = f"\nSimulation note: {simulation_note}\n" if simulation_note else ""
    prompt = f"""
You are a senior data analyst.

Dataset:
{data_summary}

Question:
{question}
{simulation_text}
Give:
1. Insight
2. Reason
3. Business recommendation
"""
    response = get_openai_client().chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content