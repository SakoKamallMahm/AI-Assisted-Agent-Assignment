import json, os, logging, re
from dotenv import load_dotenv
from groq import APIConnectionError, APITimeoutError, Groq

logger = logging.getLogger(__name__)

# AI integration
load_dotenv()
groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])

class IntentExtractionError(Exception):
    """Base error for intent extraction failures."""

class IntentServiceUnavailableError(IntentExtractionError):
    """Raised when the LLM provider cannot be reached."""

class MalformedIntentError(IntentExtractionError):
    """Raised when the LLM response is not valid intent JSON."""

async def extract_intent(transcript: str) -> dict:
    prompt = f"""Extract a task from this voice command. Respond ONLY with valid JSON, no other text:
{{"agent_role": "inventory", "description": "short task description"}}

agent_role must be one of: Inventory, Support, Sales, Finance, Marketing

Voice command: "{transcript}"
"""

    try:
        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},  # forces valid JSON back
        )
    except (APIConnectionError, APITimeoutError) as e:
        raise IntentServiceUnavailableError("Could not reach the intent extraction service") from e

    raw_content = response.choices[0].message.content
    logger.info("Raw Groq intent response: %s", raw_content)
    if raw_content is None:
        raise MalformedIntentError("The model returned an empty JSON response")

    try:
        return parse_json_object(raw_content)
    except json.JSONDecodeError as e:
        raise MalformedIntentError("The model returned malformed JSON") from e
    
def parse_json_object(raw_content: str) -> dict:
    try:
        return json.loads(raw_content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw_content, re.DOTALL)

        if match is None:
            raise

        return json.loads(match.group())