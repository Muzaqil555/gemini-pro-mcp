"""Gemini through `agy acp`, the Antigravity CLI's server for editors (ACP).

`agy --print` starts every MCP server in the user's agy config before each request and
waits for them, although these requests can't use them (google-antigravity/
antigravity-cli#2355). With many servers, a one-word answer can take over a minute.

`agy acp` accepts `--gemini-dir`, so it can run with a settings folder of its own that
has no MCP servers. The sign-in stays in the system keyring, where agy reads it itself.

`agy acp` has no `--settings` flag, and its modes don't keep Gemini inside a folder: in
tests, "default" mode wrote files without asking and "accept-edits" wrote outside the
working folder. The settings folder therefore has rules that make agy ask before every
file read and write, and `Session.permits` answers. Whatever can't be done this way
raises AcpUnavailable before the prompt is sent, and the caller uses print mode.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

from .agy import AgyError, AgyResult, stop_process_tree
from .config import Settings

# The version these rules were tested with. Older ones use print mode: before 1.6.2 an
# allow rule could override an "ask" rule, and before 1.5.30 `agy acp` ignored rules.
MIN_VERSION = (1, 6, 6)

RULES = {
    "deny": ["mcp(*)", "command(*)"],
    "ask": ["read_file(*)", "write_file(*)"],
}

# Keys taken over from the user's own agy settings: which model answers, and how it is
# paid for. Anything about permissions or modes is left out on purpose.
SHARED_KEYS = ("model", "modelProvider", "gcp", "customModelsConfig", "useG1Credits")
USER_SETTINGS = Path.home() / ".gemini" / "antigravity-cli" / "settings.json"

START_TIMEOUT = 60.0  # the first start fills the new settings folder and is the slowest
MAX_FOLLOW_UPS = 2
LINE_LIMIT = 64 * 1024 * 1024  # one message holds a whole file diff
AUTH_REQUIRED = -32000
WRITES = ("edit", "delete", "move")

_broken: dict[str, str] = {}  # agy path -> why `agy acp` doesn't work with it


class AcpUnavailable(RuntimeError):
    """`agy acp` can't take this request; nothing was sent to Gemini.

    `lasting` means that later requests would fail the same way.
    """

    def __init__(self, message: str, lasting: bool = False):
        super().__init__(message)
        self.lasting = lasting


def write_settings(profile: Path, user_settings: Path | None = None) -> None:
    """Writes the settings `agy acp` runs with: the permission rules and SHARED_KEYS."""
    try:
        text = (user_settings or USER_SETTINGS).read_text(encoding="utf-8-sig")
        user = json.loads(text)
    except (OSError, ValueError):
        user = {}
    if not isinstance(user, dict):
        user = {}
    wanted = {key: user[key] for key in SHARED_KEYS if key in user}
    wanted["permissions"] = RULES
    path = profile / "antigravity-cli" / "settings.json"
    content = json.dumps(wanted, indent=2)
    try:
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix="settings-", suffix=".tmp")
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as f:
                f.write(content)
            os.replace(temporary, path)
        except OSError:
            Path(temporary).unlink(missing_ok=True)
            raise
    except OSError as e:
        raise AcpUnavailable(f"could not write {path}: {e}") from e


def parse_version(text: object) -> tuple[int, ...]:
    match = re.match(r"(\d+)\.(\d+)\.(\d+)", str(text or ""))
    return tuple(int(part) for part in match.groups()) if match else (0, 0, 0)


def to_path(raw: str, cwd: Path) -> Path:
    """A path from agy, resolved. It writes Windows paths as C:\\x and as /C:/x."""
    if re.match(r"/[A-Za-z]:", raw):
        raw = raw[1:]
    return (cwd / raw).resolve()


class Session:
    """One `agy acp` process with one conversation."""

    def __init__(
        self, process: asyncio.subprocess.Process, cwd: Path, roots: list[Path], edit: bool
    ):
        self.process = process
        self.cwd = cwd.resolve()
        self.roots = [root.resolve() for root in roots]
        self.notes: Path | None = None  # agy's own folder for this conversation
        self.edit = edit
        self.text: list[str] = []
        self.denied: list[str] = []
        self._approved: set[str] = set()
        self._tools: dict[str, tuple[str, list[Path]]] = {}
        self._next_id = 0

    async def _send(self, message: dict) -> None:
        self.process.stdin.write((json.dumps({"jsonrpc": "2.0", **message}) + "\n").encode())
        await self.process.stdin.drain()

    async def call(self, method: str, params: dict) -> dict:
        """Sends a request, handles what arrives in the meantime, returns the response."""
        self._next_id += 1
        request_id = self._next_id
        await self._send({"id": request_id, "method": method, "params": params})
        while True:
            line = await self.process.stdout.readline()
            if not line:
                raise ConnectionError("agy acp closed the connection")
            try:
                message = json.loads(line)
            except ValueError:
                continue
            if not isinstance(message, dict):
                continue
            if "method" not in message:
                if message.get("id") == request_id:
                    return message
            elif message["method"] == "session/update":
                self._on_update(message.get("params", {}).get("update") or {})
            elif message["method"] == "session/request_permission":
                outcome = self._answer(message.get("params") or {})
                await self._send({"id": message["id"], "result": {"outcome": outcome}})
            elif "id" in message:
                error = {"code": -32601, "message": "Method not supported"}
                await self._send({"id": message["id"], "error": error})

    def permits(self, kind: str, paths: list[Path]) -> bool:
        """Whether Gemini may read (or, with `edit`, change) all of these paths."""
        if not paths:
            return False
        if kind == "read":
            allowed = [*self.roots, self.notes]
        elif kind in WRITES:
            allowed = [*(self.roots if self.edit else []), self.notes]
        else:
            return False
        return all(any(root and path.is_relative_to(root) for root in allowed) for path in paths)

    def _describe(self, tool: dict) -> tuple[str, list[Path]]:
        locations = tool.get("locations") or []
        paths = [to_path(str(loc["path"]), self.cwd) for loc in locations if loc.get("path")]
        return str(tool.get("kind") or ""), paths

    def _answer(self, params: dict) -> dict:
        tool = params.get("toolCall") or {}
        kind, paths = self._describe(tool)
        allowed = self.permits(kind, paths)
        if allowed:
            self._approved.add(str(tool.get("toolCallId")))
        else:
            self.denied.append(", ".join(map(str, paths)) or str(tool.get("title") or kind))
        wanted = "allow_once" if allowed else "reject_once"
        for option in params.get("options") or []:
            if option.get("kind") == wanted:
                return {"outcome": "selected", "optionId": option["optionId"]}
        return {"outcome": "cancelled"}

    def _on_update(self, update: dict) -> None:
        kind = update.get("sessionUpdate")
        if kind == "agent_message_chunk":
            self.text.append(str((update.get("content") or {}).get("text") or ""))
        elif kind in ("tool_call", "tool_call_update"):
            tool_id = str(update.get("toolCallId"))
            if kind == "tool_call":
                self._tools[tool_id] = self._describe(update)
                if self.text and self.text[-1] != "\n\n":
                    self.text.append("\n\n")
            if update.get("status") == "completed":
                self._check_completed(tool_id)

    def _check_completed(self, tool_id: str) -> None:
        """Stops the run if agy did something its rules should have asked about."""
        kind, paths = self._tools.get(tool_id, ("", []))
        if tool_id in self._approved or kind not in (*WRITES, "execute"):
            return
        if not self.permits(kind, paths):
            target = ", ".join(map(str, paths)) or "a command"
            raise AgyError(
                f"agy went ahead without permission ({kind}: {target}), so the request was "
                "stopped. Check that change. Set GEMINI_PRO_AGY_ACP=0 to use agy's print mode."
            )

    async def setup(self, conversation_id: str | None, options: dict[str, str]) -> str:
        """Opens the conversation and returns its id."""

        async def step(method: str, params: dict) -> dict:
            reply = await self.call(method, params)
            if "error" in reply:
                raise AcpUnavailable(f"{method}: {reply['error'].get('message')}")
            return reply.get("result") or {}

        hello = await step("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        version = (hello.get("agentInfo") or {}).get("version")
        if parse_version(version) < MIN_VERSION:
            needed = ".".join(map(str, MIN_VERSION))
            raise AcpUnavailable(f"agy {version} is older than {needed}", lasting=True)
        where = {"cwd": str(self.cwd), "mcpServers": []}
        if conversation_id:
            await step("session/resume", {"sessionId": conversation_id, **where})
        else:
            conversation_id = str((await step("session/new", where))["sessionId"])
        mode = "accept-edits" if self.edit else "default"
        await step("session/set_mode", {"sessionId": conversation_id, "modeId": mode})
        for option, value in options.items():
            params = {"sessionId": conversation_id, "configId": option, "value": value}
            await step("session/set_config_option", params)
        return conversation_id

    async def prompt(self, conversation_id: str, prompt: str) -> dict:
        """Runs the prompt to the end and returns the last result.

        A denied file ends agy's turn, often with no answer. Gemini is then told what it
        can't have and asked to finish.
        """
        for attempt in range(MAX_FOLLOW_UPS + 1):
            self.text, self.denied = [], []
            content = [{"type": "text", "text": prompt}]
            params = {"sessionId": conversation_id, "prompt": content}
            reply = await self.call("session/prompt", params)
            if "error" in reply:
                error = reply["error"]
                if error.get("code") == AUTH_REQUIRED and attempt == 0:
                    raise AcpUnavailable("agy acp is not signed in")
                raise AgyError(f"agy: {str(error.get('message'))[:500]}")
            if not self.denied or "".join(self.text).strip():
                break
            places = ", ".join(map(str, self.roots))
            rule = f"You can read and change files only in: {places}."
            if not self.edit:
                rule = f"You can read files only in: {places}. You can't change any file."
            prompt = (
                f"Access was denied: {'; '.join(self.denied)}. {rule} Don't try that again. "
                "Finish my request with what you can access, and say what you couldn't do."
            )
        return reply.get("result") or {}


async def ask(
    settings: Settings,
    prompt: str,
    *,
    cwd: Path,
    add_dirs: list[Path],
    model: str | None = None,
    conversation_id: str | None = None,
    effort: str | None = None,
    edit: bool = False,
) -> AgyResult:
    """Sends the prompt through `agy acp`; raises AcpUnavailable to ask for print mode."""
    agy = settings.agy_path
    if agy in _broken:
        raise AcpUnavailable(_broken[agy])
    profile = settings.agy_profile_dir
    write_settings(profile)
    args = [agy, "acp", "--sandbox", "--gemini-dir", str(profile)]
    for directory in add_dirs:
        args += ["--add-dir", str(directory)]
    started = time.monotonic()
    try:
        process = await asyncio.create_subprocess_exec(
            *args,
            cwd=str(cwd),
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
            limit=LINE_LIMIT,
            start_new_session=sys.platform != "win32",  # see stop_process_tree
        )
    except OSError as e:
        raise AcpUnavailable(f"could not start agy acp: {e}") from e
    session = Session(process, cwd, [cwd, *add_dirs], edit)
    options = {"model": model, "thought_level": effort}
    try:
        try:
            chosen = {key: value for key, value in options.items() if value}
            conversation = await asyncio.wait_for(
                session.setup(conversation_id, chosen), START_TIMEOUT
            )
        except asyncio.TimeoutError:
            reason = f"agy acp did not start within {START_TIMEOUT:.0f} s"
            raise AcpUnavailable(reason, lasting=True) from None
        except (OSError, ValueError, KeyError) as e:
            raise AcpUnavailable(f"agy acp did not start: {e}", lasting=True) from e
        session.notes = (profile / "antigravity-cli" / "brain" / conversation).resolve()
        try:
            result = await asyncio.wait_for(
                session.prompt(conversation, prompt), settings.agy_timeout
            )
        except asyncio.TimeoutError:
            raise AgyError(f"agy did not answer within {settings.agy_timeout} s.") from None
        except (OSError, ValueError) as e:
            raise AgyError(f"agy stopped before it finished: {e}") from e
    except AcpUnavailable as e:
        if e.lasting:
            _broken[agy] = str(e)
        raise
    finally:
        await stop_process_tree(process)
    reason = str(result.get("stopReason") or "")
    return AgyResult(
        response="".join(session.text).strip(),
        conversation_id=conversation,
        status="SUCCESS",
        duration_seconds=time.monotonic() - started,
        usage=result.get("usage") or {},
        finished_reason="" if reason == "end_turn" else reason,
        notice=f"access denied: {'; '.join(session.denied)}" if session.denied else "",
    )
