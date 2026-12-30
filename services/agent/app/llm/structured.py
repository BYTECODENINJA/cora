from typing import Any, TypeVar

from langchain_core.messages import BaseMessage
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


async def invoke_structured(llm: Any, schema: type[T], messages: list[BaseMessage]) -> T:
    """Invoke an LLM with structured output constrained to a Pydantic schema."""
    structured_llm = llm.with_structured_output(schema)
    result = await structured_llm.ainvoke(messages)
    if isinstance(result, schema):
        return result
    return schema.model_validate(result)
