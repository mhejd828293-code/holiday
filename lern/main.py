
from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates

from sqlmodel import SQLModel, Field, create_engine, Session,select


engine = create_engine(
    "sqlite:///database.db",
    connect_args={"check_same_thread": False}
)


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str
    username: str


SQLModel.metadata.create_all(engine)


app = FastAPI()

templates = Jinja2Templates(directory="templates")


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )


@app.post("/send")
async def send(
    username: str = Form(),
    email: str = Form()
):
    print("username:" , username)
    print("email:" , email)

    user = User(
        username=username,
        email=email
    )

    with Session(engine) as session:
        session.add(user)
        session.commit()
        session.refresh(user)

    return {
        "welcome": "Welcome with us",
        "username": user.username,
        "email": user.email,
        "id": user.id
        
    }
@app.get("/admin")
async def admin(request: Request):
    with Session(engine) as session:
        users = session.exec(select(User)).all()

    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "users": users
        }
    )
