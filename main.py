from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import conn, cursor

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def home():
    return FileResponse("templates/login.html")


@app.get("/register-page")
def register_page():
    return FileResponse("templates/register.html")


@app.get("/login-page")
def login_page():
    return FileResponse("templates/login.html")


@app.get("/dashboard")
def dashboard():
    return FileResponse("templates/dashboard.html")


class RegisterUser(BaseModel):
    username: str
    email: str
    password: str


class LoginUser(BaseModel):
    email: str
    password: str


@app.post("/register")
def register(user: RegisterUser):

    cursor.execute(
        "SELECT * FROM users WHERE email=%s",
        (user.email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        return {
            "message": "Email already registered"
        }

    cursor.execute(
        """
        INSERT INTO users(username,email,password)
        VALUES(%s,%s,%s)
        """,
        (
            user.username,
            user.email,
            user.password
        )
    )

    conn.commit()

    return {
        "message": "User Registered Successfully"
    }


@app.post("/login")
def login(user: LoginUser):

    cursor.execute(
        """
        SELECT email,password
        FROM users
        WHERE email=%s
        """,
        (user.email,)
    )

    db_user = cursor.fetchone()

    if db_user is None:
        return {
            "message": "User Not Found"
        }

    if user.password != db_user[1]:
        return {
            "message": "Wrong Password"
        }

    return {
        "access_token": "login_success"
    }


@app.get("/users")
def get_users():

    cursor.execute(
        """
        SELECT id, username, email
        FROM users
        """
    )

    rows = cursor.fetchall()

    users = []

    for row in rows:
        users.append({
            "id": row[0],
            "username": row[1],
            "email": row[2]
        })

    return users