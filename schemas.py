from typing import Literal

from pydantic import BaseModel, Field


class SupportResponse(BaseModel):
    answer: str = Field(
        description="The response shown to the customer"
    )

    category: Literal[
        "password_support",
        "account_security",
        "general_support",
    ] = Field(
        description="The category of the customer's question"
    )

    needs_human: bool = Field(
        description="Whether a human support agent should handle this request"
    )
