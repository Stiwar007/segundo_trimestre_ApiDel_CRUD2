import datetime

from fastapi import FastAPI, HTTPException, Request, Response
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

from conn import cursor

app = FastAPI()


SECRET_KEY = "61271a399f92d8e1342326ec563ed6349470d8e3c9fbda7500a377bde8c219b3"


@app.get("/auth", status_code=200)
def authUser(request: Request, response: Response):
    try:
        token = request.cookies["token"]

        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])

        cursor.execute("SELECT * FROM users WHERE username = %s",
                       (payload["user"],))
        user = cursor.fetchone()

        if not user:
            raise HTTPException(status_code=401, detail={
                                "message": "Usuario no encontrado."})

        if payload["admin"] != True:
            raise HTTPException(status_code=401, detail={
                                "message": "No se ha podido auntenticar la sesión."})

        return {"message": "Sesión iniciada"}

    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail={
                            "message": "Se ha experidado la sesión."})
    except (InvalidTokenError, KeyError):
        raise HTTPException(status_code=401, detail={
                            "message": "No se ha podido auntenticar la sesión."})


@app.post("/login", status_code=200)
async def login(request: Request, response: Response):

    data = await request.form()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        raise HTTPException(status_code=400, detail={
                            "message": "Faltan campos requeridos."})

    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()

    if not user:
        raise HTTPException(status_code=401, detail={
                            "message": "Usuario no encontrado."})

    if user[2] != password:
        raise HTTPException(status_code=401, detail={
                            "message": "Contraseña incorrecta."})

    payload = {
        "user": username,
        "admin": True,
        # lo que se demora en expirar la session
        "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=90)
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    response.set_cookie(key="token", value=token, httponly=False)
    return {"message": "Sesión iniciada"}


@app.get("/logout", status_code=200)
def logout(request: Request, response: Response):
    try:
        response.delete_cookie("token")
        return {"message": "Sesión cerrada"}
    except KeyError:
        raise HTTPException(status_code=400, detail={
                            "message": "No se ha podido cerrar la sesión ya que no está autenticado."})
