"""Demo 1: stream a reply token by token and measure time to first token."""
import argparse
import time

from common import MODEL, cost_usd, make_client

PROMPT = "In three short bullet points, why should a chat app stream Claude's replies?"


def stream_answer(client, prompt: str = PROMPT, out=print):
    start = time.perf_counter()
    first = None
    with client.messages.stream(model=MODEL, max_tokens=300,
                                messages=[{"role": "user", "content": prompt}]) as stream:
        for chunk in stream.text_stream:
            if first is None:
                first = time.perf_counter() - start
            out(chunk, end="", flush=True)
        final = stream.get_final_message()   # full Message: content, stop_reason, usage
    total = time.perf_counter() - start
    return final, first or total, total


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fake", action="store_true", help="offline dry run, no API key")
    args = ap.parse_args()
    msg, ttft, total = stream_answer(make_client(args.fake))
    print("\n")
    print(f"time to first token: {ttft:.2f}s   total: {total:.2f}s")
    print(f"stop_reason={msg.stop_reason}  input_tokens={msg.usage.input_tokens}  "
          f"output_tokens={msg.usage.output_tokens}  cost=${cost_usd(MODEL, msg.usage):.6f}")
