import openai
import os

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

def get_openai_client():
    return openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_strategy(insights: str, critic_feedback: str, question: str) -> str:
    prompt = f"""
You are a business strategist. Based on the insights, critic feedback, and original question, provide actionable business recommendations.

Insights:
{insights}

Critic Feedback:
{critic_feedback}

Question: {question}

Provide strategic recommendations.
"""
    response = get_openai_client().chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content