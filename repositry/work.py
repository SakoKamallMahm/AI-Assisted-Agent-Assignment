import asyncio
from sqlmodel import Session
from sqlalchemy.exc import SQLAlchemyError
from models import Agent, Task, AgentStatus, TaskStatus
from database import engine
from decorator import log_async_call
import logging

logger = logging.getLogger(__name__)

@log_async_call
async def sales_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("Sales agent started task %s", task_id)
    await asyncio.sleep(3)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("Sales agent completed task %s", task_id)
    return description

@log_async_call
async def inventory_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("Inventory agent started task %s", task_id)
    await asyncio.sleep(5)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("Inventory agent completed task %s", task_id)
    return description

@log_async_call
async def support_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("Support agent started task %s", task_id)
    await asyncio.sleep(5)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("Support agent completed task %s", task_id)
    return description

@log_async_call
async def finance_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("Finance agent started task %s", task_id)
    await asyncio.sleep(5)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("Finance agent completed task %s", task_id)
    return description

@log_async_call
async def marketing_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("Marketing agent started task %s", task_id)
    await asyncio.sleep(7)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("Marketing agent completed task %s", task_id)
    return description

@log_async_call
async def communicator_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("Communicator agent started task %s", task_id)
    await asyncio.sleep(3)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("Communicator agent completed task %s", task_id)
    return description

@log_async_call
async def it_agent(description: str, agent_id: int, task_id: int, session: Session):
    logger.info("IT agent started task %s", task_id)
    await asyncio.sleep(6)
    agent = session.get(Agent, agent_id)
    task = session.get(Task, task_id)
    if agent:
        agent.status = AgentStatus.AVAILABLE
        session.add(agent)
    if task:
        task.status = TaskStatus.COMPLETE
        session.add(task)
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    logger.info("IT agent completed task %s", task_id)
    return description