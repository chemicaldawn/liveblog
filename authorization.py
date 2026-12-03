def get_key():
    with open(".env","r") as f:
        return str(f.read()).strip()