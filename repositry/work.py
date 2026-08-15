import asyncio
from sqlmodel import Session
from models import Agent, Task
from database import engine

async def sales_agent(description: str, agent_id: int, task_id: int):
    await asyncio.sleep(3)
    with Session(engine) as session:
        agent = session.get(Agent, agent_id)
        task = session.get(Task, task_id)

        if agent:
            agent.status = 'available'
            session.add(agent)

        if task:
            task.status = 'complete'
            session.add(task)

        session.commit()
    return description

async def inventory_agent(description: str, agent_id: int, task_id: int):
    await asyncio.sleep(5)
    with Session(engine) as session:
        agent = session.get(Agent, agent_id)
        task = session.get(Task, task_id)

        if agent:
            agent.status = 'available'
            session.add(agent)

        if task:
            task.status = 'complete'
            session.add(task)

        session.commit()
    return description

async def support_agent(description: str, agent_id: int, task_id: int):
    await asyncio.sleep(5)
    with Session(engine) as session:
        agent = session.get(Agent, agent_id)
        task = session.get(Task, task_id)

        if agent:
            agent.status = 'available'
            session.add(agent)

        if task:
            task.status = 'complete'
            session.add(task)

        session.commit()
    return description

async def finance_agent(description: str, agent_id: int, task_id: int):
    await asyncio.sleep(5)
    with Session(engine) as session:
        agent = session.get(Agent, agent_id)
        task = session.get(Task, task_id)

        if agent:
            agent.status = 'available'
            session.add(agent)

        if task:
            task.status = 'complete'
            session.add(task)

        session.commit()
    return description

async def marketing_agent(description: str, agent_id: int, task_id: int):
    await asyncio.sleep(7)
    with Session(engine) as session:
        agent = session.get(Agent, agent_id)
        task = session.get(Task, task_id)

        if agent:
            agent.status = 'available'
            session.add(agent)

        if task:
            task.status = 'complete'
            session.add(task)

        session.commit()
    return description