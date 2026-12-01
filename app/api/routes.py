from fastapi import APIRouter
from app.services.sql_service import process_query
from app.models.request_models import QueryRequest

router = APIRouter()

@router.post("/query")
async def query_db(payload: QueryRequest):
    """
    Endpoint to process a natural-language question and convert it into a SQL query.
    """
    return await process_query(payload.user_query, limit=payload.limit)


