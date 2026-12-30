"""`agy acp` against a small fake server, so no test needs agy or a Google account."""

import asyncio
import dataclasses
import json
import sys
from pathlib import Path

import pytest

from gemini_pro_mcp import acp, agy
from gemini_pro_mcp.config import Settings

FAKE = r"""
import json, sys
script = json.loads(sys.argv[1])
prompts = 0
def send(message):
    print(json.dumps({"jsonrpc": "2.0", **message}), flush=True)
def update(**fields):
    send({"method": "session/update", "params": {"sessionId": "s1", "update": fields}})
def say(text):
    update(sessionUpdate="agent_message_chunk", content={"type": "text", "text": text})
for line in sys.stdin:
    m = json.loads(line)
    method, params = m.get("method"), m.get("params")
    with open(script["log"], "a", encoding="utf-8") as f:
        f.write(json.dumps([method, params]) + "\n")
    if method in script.get("errors", {}):
        send({"id": m["id"], "error": script["errors"][method]})
    elif method == "initialize":
        info = {"name": "fake", "version": script.get("version", "1.6.6")}
        send({"id": m["id"], "result": {"agentInfo": info}})
    elif method == "session/new":
        send({"id": m["id"], "result": {"sessionId": "s1"}})
    elif method == "session/prompt":
        steps = script["turns"][prompts]
        prompts += 1
        for step in steps:
            if "say" in step:
                say(step["say"])
                continue
            tool = {"toolCallId": step["path"], "kind": step["kind"],
                    "locations": [{"path": step["path"]}]}
            update(sessionUpdate="tool_call", status="in_progress", **tool)
            allowed = True
            if step.get("asks", True):
                options = [{"optionId": "yes", "kind": "allow_once"},
                           {"optionId": "no", "kind": "reject_once"}]
                send({"id": 900, "method": "session/request_permission",
                      "params": {"toolCall": tool, "options": options}})
                answer = json.loads(sys.stdin.readline())["result"]["outcome"]
                allowed = answer["optionId"] == "yes"
            update(sessionUpdate="tool_call_update", toolCallId=step["path"],
                   status="completed" if allowed else "failed")
            if not allowed:
                break
        send({"id": m["id"], "result": {"stopReason": "end_turn", "usage": {"totalTokens": 5}}})
    else:
        send({"id": m["id"], "result": {}})
"""


@pytest.fixture
def fake(tmp_path, monkeypatch):
    """Returns run(turns, ...), which sends one request to a fake `agy acp`."""
    log = tmp_path / "log.jsonl"
    folder = tmp_path / "project"
    folder.mkdir()
    settings = dataclasses.replace(
        Settings.from_env(),
        agy_path="agy",
        agy_model=None,
        agy_acp=True,
        agy_profile_dir=tmp_path / "profile",
        agy_timeout=20,
    )
    script = {"log": str(log), "turns": []}
    start = asyncio.create_subprocess_exec
    started = []

    async def start_fake(*args, **kwargs):
        if args[0] != "agy":  # taskkill
            return await start(*args, **kwargs)
        started.append(args)
        return await start(sys.executable, "-c", FAKE, json.dumps(script), **kwargs)

    monkeypatch.setattr(asyncio, "create_subprocess_exec", start_fake)
    monkeypatch.setattr(acp, "_broken", {})
    monkeypatch.setattr(acp, "USER_SETTINGS", tmp_path / "none.json")

    class Fake:
        def __init__(self):
            self.settings, self.folder, self.script = settings, folder, script
            self.started = started

        async def run(self, *turns, **kwargs):
            script["turns"] = list(turns)
            return await acp.ask(settings, "hi", cwd=folder, add_dirs=[], **kwargs)

        def calls(self, method):
            lines = [json.loads(line) for line in log.read_text("utf-8").splitlines()]
            return [params for name, params in lines if name == method]

    return Fake()


def test_settings_keep_the_model_but_no_permissions_of_the_user(tmp_path):
    user = tmp_path / "user.json"
    mine = {
        "model": "Gemini X",
        "toolPermission": "always-proceed",
        "agentMode": "auto",
        "allowNonWorkspaceAccess": True,
        "permissions": {"allow": ["write_file(*)", "command(*)"]},
    }
    user.write_text(json.dumps(mine), encoding="utf-8-sig")
    acp.write_settings(tmp_path / "p", user)
    written = json.loads((tmp_path / "p" / "antigravity-cli" / "settings.json").read_text())
    assert written == {"model": "Gemini X", "permissions": acp.RULES}


@pytest.mark.parametrize("text", ["", "{broken", "[1]"])
def test_settings_are_written_when_the_users_file_is_unusable(tmp_path, text):
    user = tmp_path / "user.json"
    user.write_text(text)
    acp.write_settings(tmp_path / "p", user)
    acp.write_settings(tmp_path / "p", user)  # unchanged: nothing to replace
    folder = tmp_path / "p" / "antigravity-cli"
    assert json.loads((folder / "settings.json").read_text()) == {"permissions": acp.RULES}
    assert [f.name for f in folder.iterdir()] == ["settings.json"]


def test_parse_version():
    assert acp.parse_version("1.6.6") == (1, 6, 6)
    assert acp.parse_version("1.10.0-beta") > acp.MIN_VERSION
    assert acp.parse_version(None) == acp.parse_version("dev") == (0, 0, 0)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows paths")
def test_to_path_reads_both_windows_forms():
    assert acp.to_path("/C:/a/b.txt", Path("D:/x")) == Path("C:/a/b.txt")
    assert acp.to_path("C:\\a\\b.txt", Path("D:/x")) == Path("C:/a/b.txt")


async def test_answers_and_passes_the_options(fake):
    result = await fake.run([{"say": "o"}, {"say": "k"}], model="m-low", effort="high")
    assert (result.response, result.conversation_id, result.notice) == ("ok", "s1", "")
    assert result.usage == {"totalTokens": 5} and result.duration_seconds > 0
    assert "--sandbox" in fake.started[0]
    profile = fake.started[0][fake.started[0].index("--gemini-dir") + 1]
    assert profile == str(fake.settings.agy_profile_dir)
    options = [(c["configId"], c["value"]) for c in fake.calls("session/set_config_option")]
    assert options == [("model", "m-low"), ("thought_level", "high")]
    assert fake.calls("session/set_mode")[0]["modeId"] == "default"


async def test_continues_a_conversation(fake):
    result = await fake.run([{"say": "31"}], conversation_id="old")
    assert result.conversation_id == "old"
    assert fake.calls("session/resume")[0]["sessionId"] == "old" and not fake.calls("session/new")


async def test_reads_only_inside_the_folder(fake):
    inside, outside = str(fake.folder / "a.txt"), str(fake.folder.parent / "secret.txt")
    denied = [{"kind": "read", "path": inside}, {"kind": "read", "path": outside}]
    result = await fake.run(denied, [{"say": "a says hi"}])
    assert result.response == "a says hi"
    follow_up = fake.calls("session/prompt")[1]["prompt"][0]["text"]
    assert "Access was denied" in follow_up and "secret.txt" in follow_up
    assert "a.txt" not in follow_up


async def test_dot_dot_does_not_leave_the_folder(fake):
    path = str(fake.folder / ".." / "secret.txt")
    await fake.run([{"kind": "read", "path": path}], [{"say": "no"}])
    assert len(fake.calls("session/prompt")) == 2


async def test_read_only_requests_cannot_write(fake):
    write = [{"kind": "edit", "path": str(fake.folder / "a.txt")}]
    result = await fake.run(write, [{"say": "not allowed"}])
    assert result.response == "not allowed"
    assert "can't change any file" in fake.calls("session/prompt")[1]["prompt"][0]["text"]


async def test_edits_stay_in_the_folder(fake):
    write = {"kind": "edit", "path": str(fake.folder / "a.txt")}
    outside = {"kind": "edit", "path": str(fake.folder.parent / "b.txt")}
    result = await fake.run([write, {"say": "done"}], edit=True)
    assert result.response == "done" and len(fake.calls("session/prompt")) == 1
    assert fake.calls("session/set_mode")[0]["modeId"] == "accept-edits"
    await fake.run([outside], [{"say": "denied"}], edit=True)
    assert len(fake.calls("session/prompt")) == 3


async def test_gives_up_after_repeated_denials(fake):
    outside = [{"kind": "read", "path": str(fake.folder.parent / "b.txt")}]
    result = await fake.run(outside, outside, outside)
    assert result.response == "" and "access denied" in result.notice


@pytest.mark.parametrize("kind", ["edit", "execute"])
async def test_stops_when_agy_acts_without_asking(fake, kind):
    path = str(fake.folder.parent / "b.txt")
    with pytest.raises(agy.AgyError, match="without permission"):
        await fake.run([{"kind": kind, "path": path, "asks": False}], edit=True)


async def test_an_old_agy_is_tried_only_once(fake):
    fake.script["version"] = "1.6.1"
    for _ in range(2):
        with pytest.raises(acp.AcpUnavailable, match="older than 1.6.6"):
            await fake.run([])
    assert len(fake.started) == 1


async def test_an_unknown_conversation_does_not_disable_acp(fake):
    fake.script["errors"] = {"session/resume": {"code": -32603, "message": "no such"}}
    with pytest.raises(acp.AcpUnavailable, match="no such"):
        await fake.run([], conversation_id="from-print-mode")
    fake.script["errors"] = {}
    assert (await fake.run([{"say": "ok"}])).response == "ok"


async def test_a_missing_sign_in_and_a_failed_prompt(fake):
    fake.script["errors"] = {"session/prompt": {"code": -32000, "message": "auth"}}
    with pytest.raises(acp.AcpUnavailable, match="not signed in"):
        await fake.run([])
    fake.script["errors"] = {"session/prompt": {"code": -32603, "message": "quota reached"}}
    with pytest.raises(agy.AgyError, match="quota reached"):
        await fake.run([])


async def test_agy_ask_uses_acp_and_falls_back_to_print_mode(fake, monkeypatch, capsys):
    printed = []

    async def fake_print(args, cwd, timeout):
        printed.append(args)
        return json.dumps({"status": "SUCCESS", "response": "printed"}), ""

    monkeypatch.setattr(agy, "run_agy_capture", fake_print)
    fake.script["turns"] = [[{"say": "fast"}]]
    assert (await agy.ask(fake.settings, "hi")).response == "fast" and not printed
    # The user's own agents are in the user's agy settings, which acp doesn't load.
    assert (await agy.ask(fake.settings, "hi", agent="reviewer")).response == "printed"
    off = dataclasses.replace(fake.settings, agy_acp=False)
    assert (await agy.ask(off, "hi")).response == "printed"
    assert len(fake.started) == 1
    fake.script["version"] = "1.5.0"
    assert (await agy.ask(fake.settings, "hi")).response == "printed"
    assert "print mode (agy 1.5.0 is older" in capsys.readouterr().err


def test_acp_is_on_unless_switched_off(monkeypatch):
    assert not Settings.from_env().agy_acp  # conftest.py
    monkeypatch.delenv("GEMINI_PRO_AGY_ACP")
    assert Settings.from_env().agy_acp
