"""Login for the review screen. Only people you have added can sign in.

Add a person or change their password:  python auth.py
Passwords are never stored, only a salted one-way code made from each one.
The codes are kept in .streamlit/secrets.toml, which must never be shared.
"""
import getpass, hashlib, hmac, os, re, tomllib
from pathlib import Path

SECRETS = Path(__file__).parent / ".streamlit" / "secrets.toml"


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    code = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 600_000)
    return f"{salt.hex()}${code.hex()}"


def check_password(users, name, password):
    """users is {name: stored code}. True only for a known name with the right password."""
    stored = users.get(name)
    if not stored or "$" not in stored:
        return False
    salt = bytes.fromhex(stored.split("$")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def save_user(name, password, path=SECRETS):
    """Add the person, or replace their password. Other settings in the file are kept."""
    path.parent.mkdir(exist_ok=True)
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    if "[users]" not in lines:
        lines.append("[users]")
    start = lines.index("[users]") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("[")), len(lines))
    others = [x for x in lines[start:end] if x.split("=")[0].strip() != name]
    lines[start:end] = others + [f'{name} = "{hash_password(password)}"']
    text = "\n".join(lines) + "\n"
    tomllib.loads(text)  # never save a file that cannot be read back
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    name = input("User name (letters and numbers): ").strip().lower()
    if not re.fullmatch(r"[a-z0-9_-]+", name):
        raise SystemExit("Use letters, numbers, - or _ only.")
    password = getpass.getpass("Password, at least 10 characters (not shown as you type): ")
    if len(password) < 10:
        raise SystemExit("Too short. Nothing was saved.")
    if getpass.getpass("Type it again: ") != password:
        raise SystemExit("They do not match. Nothing was saved.")
    save_user(name, password)
    print(f"Saved. {name} can now sign in. Restart the review screen.")
