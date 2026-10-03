import asyncio
import json, os, logging, re
from dotenv import load_dotenv
from config import settings
from groq import APIConnectionError, APITimeoutError, Groq, RateLimitError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception_type,
    before_sleep_log
    )

logger = logging.getLogger(__name__)

# AI integration
load_dotenv()
groq_client = Groq(api_key=settings.groq_api_key)
GROQ_CONCURRENCY_LIMIT = 2
groq_semaphore = asyncio.Semaphore(GROQ_CONCURRENCY_LIMIT)

class IntentExtractionError(Exception):
    """Base error for intent extraction failures."""

class IntentServiceUnavailableError(IntentExtractionError):
    """Raised when the LLM provider cannot be reached."""

class MalformedIntentError(IntentExtractionError):
    """Raised when the LLM response is not valid intent JSON."""

# NOTE: Tenacity:
# Tenacity is used when your code runs into an exception it will quitely retry to not drop the request
# This is used for external API calls moslty and not your own codes, you shouldn't use it when your parsed
# JSON is bad because the API returned a bad JSON, it still gives you a bad parsed JSON, however
# if your API call fails due to too many agents calling the API, time outs, network issues
# it is useful to have your code attempt to retry the API call, how it works:
# 1) stop_after_attempt means do this many attempts then stop trying and give exception
# 2) wait_exponential means when you retry how long it should wait, it waits in an exponential matter like so:
#    instead of : atempt 1: 1s, atempt 2: 1s.. etc..
#    you get: atempt 1: 1s, atempt 2: 2s, atempt 3: 4s.. etc..
#    and random just makes the second randomized like 3.2s, 4.1 sec, this is useful when
#    multiple agents fail to connect to the API because over overloading and if they all try to connect at the same time again
#    you will face the same issue therefore you randomize their time so that they don't call the API at the same time and face
#    the same issue again.
# 3) retry_if_exception_type is basically you tell it hey if these exceptions occur then retry
#    because if it retries for every exception what if the problem you are facing is actually a bas JSON?
# 4) reraise=True, soemtimes when the retry atempts fail tenacity returns RetryError, and this could mislead you or make it
#    difficult to catch the error, therefore we say reraise=True so that the original exception (example: APIConnectionError)
#    is raised
# 5) tenacity can also use logging too, before_sleep_log just logs what happened

# Retries can be dangerous, example case creating a task in the database,
# if the code partially succeeds and add and commit work fine but the response fails
# retrying the whole thing might create duplicate tasks

# Good Retries:
# read from API
# ask LLM for intent
# fetch inventory
# get sales report

# Bad Retries:
# charge customer
# create order
# send email
# insert task

# For side effects, you need idempotency.
# That means:
# Repeating the same operation should not create duplicate bad results.

# This becomes important later.

# IMPORTANT NOTE: Retries are not a replacement for error handling.
# They sit before final error handling.

# API Call
@retry(
    stop = stop_after_attempt(3),
    wait = wait_random_exponential(multiplier=1, max=10),
    retry=retry_if_exception_type((APITimeoutError, APIConnectionError, RateLimitError)),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True
)
async def create_groq_completion(prompt: str):
    if groq_semaphore.locked():
        logger.info("Groq concurrency limit reached, request queued")
    async with groq_semaphore:
        response = groq_client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},  # forces valid JSON back
            )
        return response
    
# NOTE: Asyncio Semaphore:
# It works just like asyncio gather but asyncio gather has got no limits, and imagine each user when they use this asyncio gather
# they create 5 agents to run some task, and 20 users work at the same time, that is 100 agents and API calls
# this creates massive stress which you need to reduce, asyncio semaphore creates this limit, its like a lock in parallel programming
# they wait until one task is finished and then take the lock

# Why the semaphore goes inside the retry-decorated function, not outside
# This ordering matters and is easy to get backwards. If you acquired the semaphore before the retry logic 
# (wrapping the whole retrying function), a single request that needs 3 retries would hold its permit the entire time 
# it's retrying — starving other requests from ever getting a turn, even though the actual network call isn't happening 
# during the backoff wait. Putting async with groq_semaphore inside, wrapped only around the actual request, 
# means the permit is only held while a real request is in flight — released between retry attempts, 
# so someone else can use that slot while this one is backing off.

# Why 2 groq_semaphore? there is no universal number, this just depends on the provider, you can test it and have multuple requests
# and see when will you hit a ratelimit error, if you hit it lower the number but if you are not hitting it increase it for
# performance

async def extract_intent(transcript: str) -> dict:
    prompt = f"""Extract a task from this voice command. Respond ONLY with valid JSON, no other text:
{{"agent_role": "inventory", "description": "short task description"}}

agent_role must be one of: inventory, support, sales, finance, marketing, communicator, it

if the transcript does not explicitly mention any agent then i want you to decide for the agent which must be one of the above 5 agents

Voice command: "{transcript}"
"""
    try:
        response = await create_groq_completion(prompt)
    except (APIConnectionError, APITimeoutError, RateLimitError) as e:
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