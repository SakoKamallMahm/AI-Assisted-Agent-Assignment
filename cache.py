import json
from redis_client import r

AGENTS_CACHE_KEY = "agents_list"
TASKS_CACHE_KEY = "tasks_list"
CACHE_EXPIRE_SECONDS = 30

async def get_cached_agents():
    cached = await r.get(AGENTS_CACHE_KEY)
    if cached:
        return json.loads(cached)
    return None

async def set_cached_agents(data):
    await r.setex(
        AGENTS_CACHE_KEY,
        CACHE_EXPIRE_SECONDS,
        json.dumps(data)
    )

async def clear_agents_cache():
    await r.delete(AGENTS_CACHE_KEY)

async def get_cached_tasks():
    cached = await r.get(TASKS_CACHE_KEY)
    if cached:
        return json.loads(cached)
    return None

async def set_cached_tasks(data):
    await r.setex(
        TASKS_CACHE_KEY,
        CACHE_EXPIRE_SECONDS,
        json.dumps(data)
    )

async def clear_tasks_cache():
    await r.delete(TASKS_CACHE_KEY)