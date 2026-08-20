import pytest
from types import SimpleNamespace
from repositry import extraction


@pytest.mark.asyncio
async def test_extract_intent_parses_groq_response(monkeypatch):
    fake_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content='{"agent_role": "Inventory", "description": "count inventory"}'
                )
            )
        ]
    )

    def fake_create(*args, **kwargs):
        return fake_response

    monkeypatch.setattr(
        extraction.groq_client.chat.completions,
        "create",
        fake_create,
    )
    # NOTE: this section (monkeypatch.setattr)
    # monkeypatch.setattr(object, "attribute", fake_value)
    # Replace object.attribute with fake_value for this test only.
    # During this test, when the code calls Groq’s create(), use my fake function instead.

    result = await extraction.extract_intent("count inventory")

    assert result == {
        "agent_role": "Inventory",
        "description": "count inventory",
    }
    
# NOTE: Why This Test Is Useful
# If this test passes, you know:
# - your function can read response.choices[0].message.content
# - your JSON parsing works
# - your function returns the expected dictionary
# - no real API call is needed
# If this test fails, the bug is probably in your code, not Groq.

# ------------------ Testing Malformed JSON ------------------
# MalformedIntentError
@pytest.mark.asyncio
async def test_extract_intent_raises_for_malformed_json(monkeypatch):
    fake_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="this is not json"
                )
            )
        ]
    )

    def fake_create(*args, **kwargs):
        return fake_response

    monkeypatch.setattr(
        extraction.groq_client.chat.completions,
        "create",
        fake_create,
    )

    with pytest.raises(extraction.MalformedIntentError):
        await extraction.extract_intent("count inventory")
        # This part means i expect this block to raise this exception
        # if the exception happens the teast passes, if no exception happens the test fails
        
# ------------------ Testing parse_json_object() Separately -----------------
from repositry.extraction import parse_json_object


def test_parse_json_object_with_clean_json():
    result = parse_json_object(
        '{"agent_role": "Sales", "description": "check sales"}'
    )

    assert result == {
        "agent_role": "Sales",
        "description": "check sales",
    }
    
# ------------------------- Test Fallback Behaviour -------------------------
def test_parse_json_object_extracts_json_from_extra_text():
    result = parse_json_object(
        'Here is the result: {"agent_role": "Inventory", "description": "count stock"}'
    )

    assert result == {
        "agent_role": "Inventory",
        "description": "count stock",
    }
    
# NOTE: Unit tests vs integration tests

# Unit Test: Test one function with fake dependencies.
# Example: test extract_intent with fake Groq response

# Integration Test: Test multiple real parts together.
# Example: send a real request to FastAPI and maybe call a real API

# For this project unit test is favoured

# NOTE: To run test do this:
# cd C:\Users\PHANTOM\OneDrive\Desktop\Files\practices\VoiceAgent
# .\venv\Scripts\python.exe -m pytest

# ------------------- Test Tenacity -------------------
from tenacity import retry, stop_after_attempt, wait_exponential, before_sleep_log
import logging

logger = logging.getLogger(__name__)

attempt = 0


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=5),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def unstable_function():
    global attempt
    attempt += 1
    print(f"attempt {attempt}")

    if attempt < 3:
        raise ConnectionError("temporary network problem")

    return "success"


print(unstable_function())