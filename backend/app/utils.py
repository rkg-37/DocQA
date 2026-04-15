from app.models import Filepath_base , FilepathList
from fastapi.responses import JSONResponse
from langchain_community.document_loaders import TextLoader , PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from pathlib import Path
import os
import httpx 
from httpx import URL 
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from typing import Any
from app.embedding import CustomAPIEmbeddings
from app.chat_model import CustomRAGChatModel


load_dotenv(Path(__file__).resolve().parent.parent / ".env")

#  ENV params
BASE_URL = os.getenv("BASE_URL","")
API_KEY = os.getenv("APIKEY","")
CHAT_MODEL  = os.getenv("CHAT_MODEL","")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL","")


#  load spllitter 
splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(chunk_size=300,chunk_overlap=50)

#  vectorestore
vector_store = Chroma(
    collection_name="my_documents",
    embedding_function=CustomAPIEmbeddings(base_url=BASE_URL,api_key=API_KEY,model=EMBED_MODEL),
    persist_directory="./chroma_db",  # Saves to disk
)

#  http client config
http_client = httpx.Client(
    base_url=BASE_URL,
    headers=httpx.Headers({
        "Authorization": f'Bearer {API_KEY}',  
        "Content-Type": "application/json",
        "accept": "application/json"
    })
)

#  retriever of the vectore store
retriever = vector_store.as_retriever()

# LLM
LLM = CustomRAGChatModel(base_url=BASE_URL,max_tokens=10000,api_key=API_KEY,model=CHAT_MODEL)

def add_documents_to_store(documents: list[Document]):
    """Add LangChain Document objects to the vector store."""

    vector_store.add_documents(documents=documents)
    print(f"Added {len(documents)} documents. Total: {vector_store._collection.count()}")


def combine_docs(docs):
    """combines the content of multiple documents objects into a single string.
    Args:
        docs (list): A list of documents objects, each having a "page_content" attribute.
    return:
        str: A string consisting of the combined 'page_content' of all documents objects,
        seperated by two newline characters. 
    """
    return "\n\n".join(doc.page_content for doc in docs)

def query_store(question: str, k: int = 3):
    """Query the vector store."""

    retrieved_docs = retriever.invoke(question)
    formatted_docs = combine_docs(retrieved_docs)
    formatted_prompt = f'Question: {question}\n\nContext: {formatted_docs}'
    result =LLM.invoke(formatted_prompt)
    return result

def rag_pipeline(data:FilepathList) -> JSONResponse | None:
    """Process each file object in the FilepathList."""

    counter = 0
    
    for file_obj in data.files:
        
        counter += 1
        
        #  load the pdf data 
        pdf_loader = PyMuPDFLoader( file_path=file_obj.file_path,extract_tables="markdown",)
        pdf_content  = pdf_loader.load()
        
        #  split using recusrive text splitter
        splits = splitter.split_documents(documents=pdf_content)
        
        # adding to the vectorstore
        add_documents_to_store(splits)
        
    return JSONResponse(content={"status":"ok","message":f"documents ingested {counter}"})

