"""Solution: a key checker that can't leak your key. Standard library only."""


def parse_env_line(line):
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
        return None
    if line.startswith("export "):
        line = line[len("export "):]
    name, value = line.split("=", 1)
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1]
    return name.strip(), value


def key_status(value):
    if not value:
        return "missing"
    if "XXXX" in value:
        return "placeholder"
    if value != value.strip():
        return "whitespace"
    return "ok"


def safe_report(name, value):
    return f"{name}: {key_status(value)}"     # built only from the status, never from the value


def gitignore_covers_env(text):
    return any(line.strip() in (".env", "/.env") for line in text.splitlines())
