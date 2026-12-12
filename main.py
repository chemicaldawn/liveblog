from fastapi import FastAPI, Response, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from json import load
from htpy import div, h1, pre, html, head, body, link, pre, form, button, input, textarea, select, option, p, script, img, style
import database
import authorization
import random
from datetime import datetime
from typing import Annotated
import starlette.status as status
from itertools import pairwise
import math

app = FastAPI()
key = authorization.get_key()
app.mount("/static", StaticFiles(directory="static"), name="static")

config = load(open("config.json","r"))

def template(content):
    return str(html[
        head[
            link(href=f"/static/style.css?v={config["version"]}", rel="stylesheet"),
            script(src="/static/script.js"),
            style()[
                f"""
                * {{
                    font-family: {config["font-serif"]};
                }}

                .monospace {{
                    font-family: {config["font-mono"]};
                }}
                """
            ],
            link(rel="preconnect", href="https://fonts.googleapis.com"),
            link(rel="preconnect", href="https://fonts.gstatic.com", crossorigin=True),
            *[link(href=f"https://fonts.googleapis.com/css2?family={ff}:ital,wght@0,400;0,700;0,1000;1,400;1,700&display=swap", rel="stylesheet") for ff in config["fonts"]]
        ],
        body(onload="")[
            div(id="header", class_="monospace", style="display: flex; flex-direction: row; gap: 2vh")[
                h1(class_="monospace")[config["title"]],
                h1(id="version", class_="monospace")[f"u{config["version"]}"]
            ],
            div(id="content")[
                content
            ]
        ]
    ])

def interpolate(entries : list):
    to_return = []
    for a, b in pairwise(entries):
        to_return.append(a)
        d1 = dtime(a[0][:19])
        d2 = dtime(b[0][:19])

        diff = (d2 - d1).total_seconds()
        to_return.append(f"joiner-{diff}")

    to_return.append(entries[-1])
    return to_return

def time_transform(diff):
    diff = float(max(0, diff - 3600))
    diff /= 560
    diff += 1
    return math.log(diff, 2) + 1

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
                div(class_="bar")[
                    div(class_="light"),
                    p(class_=f"timestamp monospace")[
                        dstring(item[0][:19])
                    ],
                ],
                pre(class_="content")[
                    item[2].lower()
                ],
            ] if type(item) == tuple 
              else div(class_="joiner", style=f"height: {time_transform(float(item.split("-")[1]))}vh") 
             for item in reversed(interpolate(database.get_history()))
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
                input(name="file", type="file"),
                select(name="meta", id="meta", required=True)[
                    option(value="amazing")["amazing"],
                    option(value="good")["good"],
                    option(value="mediumgood")["mediumgood"],
                    option(value="medium")["medium"],
                    option(value="mediumbad")["mediumbad"],
                    option(value="bad")["bad"],
                    option(value="terrible")["terrible"],
                    option(value="confused")["confused"]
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
        database.blog_commit(content, meta, "")
        return RedirectResponse("/", status_code=status.HTTP_302_FOUND)

@app.post("/authenticate", response_class = HTMLResponse)
async def authenticate(request: Request):
    att_key = (await request.body()).decode("utf-8")
    if ("key=" + key) == att_key:
        val = random.getrandbits(128)
        database.session_commit(val)
        response = RedirectResponse("/console", status_code=status.HTTP_302_FOUND)
        response.set_cookie(key="session", value=val, max_age=3600 * 192)
        return response
    else:
        return RedirectResponse("/", status_code=status.HTTP_302_FOUND)
    