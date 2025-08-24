from pydantic import BaseModel, Field
from typing import List
    
class SimpleAgentOutput(BaseModel):
    reasoning: str = Field(..., description="Reasoning about the answer")
    answer: str = Field(..., description="The answer to the question")