from fastapi import FastAPI
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
import os

load_dotenv()
app = FastAPI()

que = []

class QuestionPaperBody(BaseModel):
    topic: str
    totalMarks: int
    questionType: str
    marksPerQuestion: int

class Question(BaseModel):
    Ques: str
    Options: list[str]
    answer: str

class QuestionPaper(BaseModel):
    topic: str
    passing_marks: int
    questions: list[Question]

# OpenAI Model
client = ChatOpenAI(
    model="gpt-3.5-turbo",
    api_key = os.getenv('OPENAI_API_KEY')
)

# Prompt Template
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a Question Paper Generator.{format}."),
        (
            "user",
            "Create a question paper on topic {topic}, "
            "of total marks {totalMarks}, "
            "question type {questionType}, "
        )
    ]
)

parser = PydanticOutputParser(pydantic_object = QuestionPaper)
chain = prompt | client | parser


@app.post("/Postquestionpaper/")
def create_questionpaper(questionpaper: QuestionPaperBody):

    que.append(questionpaper.dict())

    # Generate question paper using AI
    response = chain.invoke(
        {
            "topic": questionpaper.topic,
            "totalMarks": questionpaper.totalMarks,
            "questionType": questionpaper.questionType,
            # "marksPerQuestion": questionpaper.marksPerQuestion
            "format": parser.get_format_instructions()
        }
    )
    print(response)
    return {
        "msg": "Question paper generated successfully",
        "data": que,
        "questionpaper": response
    }


