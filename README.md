# agentcli

A small, tool-using LLM agent that runs in your terminal. One agent loop, a
pluggable provider layer (OpenAI or Anthropic), and a handful of local tools.

The design goal is to keep the provider surface identical across vendors: the
conversation transcript only uses `user`/`assistant` roles, and the system
prompt is passed separately, so swapping `openai/...` for `anthropic/...`
changes nothing else.

## Install

```bash
git clone https://github.com/theonlypal/personal-project.git
cd personal-project
pip install -r requirements.txt
```

## Configure

Set whichever key matches the provider you want:

```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...
```

A `.env` file is also picked up if `python-dotenv` is installed. See
[`.env.example`](.env.example).

## Run

```bash
python -m agentcli --model openai/gpt-5.2
python -m agentcli --model anthropic/claude-opus-4-6
```

```
agentcli — model: openai/gpt-5.2. Type 'exit' to quit.
> what is 144 * 12, and list the files here?
[tool] calculator({'expression': '144 * 12'})
[result] 1728
[tool] list_dir({'path': '.'})
[result] README.md ...

144 * 12 is 1728. The current directory contains: README.md, agentcli/, ...
```

Flags: `--max-steps N` (tool calls per turn before a final answer is forced),
`--quiet` (hide tool traces).

## Tools

| tool | purpose |
|---|---|
| `calculator` | safe arithmetic via `ast` (no `eval`) |
| `read_file` | read a local file (length-capped) |
| `list_dir` | list a directory |
| `http_get` | fetch an http(s) URL (stdlib only) |

## How it works

```
user turn
  -> provider.get_completion(system, history)
  -> reply is JSON tool call?  yes -> run tool, append result, loop
                               no  -> final answer
```

Tool calls use a plain JSON protocol rather than vendor-native function
calling, which keeps the loop provider-agnostic. The step budget guarantees a
turn always terminates.

## Adding a tool

1. Write a function returning a `str` in `agentcli/tools/`.
2. Register it in `agentcli/tools/registry.py` (`AVAILABLE_TOOLS` and
   `TOOL_DEFINITIONS`).

## Adding a provider

Subclass `LanguageModel` in `agentcli/providers/`, implement
`get_completion(system, messages)`, and register it in
`agentcli/providers/factory.py`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

The suite is fully offline — providers import their SDKs lazily, so the agent
loop, registry, and factory are tested without network or API keys.

## License

MIT
