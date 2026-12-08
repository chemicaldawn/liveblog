from fastapi import FastAPI, Response, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from htpy import div, h1, pre, html, head, body, link, pre, form, button, input, textarea, select, option, p, script
import database
import authorization
import random
from datetime import datetime
from typing import Annotated

app = FastAPI()
key = authorization.get_key()
app.mount("/static", StaticFiles(directory="static"), name="static")

def template(content):
    return str(html[
        head[
            link(href="/static/style.css?v=1.2", rel="stylesheet"),
            script(src="/static/script.js"),
            link(rel="preconnect", href="https://fonts.googleapis.com"),
            link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=True),
            link(href="https://fonts.googleapis.com/css2?family=Literata:ital,wght@0,400;0,700;1,400;1,700&display=swap", rel="stylesheet"),
            link(href="https://fonts.googleapis.com/css2?family=Ubuntu+Mono:ital,wght@0,400;0,700;1,400;1,700&display=swap", rel="stylesheet")
        ],
        body(onload="")[
            div(style="display: flex; flex-direction: row; gap: 0.5rem")[
                h1["dawnstream"],
                h1(style="color: rgb(50,50,50)")["v0.3"]
            ],
            content
        ]
    ])

def dtime(date):
    date = date.split(" ")
    cdate = date[0].split("-")
    time = date[1].split(":")
    return datetime(int(cdate[0]),int(cdate[1]),int(cdate[2]),int(time[0]),int(time[1]),int(time[2]))

def dstring(date : str):
    dt = dtime(date)
    if (dt.date() == datetime.now().date()):
        return f"{dt:%I:%M %p}".lower()
    return f"{dt:%I:%M %p, %b %d %Y}".lower()

def blog():
    return template(div[
        [
            div(class_=f"entry {item[1]}")[
                p(class_=f"timestamp")[
                    dstring(item[0][:19])
                ],
                pre(class_="content")[
                    item[2].lower()
                ],
            ] for item in reversed(database.get_history())
        ]
    
    ])

def login():
    return template(div[
        form(method="post", action="/authenticate")[
            div(".field")[
                input(id="key", name="key", required=True),
            ],
            button(type="submit")["submit"],
        ]
    ])

def console():
    return template(div[
        form(method="post", action="/post")[
            div(".field")[
                textarea(id="content", name="content", required=True),
                select(name="meta", id="meta", required=True)[
                    option(value="text")["text"],
                    option(value="substance")["food"],
                    option(value="substance")["substance"]
                ]
            ],
            button(type="submit")["submit"],
        ]
    ])

@app.get("/", response_class = HTMLResponse)
def serve_blog():
    return blog()

@app.get("/login", response_class = HTMLResponse)
def serve_login():
    return login()

@app.get("/console", response_class = HTMLResponse)
def serve_console(request: Request):
    if request.cookies.get("session") is None:
        return
    val = int(request.cookies.get("session"))
    if (database.session_verify(val)):
        return console()

@app.post("/post", response_class = HTMLResponse)
async def post_blog(content: Annotated[str, Form()], meta: Annotated[str, Form()], request: Request):
    if request.cookies.get("session") is None:
        return
    val = int(request.cookies.get("session"))
    if (database.session_verify(val)):
        database.blog_commit(content, meta)
        return blog()

@app.post("/authenticate", response_class = HTMLResponse)
async def authenticate(request: Request, response: Response):
    att_key = (await request.body()).decode("utf-8")
    if ("key=" + key) == att_key:
        val = random.getrandbits(128)
        response.set_cookie(key="session", value=val, max_age=3600 * 192)
        database.session_commit(val)
        return console()
    else:
        return blog()
    