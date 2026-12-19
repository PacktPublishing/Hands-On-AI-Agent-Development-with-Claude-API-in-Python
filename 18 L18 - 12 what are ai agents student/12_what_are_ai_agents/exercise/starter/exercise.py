"""Starter: the agent loop. Fill in the TODO, then run:  python ../evaluate.py starter"""


def agent_loop(call_model, run_tool, question, max_steps=5):
    messages = [{"role": "user", "content": question}]
    # TODO: loop at most max_steps times:
    #   response = call_model(messages)
    #   end_turn -> return the text; tool_use -> run every tool, append results in ONE user turn
    #   anything else -> "Stopped early ..."
    # after the loop -> "Stopped after ..."
    raise NotImplementedError
