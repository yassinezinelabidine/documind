from pydantic import BaseModel, ConfigDict, Field


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    pages: list[str] = Field(min_length=1, max_length=80)
    question: str = Field(min_length=1, max_length=500)


class Passage(BaseModel):
    page: int = Field(ge=1, le=80)
    text: str
