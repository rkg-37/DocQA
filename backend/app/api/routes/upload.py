from pathlib import Path

from fastapi import APIRouter,  UploadFile , status , File , Form , HTTPException
from fastapi.responses import JSONResponse
from app.utils import rag_pipeline
from app.models import FilepathList , Filepath_base
from typing import List , Optional , Union
import tempfile
import shutil
import uuid
import os

router = APIRouter(tags=["rag"])

TEMP_DIR = Path("temp_uploads")
TEMP_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload",
             status_code=status.HTTP_200_OK,
             response_model=None,
             summary="Upload multiple files with a text field")
async def upload_files(file: UploadFile = File(..., description="Multiple files to upload"),
                    question: Optional[str] = Form(None, description="Question asked by user"),
                    description: Optional[str] = Form(None, description="Text description for the upload")) -> Union[JSONResponse , None]:
    """
    Upload multiple files along with a text description.

    - **description**: A text field describing the uploaded files.
    - **files**: One or more files to upload (sent as multipart/form-data).
    """
    if not file:
        raise HTTPException(status_code=400, detail="No files provided.")
    
    # Generate a unique batch ID to group files from this upload
    batch_id = str(uuid.uuid4())
    batch_dir = TEMP_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=True)

    saved_files : FilepathList = FilepathList(question=question , description=description)
    
    # for file in files:
        
    contents = await file.read()
    file_path = f"{batch_dir}/{file.filename}"
    # Write file to temp directory
    with open(file_path, "wb") as f:
        f.write(contents)
    saved_files.files.append(
        Filepath_base(
            filename=file.filename,
            file_path=str(file_path),
            content_type=file.content_type,
        )
    )
    
    result = rag_pipeline(saved_files)
    return result   
    
    

@router.get("/health-check/")
async def health_check() -> bool:
    return True