from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_303_SEE_OTHER
from bson import ObjectId
from app.services.chat import ChatService
from app.utils.auth import hash_password, verify_password, create_access_token, verify_token
from app.models.schemas import UserCreate, UserLogin
from pymongo import MongoClient
from uuid import uuid4
from datetime import datetime

templates = Jinja2Templates(directory="app/templates")
router = APIRouter()
chat_service = ChatService()

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["chatgpt_clone"]
users_col = db["users"]
chats_col = db["chats"]

# Home route
@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    token = request.cookies.get("token")
    user_id = verify_token(token)
    username = "User"
    if user_id:
        user_data = users_col.find_one({"_id": ObjectId(user_id)})
        if user_data:
            username = user_data.get("username", "User")
    return templates.TemplateResponse("index.html", {"request": request, "username": username})

# AUTH ROUTES
@router.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@router.post("/signup")
async def signup(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):
    form_data = UserCreate(username=username, email=email, password=password)

    if users_col.find_one({"email": form_data.email}):
        return templates.TemplateResponse("signup.html", {"request": request, "error": "User already exists."})

    hashed_pw = hash_password(form_data.password)
    users_col.insert_one({
        "username": form_data.username,
        "email": form_data.email,
        "hashed_password": hashed_pw
    })

    return RedirectResponse("/signin", status_code=HTTP_303_SEE_OTHER)

@router.get("/signin", response_class=HTMLResponse)
async def signin_page(request: Request):
    return templates.TemplateResponse("signin.html", {"request": request})

@router.post("/signin")
async def signin(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    form_data = UserLogin(username=username, password=password)

    user = users_col.find_one({"username": form_data.username})
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        return templates.TemplateResponse("signin.html", {"request": request, "error": "Invalid credentials"})

    token = create_access_token({"sub": str(user["_id"])})
    response = RedirectResponse("/", status_code=HTTP_303_SEE_OTHER)
    response.set_cookie("token", token, httponly=True)
    return response

@router.get("/logout")
async def logout():
    response = RedirectResponse("/signin", status_code=HTTP_303_SEE_OTHER)
    response.delete_cookie("token")
    response.delete_cookie("chat_id")
    return response

# CHAT ROUTES 
@router.post("/chat", response_class=HTMLResponse)
async def chat(request: Request, user_input: str = Form(...)):
    token = request.cookies.get("token")
    user_id = verify_token(token)

    if not user_id:
        return RedirectResponse("/signin", status_code=HTTP_303_SEE_OTHER)

    chat_id = request.cookies.get("chat_id")
    if not chat_id:
        chat_id = str(uuid4())

    # Save user message
    chats_col.insert_one({
        "user_id": user_id,
        "chat_id": chat_id,
        "role": "user",
        "content": user_input,
        "timestamp": datetime.utcnow()
    })

    # Get full chat history
    messages = list(chats_col.find({"chat_id": chat_id}).sort("timestamp", 1))
    formatted_history = [{"role": msg["role"], "content": msg["content"]} for msg in messages]

    # Get model response
    model_reply = await chat_service.generate_response(formatted_history, user_input, user_id, chat_id)

    # Save assistant response
    chats_col.insert_one({
        "user_id": user_id,
        "chat_id": chat_id,
        "role": "assistant",
        "content": model_reply,
        "timestamp": datetime.utcnow()
    })

    # Refresh messages
    updated_messages = list(chats_col.find({"chat_id": chat_id}).sort("timestamp", 1))
    user_data = users_col.find_one({"_id": ObjectId(user_id)})
    username = user_data.get("username", "User") if user_data else "User"
    response = templates.TemplateResponse("index.html", {
        "request": request,
        "chat_history": updated_messages,
        "username": username
    })
    response.set_cookie("chat_id", chat_id, httponly=True)
    return response

@router.get("/new")
async def new_chat():
    response = RedirectResponse("/", status_code=HTTP_303_SEE_OTHER)
    response.delete_cookie("chat_id")
    return response

# PROFILE ROUTES 
@router.get("/profile", response_class=HTMLResponse)
async def profile(request: Request):
    token = request.cookies.get("token")
    user_id = verify_token(token)

    if not user_id:
        return RedirectResponse("/signin", status_code=HTTP_303_SEE_OTHER)

    chat_ids = chats_col.distinct("chat_id", {"user_id": user_id})
    chat_links = []
    for i, chat_id in enumerate(chat_ids):
        first_msg = chats_col.find_one({"chat_id": chat_id, "user_id": user_id, "role": "user"}, sort=[("timestamp", 1)])
        title = first_msg["content"][:30] + "..." if first_msg and len(first_msg["content"]) > 30 else first_msg["content"] if first_msg else f"Chat {i+1}"
        chat_links.append({"chat_id": chat_id, "title": title})

    return templates.TemplateResponse("profile.html", {
        "request": request,
        "chat_links": chat_links
    })

@router.get("/chat/{chat_id}", response_class=HTMLResponse)
async def view_chat_by_id(request: Request, chat_id: str):
    token = request.cookies.get("token")
    user_id = verify_token(token)

    if not user_id:
        return RedirectResponse("/signin", status_code=HTTP_303_SEE_OTHER)

    messages = list(chats_col.find({"chat_id": chat_id, "user_id": user_id}).sort("timestamp", 1))
    user_data = users_col.find_one({"_id": ObjectId(user_id)})
    username = user_data.get("username", "User") if user_data else "User"

    response = templates.TemplateResponse("index.html", {
        "request": request,
        "chat_history": messages,
        "username": username
    })
    response.set_cookie("chat_id", chat_id, httponly=True)
    return response
