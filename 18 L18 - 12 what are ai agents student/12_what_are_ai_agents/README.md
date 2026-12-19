# What are AI Agents — lecture code

Claude API in Python: Build AI Agents and RAG Apps (Udemy 6004036). `anthropic==2.12.0`, model `claude-haiku-5-5`.

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-XXXX            # placeholder: set your real key off camera
python agent_loop.py                            # live agent: 2 tools, bounded loop
python agent_loop.py --fake [--max-steps 2]     # offline; --max-steps 2 shows the honest partial answer
pytest -q                                       # 5 offline tests
```
`exercise/`: write the agent loop yourself against a fake Claude (7 tests).
