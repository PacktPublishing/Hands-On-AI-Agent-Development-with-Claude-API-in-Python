"""Your first call from the new environment. The key is read from .env / the environment, never from code."""
import argparse
import os
import sys

import anthropic
from dotenv import load_dotenv

MODEL = "claude-haiku-5-5"


def make_client(fake=False):
    if fake:
        import fake_claude as f
        return f.fake_client([f.message([f.thinking(), f.text("Hello! Your environment is working.")],
                                        input_tokens=14, output_tokens=40)])
    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set. Run: python check_env.py")
    return anthropic.Anthropic()


def say_hello(client):
    msg = client.messages.create(model=MODEL, max_tokens=256,
                                 messages=[{"role": "user", "content": "Say hello in one short sentence."}])
    return "".join(b.text for b in msg.content if b.type == "text"), msg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true")
    text, msg = say_hello(make_client(ap.parse_args().fake))
    print(text)
    print(f"model={msg.model}  input_tokens={msg.usage.input_tokens}  output_tokens={msg.usage.output_tokens}")
