from fastapi import APIRouter, Depends,Form ,HTTPException,status
from typing import Optional
from fastapi.responses import JSONResponse
from app.utils import query_store


router = APIRouter(tags=["rag"])


@router.post("/ask",
             summary="question asked by user")
async def ask(
    question: str = Form(..., description="Question asked by user"),
    temperature : int  = Form(...,description="most probable index of solutions")
) -> JSONResponse:
    """ask api 

    Args:
        question (Optional[str], optional): _description_. Defaults to Form(..., description="Question asked by user").
        temperature (str) : _description_. Defaults to Form(..., description="most probable index of solutions").

    Returns:
        JSONResponse | None: _description_
    """
    if not question:
        raise HTTPException(status_code=400, detail="No query provided.")
    
    result = query_store(question=question,k=temperature)
    if not result:
        raise HTTPException(status_code=400, detail="no result found.")
    else:
        return JSONResponse(content={"status":status.HTTP_200_OK,"answer":f"result is \n\n{result}"})
        
