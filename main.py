import os
import uvicorn
from openai import OpenAI
from dotenv import load_dotenv
from fastapi import *
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles

load_dotenv()
app = FastAPI()
client = OpenAI(
    timeout=30,
    max_retries=1,
    api_key=os.environ['POLZA_API_KEY'],
    base_url='https://polza.ai/api/v1'
)
history = []


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


@app.post("/api/chat")
def chat(request: ChatRequest):
    try:
        response = client.chat.completions.create(
            model=os.environ["MODEL_NAME"],
            messages=[{"role": "system", "content": "Ты гопник из Москвы район Марьино"},
                      *history,
                      {"role": "user", "content": request.message}]
        )
        history.append({"role": "user", "content": request.message})
        history.append({"role": "assistant", "content": response.choices[0].message.content})

        return {"answer": response.choices[0].message.content}
    except Exception as e:
        raise e


app.mount("/", StaticFiles(directory="static", html=True),
          name="static")

if __name__ == '__main__':
    uvicorn.run(app, host="127.0.0.1", port=6767)