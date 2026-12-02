from fastapi import FastAPI, Response, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from htpy import body, h1, head, html, div, li, title, ul, p, form, label, input, button, style, link
import database
import authorization
import random

app = FastAPI()
key = authorization.get_key()
app.mount("/static", StaticFiles(directory="static"), name="static")

def template(content):
    return str(html[
        head[
            link(href="/static/style.css", rel="stylesheet"),
            link(rel="preconnect", href="https://fonts.googleapis.com"),
            link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=True),
            link(href="https://fonts.googleapis.com/css2?family=Ubuntu+Mono:ital,wght@0,400;0,700;1,400;1,700&display=swap", rel="stylesheet")
        ],
        body[
            content
        ]
    ])

def blog():
    return div[
        h1["dawnstream console"],
        p[
            [div(class_="entry")[p(class_="timestamp")[item[0][:19]], p(class_="content")[item[1]]] for item in reversed(database.get_history())]
        ]
    ]

@app.get("/", response_class = HTMLResponse)
def serve_blog():
    return template(blog())

@app.get("/login", response_class = HTMLResponse)
def serve_login():
    return template(div[
        form(method="post", action="/authenticate")[
            div(".field")[
                label(for_="key")["secret key"],
                input(id="key", name="key", required=True),
            ],
            button(type="submit")["submit"],
        ]
    ])

@app.get("/console", response_class = HTMLResponse)
def serve_login():
    return template(div[
        form(method="post", action="/post")[
            div(".field")[
                label(for_="content")["content"],
                input(id="content", name="content", required=True),
            ],
            button(type="submit")["submit"],
        ]
    ])

@app.post("/post")
async def post_blog(request: Request):
    val = int(request.cookies.get("session"))
    if (database.session_verify(val)):
        content = (await request.body()).decode("utf-8")[8:]
        print(content)
        database.blog_commit(content)

@app.post("/authenticate")
async def authenticate(request: Request, response: Response):
    att_key = (await request.body()).decode("utf-8")
    if ("key=" + key) == att_key:
        val = random.getrandbits(128)
        response.set_cookie(key="session", value=val, max_age=3600 * 192)
        database.session_commit(val)
        return {"message": "authentication successful"}
    