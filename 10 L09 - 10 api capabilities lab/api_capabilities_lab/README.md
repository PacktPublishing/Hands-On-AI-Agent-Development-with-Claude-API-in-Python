# Lab: API Capabilities

Offline lab. No API key and no network: you compute cost from a usage
dict (or a Messages API usage object) using a dated price table. This is
the same arithmetic as the lecture demo `cost_shapes.py`.

## Setup (Ubuntu terminal)
    cd api_capabilities_lab
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Your job
Open `cost_shapes.py` and finish the three TODO functions:
1. `request_cost(model, usage, batch=False)`: dollars for one call. Thinking
   tokens are billed as output. Cache reads use the cache_read price (a
   fraction of input). Batch is 50% off the whole bill.
2. `output_share(model, usage)`: the fraction of the bill that is output
   (including thinking).
3. `job_shape(model, usage)`: `"output-heavy"` or `"input-heavy"`.

## Check your work
    python3 -m pytest -q             # 9 tests; they fail until the TODOs are done
    python3 cost_shapes.py           # input-heavy vs output-heavy jobs, Batch, cache, thinking

Stuck? See `HINTS.txt`.
