"""Three small, deterministic tools (fictional data, no network) + an allowlisted runner."""
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout

WEATHER = {"paris": ("light rain", 11), "tokyo": ("clear", 16), "nairobi": ("sunny", 24), "lima": ("overcast", 18)}
UTC_OFFSET = {"paris": 1, "tokyo": 9, "nairobi": 3, "lima": -5}

TOOLS = [
    {"name": "get_weather", "description": "Current weather for a city. Returns conditions and temperature in C.",
     "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}},
    {"name": "get_local_time", "description": "UTC offset (hours) for a city.",
     "input_schema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}},
    {"name": "get_flight_status", "description": "Status of a flight number. Can be slow.",
     "input_schema": {"type": "object", "properties": {"flight": {"type": "string"}}, "required": ["flight"]}},
]

FAIL = set()          # cities that should fail (demo: --fail tokyo)
SLOW_SECONDS = 3.0    # get_flight_status sleeps this long


def get_weather(city: str) -> str:
    key = city.strip().lower()
    if key in FAIL:
        raise ConnectionError(f"weather service unavailable for {city}")
    if key not in WEATHER:
        raise KeyError(f"unknown city: {city}")
    cond, temp = WEATHER[key]
    return f"{city}: {cond}, {temp} C"


def get_local_time(city: str) -> str:
    key = city.strip().lower()
    if key not in UTC_OFFSET:
        raise KeyError(f"unknown city: {city}")
    return f"{city}: UTC{UTC_OFFSET[key]:+d}"


def get_flight_status(flight: str) -> str:
    time.sleep(SLOW_SECONDS)
    return f"{flight}: on time"


ALLOWED = {"get_weather": get_weather, "get_local_time": get_local_time, "get_flight_status": get_flight_status}


def run_one(block, timeout_s: float = 2.0) -> dict:
    """Run ONE tool_use block. Never raises: every failure becomes is_error=True."""
    name, tid, args = block["name"], block["id"], block["input"]
    if name not in ALLOWED:
        return {"type": "tool_result", "tool_use_id": tid, "is_error": True,
                "content": f"Tool {name!r} is not allowed."}
    pool = ThreadPoolExecutor(max_workers=1)
    try:
        out = pool.submit(ALLOWED[name], **args).result(timeout=timeout_s)
        return {"type": "tool_result", "tool_use_id": tid, "content": out}
    except FutureTimeout:
        return {"type": "tool_result", "tool_use_id": tid, "is_error": True,
                "content": f"{name} timed out after {timeout_s:.0f}s. Tell the user it's unavailable; don't guess."}
    except Exception as e:  # noqa: BLE001 - we report every failure to the model
        return {"type": "tool_result", "tool_use_id": tid, "is_error": True,
                "content": f"{name} failed: {e}. Don't guess the value."}
    finally:
        pool.shutdown(wait=False)


def run_all(blocks, timeout_s: float = 2.0) -> list:
    """Run every tool_use block IN PARALLEL; return results in the same order as the calls."""
    if not blocks:
        return []
    with ThreadPoolExecutor(max_workers=len(blocks)) as pool:
        return list(pool.map(lambda b: run_one(b, timeout_s), blocks))
