from pydantic import BaseModel


class PromptModeSet(BaseModel):
    content: str
