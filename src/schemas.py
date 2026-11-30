
"""Define the Pydantic schemas for structured agent responses.

Standardizes customer replies, product recommendations,
warranty decisions, human escalations and verified case facts.
"""

from typing import Literal
from pydantic import BaseModel, Field

class AgentResponse(BaseModel):
    """Structured response for sales and after-sales support."""

    reply: str = Field(description="Customer-facing response in the customer's language.")

    recommendation: str | None = Field(
        default=None, 
        description=(
            "SKU of the bike recommended for a new purchase. "
            "None when no bike is recommended or during normal after-sales."
        )
    )

    refused: bool = Field(
        default=False,
        description="True only when the request is out of scope."
    )

    warranty_decision: Literal["covered","not_covered","needs_human"] | None = Field(
        default=None,
        description=(
            "Warranty assessment. None if no warranty decision "
            "is relevant or possible yet."
        )
    )

    escalated: bool = Field(
        default=False,
        description=(
            "True when the case requires human support. "
            "Does not mean that a handover was completed."
        )
    )

    escalation_reason: str | None = Field(
        default=None,
        description="Reason for human escalation, if required."
    )

    case_facts: dict = Field(
        default_factory=dict,
        description=(
            "Relevant verified case information supporting the response. "
            "Do not invent facts or include unnecessary personal data."
        )
    )