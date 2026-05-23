from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from database import get_db
from services.auth_service import (
    authenticate_user,
    create_user,
    get_user_by_email,
    get_user_by_username,
)

router = APIRouter(tags=["Auth"])


AUTH_STYLE = """
<style>
    * {
        box-sizing: border-box;
    }

    body {
        margin: 0;
        font-family: Inter, Arial, sans-serif;
        background:
            radial-gradient(circle at top left, rgba(59,130,246,0.22), transparent 30%),
            linear-gradient(135deg, #081225, #10284b 45%, #0b1730 100%);
        color: white;
        min-height: 100vh;
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 24px;
    }

    .box {
        width: 100%;
        max-width: 460px;
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 24px;
        padding: 32px;
        box-shadow: 0 18px 40px rgba(0,0,0,0.28);
        backdrop-filter: blur(12px);
    }

    h1 {
        margin: 0 0 10px 0;
        font-size: 36px;
    }

    p {
        color: #dbeafe;
        line-height: 1.6;
        margin-bottom: 20px;
    }

    label {
        display: block;
        margin-bottom: 8px;
        color: #dbeafe;
        font-size: 14px;
    }

    input {
        width: 100%;
        padding: 13px 14px;
        border: none;
        border-radius: 14px;
        margin-bottom: 16px;
        font-size: 15px;
    }

    button {
        width: 100%;
        padding: 13px 16px;
        border: none;
        border-radius: 14px;
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        color: white;
        font-size: 16px;
        cursor: pointer;
    }

    button:hover {
        filter: brightness(1.05);
    }

    .error {
        margin-bottom: 16px;
        padding: 12px 14px;
        border-radius: 12px;
        background: rgba(239,68,68,0.18);
        color: #fecaca;
    }

    .success {
        margin-bottom: 16px;
        padding: 12px 14px;
        border-radius: 12px;
        background: rgba(34,197,94,0.18);
        color: #bbf7d0;
    }

    .bottom-link {
        margin-top: 18px;
        text-align: center;
        color: #cbd5e1;
    }

    .bottom-link a {
        color: #93c5fd;
        text-decoration: none;
    }
</style>
"""


def render_auth_page(
    title: str,
    subtitle: str,
    form_html: str,
    bottom_text: str,
    bottom_link_text: str,
    bottom_link_href: str,
    message: str = "",
    message_type: str = "error",
):
    message_html = ""
    if message:
        css_class = "success" if message_type == "success" else "error"
        message_html = f'<div class="{css_class}">{message}</div>'

    return HTMLResponse(
        f"""
        <!DOCTYPE html>
        <html lang="uk">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            {AUTH_STYLE}
        </head>
        <body>
            <div class="box">
                <h1>{title}</h1>
                <p>{subtitle}</p>
                {message_html}
                {form_html}
                <div class="bottom-link">
                    {bottom_text}
                    <a href="{bottom_link_href}">{bottom_link_text}</a>
                </div>
            </div>
        </body>
        </html>
        """
    )


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    if request.session.get("user"):
        return RedirectResponse(url="/", status_code=303)

    form_html = """
    <form method="post" action="/login">
        <label>Логін</label>
        <input type="text" name="username" placeholder="Введіть логін" required>

        <label>Пароль</label>
        <input type="password" name="password" placeholder="Введіть пароль" required>

        <button type="submit">Увійти</button>
    </form>
    """

    return render_auth_page(
        title="Login",
        subtitle="Увійдіть у систему, щоб переглядати погоду, валюту та карту Львова.",
        form_html=form_html,
        bottom_text="Ще не маєте акаунта? ",
        bottom_link_text="Зареєструватися",
        bottom_link_href="/register",
    )


@router.post("/login")
def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = authenticate_user(db, username, password)

    if not user:
        form_html = """
        <form method="post" action="/login">
            <label>Логін</label>
            <input type="text" name="username" placeholder="Введіть логін" required>

            <label>Пароль</label>
            <input type="password" name="password" placeholder="Введіть пароль" required>

            <button type="submit">Увійти</button>
        </form>
        """
        return render_auth_page(
            title="Login",
            subtitle="Увійдіть у систему, щоб переглядати погоду, валюту та карту Львова.",
            form_html=form_html,
            bottom_text="Ще не маєте акаунта? ",
            bottom_link_text="Зареєструватися",
            bottom_link_href="/register",
            message="Неправильний логін або пароль.",
        )

    request.session["user"] = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
    }

    return RedirectResponse(url="/", status_code=303)


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    if request.session.get("user"):
        return RedirectResponse(url="/", status_code=303)

    form_html = """
    <form method="post" action="/register">
        <label>Логін</label>
        <input type="text" name="username" placeholder="Створіть логін" required>

        <label>Email</label>
        <input type="email" name="email" placeholder="Введіть email" required>

        <label>Пароль</label>
        <input type="password" name="password" placeholder="Створіть пароль" required>

        <button type="submit">Зареєструватися</button>
    </form>
    """

    return render_auth_page(
        title="Register",
        subtitle="Створіть акаунт для доступу до функцій курсового проєкту.",
        form_html=form_html,
        bottom_text="Уже маєте акаунт? ",
        bottom_link_text="Увійти",
        bottom_link_href="/login",
    )


@router.post("/register")
def register_user(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    if len(password) < 4:
        form_html = """
        <form method="post" action="/register">
            <label>Логін</label>
            <input type="text" name="username" placeholder="Створіть логін" required>

            <label>Email</label>
            <input type="email" name="email" placeholder="Введіть email" required>

            <label>Пароль</label>
            <input type="password" name="password" placeholder="Створіть пароль" required>

            <button type="submit">Зареєструватися</button>
        </form>
        """
        return render_auth_page(
            title="Register",
            subtitle="Створіть акаунт для доступу до функцій курсового проєкту.",
            form_html=form_html,
            bottom_text="Уже маєте акаунт? ",
            bottom_link_text="Увійти",
            bottom_link_href="/login",
            message="Пароль має містити щонайменше 4 символи.",
        )

    if get_user_by_username(db, username):
        form_html = """
        <form method="post" action="/register">
            <label>Логін</label>
            <input type="text" name="username" placeholder="Створіть логін" required>

            <label>Email</label>
            <input type="email" name="email" placeholder="Введіть email" required>

            <label>Пароль</label>
            <input type="password" name="password" placeholder="Створіть пароль" required>

            <button type="submit">Зареєструватися</button>
        </form>
        """
        return render_auth_page(
            title="Register",
            subtitle="Створіть акаунт для доступу до функцій курсового проєкту.",
            form_html=form_html,
            bottom_text="Уже маєте акаунт? ",
            bottom_link_text="Увійти",
            bottom_link_href="/login",
            message="Такий логін уже існує.",
        )

    if get_user_by_email(db, email):
        form_html = """
        <form method="post" action="/register">
            <label>Логін</label>
            <input type="text" name="username" placeholder="Створіть логін" required>

            <label>Email</label>
            <input type="email" name="email" placeholder="Введіть email" required>

            <label>Пароль</label>
            <input type="password" name="password" placeholder="Створіть пароль" required>

            <button type="submit">Зареєструватися</button>
        </form>
        """
        return render_auth_page(
            title="Register",
            subtitle="Створіть акаунт для доступу до функцій курсового проєкту.",
            form_html=form_html,
            bottom_text="Уже маєте акаунт? ",
            bottom_link_text="Увійти",
            bottom_link_href="/login",
            message="Такий email уже використовується.",
        )

    user = create_user(db, username, email, password)

    request.session["user"] = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
    }

    return RedirectResponse(url="/", status_code=303)


@router.get("/logout")
def logout_user(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)