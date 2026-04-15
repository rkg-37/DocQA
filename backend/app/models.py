from pydantic import BaseModel , Field 
from typing import List , Optional
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.openapi.models import OAuthFlows as OAuthFlowsModel, OAuthFlowPassword
from fastapi.security import OAuth2
from fastapi import FastAPI, Request  ,HTTPException , Depends  ,Form




class Filepath_base(BaseModel):
    filename: Optional[str] = Field(..., description="Original filename") 
    file_path: str = Field(..., description="Path where file is stored")
    content_type: Optional[str] = Field(..., description="MIME type of the file")
    
class FilepathList(BaseModel):
    files: List[Filepath_base] = Field(default_factory=list)
    question : Optional[str] = Field(None,description="question asked by user")
    description: Optional[str] = Form(None, description="Text description for the upload")
    

    
    