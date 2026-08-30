from pydantic import BaseModel, field_validator
from models import AgentRole
import logging

logger = logging.getLogger(__name__)

class UserRegister(BaseModel):
    username: str
    password: str
    
    @field_validator('username', mode='before')
    @classmethod
    def validate_username(cls, value: str):
        if not value.strip():
            logger.warning("Username cannot be empty!")
            raise ValueError("Username cannot be empty")
        return value.strip()
    
    @field_validator('password', mode='before')
    @classmethod
    def validate_password(cls, value: str):
        if not value.strip():
            logger.warning("Password cannot be empty!")
            raise ValueError("Password cannot be empty")
        return value.strip()

class UserLogin(BaseModel):
    username: str
    password: str
    
    @field_validator('username', mode='before')
    @classmethod
    def validate_username(cls, value: str):
        if not value.strip():
            logger.warning("Username cannot be empty!")
            raise ValueError("Username cannot be empty")
        return value.strip()
    
    @field_validator('password', mode='before')
    @classmethod
    def validate_password(cls, value: str):
        if not value.strip():
            logger.warning("Password cannot be empty!")
            raise ValueError("Password cannot be empty")
        return value.strip()

class Intent(BaseModel):
    agent_role: AgentRole
    description: str
    
    @field_validator('agent_role', mode='before')
    @classmethod
    def validate_role(cls, value: str):
        if isinstance(value,str):
            return value.strip().lower()
        return value
    
    @field_validator("description")
    @classmethod
    def description_not_empty(cls, value: str) -> str:
        if not value.strip():
            logger.warning("Description cannot be empty!")
            raise ValueError("Description cannot be empty")
        return value.strip()
    
# NOTE: Pydantic Validators
# Pydantic validators are basically when data is coming in it instantly checks whether that data is an allowed data
# it not only checks if it is String, but it also checks its spelling like it cannot be Inventory it has to be inventory
# The interesting part is that since we already have AgentRole Enum Pydantic v2 will automatically 
# try to use that incoming data and validate it using the enum and raise a ValidationError on its own, no custom
# validators are required but if you were to do them you add @field_validator('agent_role'), the agent_role part says
# hey watch this incoming data and validate it, and you also need @classmethod which is required

# mode="before" runs before Pydantic tries to coerce the value into AgentRole. This matters because the LLM might return 
# " Sales " (extra whitespace, wrong case) — without this, that gets rejected even though it clearly means "sales". 
# With mode="before", you normalize it first, then let the enum coercion do the strict check.

# NOTE: Two modes:
# 1) before: this basically means the custom validator will run before pydantic atempts to convert the raw
#    input into the target type like int or str which is used for cleaning/normalizing raw input
# 2) after (default): you get the already converted value by pydantic which is used for
#    cross-field logic, business rules

# Pydantic doesn't stop at the first bad field. It collects all validation errors on the model 
# and reports them together. That's genuinely useful for you: if the LLM is having a bad response, 
# you see everything wrong with it in one shot, not one error per retry.

# NOTE: How This Connects To Exception Handling
# You already learned: AgentRole("bad value") raises ValueError. A field_validator raising ValueError gets caught 
# internally by Pydantic and re-packaged into pydantic.ValidationError, which contains all field errors, not just one. 
# In FastAPI, if a request body model fails validation automatically (not manually like above), FastAPI catches 
# ValidationError itself and returns a 422 — you don't even need your own try/except for that path. 
# You only need the manual try/except pattern shown above when you're validating something 
# that isn't the raw request body (like LLM output you're parsing yourself, as in your case).

# NOTE: How This Connects To Enums
# Validators and enums aren't competing tools — they're layered. The enum defines what values are legal at all. 
# The validator decides what to do with values that arrive slightly wrong but salvageable 
# (extra whitespace, wrong case) before the enum gets the final say. Enum = hard boundary. 
# Validator = the cleanup crew standing right in front of that boundary.