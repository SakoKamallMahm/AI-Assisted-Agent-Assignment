import json, os
from dotenv import load_dotenv
from groq import Groq

# AI integration
load_dotenv()
groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])

async def extract_intent(transcript: str) -> dict:
    prompt = f"""Extract a task from this voice command. Respond ONLY with valid JSON, no other text:
{{"agent_role": "inventory", "description": "short task description"}}

agent_role must be one of: Inventory, Support, Sales, Finance, Marketing

Voice command: "{transcript}"
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},  # forces valid JSON back
    )

    raw_content = response.choices[0].message.content
    if raw_content is None:
        raise ValueError("The model returned an empty JSON response")

    return json.loads(raw_content)