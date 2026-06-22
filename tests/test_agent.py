from agentcli.agent import Agent, parse_tool_call
from agentcli.providers import LanguageModel


def test_parse_plain_text_is_none():
    assert parse_tool_call("here is the answer") is None


def test_parse_valid_tool_call():
    call = parse_tool_call('{"tool_name": "calculator", "parameters": {"expression": "1+1"}}')
    assert call is not None
    assert call.name == "calculator"
    assert call.parameters == {"expression": "1+1"}


def test_parse_unknown_tool_is_none():
    assert parse_tool_call('{"tool_name": "ghost", "parameters": {}}') is None


def test_parse_fenced_json():
    text = '```json\n{"tool_name": "list_dir", "parameters": {"path": "."}}\n```'
    call = parse_tool_call(text)
    assert call is not None
    assert call.name == "list_dir"


class ScriptedProvider(LanguageModel):
    """Returns a queued list of replies, one per call."""

    def __init__(self, replies):
        super().__init__("scripted/test")
        self.replies = list(replies)
        self.calls = 0

    def get_completion(self, system, messages):
        self.calls += 1
        return self.replies.pop(0)


def test_agent_runs_tool_then_answers():
    provider = ScriptedProvider(
        [
            '{"tool_name": "calculator", "parameters": {"expression": "21 * 2"}}',
            "The answer is 42.",
        ]
    )
    agent = Agent(provider, system="sys", verbose=False)
    answer = agent.send("what is 21 times 2?")
    assert answer == "The answer is 42."
    assert provider.calls == 2
    # user, assistant(toolcall), user(tool result), assistant(final)
    assert len(agent.history) == 4
    assert "TOOL RESULT (calculator)" in agent.history[2]["content"]


def test_agent_direct_answer_no_tool():
    provider = ScriptedProvider(["just a plain answer"])
    agent = Agent(provider, system="sys", verbose=False)
    assert agent.send("hi") == "just a plain answer"
    assert provider.calls == 1


def test_agent_respects_step_budget():
    loop_call = '{"tool_name": "calculator", "parameters": {"expression": "1+1"}}'
    provider = ScriptedProvider([loop_call] * 2 + ["forced final answer"])
    agent = Agent(provider, system="sys", max_steps=2, verbose=False)
    answer = agent.send("loop please")
    assert answer == "forced final answer"
