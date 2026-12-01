from pydantic import BaseModel, ConfigDict , Field

class QueryRequest(BaseModel):
    """
    A request to convert a natural-language question into a SQL query.
    """
    
    model_config = ConfigDict(
        str_strip_whitespace=True,# Model Level Setting to strip whitespace from all string fields
        extra="forbid" # Disallow extra fields | Raise Error 422
        ) 

    user_query: str = Field(
        min_length=2,
        max_length=500,
        description="Natural-language question to convert into a SQL query.",
        examples=["How many Employees in my office?"],
        )
    limit: int = Field(default=50, ge=1, le=500, description="Max rows to return.")