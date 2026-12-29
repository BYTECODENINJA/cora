from pydantic import BaseModel, HttpUrl, Field


class NavigateRequest(BaseModel):
    url: HttpUrl

class NavigateResponse(BaseModel):
    title: str
    final_url: str
    text_snippet: str = Field(max_length=500)