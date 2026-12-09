import sqlite3
from os import path
from datetime import datetime

blog = sqlite3.connect("blog.db", check_same_thread=False)
session = sqlite3.connect("session.db", check_same_thread=False)

try: blog.execute("CREATE TABLE blog(date, meta, content, file)")
except: pass
blog.commit()

try: session.execute("CREATE TABLE session(id)")
except: pass
session.commit()

try: session.execute("CREATE TABLE replies(date, content)")
except: pass
session.commit()

def blog_commit(content : str, meta: str, filename: str):
    blog.execute(f"INSERT INTO blog VALUES (\"{datetime.now()}\", \"{meta}\", \"{content.replace("\"","'")}\", \"{filename}\")")
    blog.commit()

def get_history():
    req = blog.execute("SELECT date, meta, content FROM blog")
    return req.fetchall()

def session_commit(id: int):
    session.execute(f"INSERT INTO session VALUES ('{str(id)}')")
    session.commit()

def session_verify(id):
    req = session.execute("SELECT id FROM session")
    ids = req.fetchall()
    if (str(id),) in ids:
        return True
    return False