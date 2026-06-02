from fastapi import FastAPI
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
import os

load_dotenv()
app = FastAPI()

docs = []

class ProjectDocumentationBody(BaseModel):
    topic: str
    description: str
    scope: str
    technology: str

class Documentation(BaseModel):
    title: str
    introduction: str
    objectives: list[str]
    technologies: list[str]
    modules: list[str]
    conclusion: str
    
# OpenAI Model
client = ChatOpenAI(
    model="gpt-3.5-turbo",
    api_key = os.getenv('OPENAI_API_KEY')
)

# Prompt Template
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a Professional Project Documentation Generator.\n{format}"
        ),
        (
            "user",
            "Generate project documentation for project name {topic}, "
            "project description {description}, "
            "project scope used {scope}, "
        
        )
    ]
)

parser = PydanticOutputParser(pydantic_object = Documentation)
chain = prompt | client | parser

@app.post("/PostProjectDocument/")
def create_project(project: ProjectDocumentationBody):

    docs.append(project.dict())

    # Generate question paper using AI
    response = chain.invoke(
        {
            "topic": project.topic,
            "description": project.description,
            "scope": project.scope,
            "format": parser.get_format_instructions()
        }
    )
    print(response)
    return {
        "msg": "Project report generated successfully",
        "data": docs,
        "documentation": response
    }