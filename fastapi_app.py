from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from openai import OpenAI
from typing import Optional
import base64

load_dotenv()

app = FastAPI(
    title="AIChat API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Enable permissive CORS for development/testing. Be careful with this in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Simple logging middleware to capture requests and responses for debugging
@app.middleware("http")
async def log_requests(request, call_next):
    try:
        body_bytes = await request.body()
        body_text = body_bytes.decode('utf-8') if body_bytes else ''
    except Exception:
        body_text = '<could not decode body>'

    # Log method, path, headers, and body
    print(f"--> {request.method} {request.url.path}")
    print("Headers:")
    for k, v in request.headers.items():
        print(f"  {k}: {v}")
    print(f"Body: {body_text}")

    # Recreate the request stream for downstream handlers
    async def receive():
        return {"type": "http.request", "body": body_bytes}

    request._receive = receive  # monkey-patch the receive function so FastAPI can read the body again

    response = await call_next(request)

    print(f"<-- {response.status_code} {request.method} {request.url.path}")
    return response


class UserMessage(BaseModel):
    prompt: str
    model: Optional[str] = "gpt-4o-mini"


class ChatResponse(BaseModel):
    response: str


def get_openai_client():
    api_key = os.getenv("OPEN_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_APIKEY")
    if not api_key:
        raise RuntimeError("OpenAI API key not found in environment variables (OPEN_API_KEY)")
    return OpenAI(api_key=api_key)


@app.get("/")
async def root():
    return {"message": "Use POST /chat with JSON body { 'prompt': '...' }"}


@app.post("/chat", response_model=ChatResponse, summary="Chat completion")
async def chat(req: UserMessage):
    try:
        client = get_openai_client()
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": req.prompt},
            ],
        )
        return {"response": completion.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/uploadfile", response_model=ChatResponse, summary="Upload an image and describe it")
async def create_upload_file(prompt: str = Form(...), file: UploadFile = File(None)):
    client = get_openai_client()
    base64_image = None
    completion = None

    if file:
        contents = await file.read()          # bytes
        base64_image = base64.b64encode(contents).decode('utf-8')
    
        completion = client.chat.completions.create( 
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
                ],
        )
    else:
        completion = client.chat.completions.create( 
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
                ],
        )
    
    if completion:
        gpt_response = completion.choices[0].message.content
        return ChatResponse(response=gpt_response)
    return {"response": "No response."}
 