"""server.json (the MCP Registry entry) must match the package it points to."""

import json
import re
from pathlib import Path

from gemini_pro_mcp import __version__
from gemini_pro_mcp.install import TOOL_TIMEOUT_SECONDS

ROOT = Path(__file__).resolve().parents[1]


def test_server_json_matches_package():
    server = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    project = dict(re.findall(r'^(name|version) = "([^"]+)"', pyproject, re.MULTILINE))
    assert server["version"] == project["version"] == __version__
    package = server["packages"][0]
    assert package["identifier"] == project["name"]
    assert package["version"] == project["version"]
    assert len(server["description"]) <= 100
    assert f"mcp-name: {server['name']}" in (ROOT / "README.md").read_text(encoding="utf-8")


def test_extension_and_plugin_manifests_match_package():
    """The Gemini CLI extension and the Claude Code plugin start the same package."""
    extension = json.loads((ROOT / "gemini-extension.json").read_text(encoding="utf-8"))
    plugin_dir = ROOT / "plugins" / "gemini-pro"
    plugin = json.loads((plugin_dir / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert extension["version"] == plugin["version"] == __version__
    assert extension["mcpServers"]["gemini-pro"] == {
        "command": "uvx",
        "args": ["--from", f"gemini-pro-mcp=={__version__}", "gemini-pro-mcp"],
        "timeout": TOOL_TIMEOUT_SECONDS * 1000,
    }
    # The Claude plugin directory only accepts a launcher pinned to a full git commit
    # (a PyPI version is not a pin there). Pin the server commit before tagging the release.
    server = plugin["mcpServers"]["gemini-pro"]
    assert server["command"] == "uvx"
    flag, source, script = server["args"]
    assert (flag, script) == ("--from", "gemini-pro-mcp")
    assert re.fullmatch(r"git\+https://github\.com/Muzaqil555/gemini-pro-mcp@[0-9a-f]{40}", source)
    listed = market["plugins"][0]
    assert listed["name"] == plugin["name"]
    assert (ROOT / listed["source"]).resolve() == plugin_dir
    assert (plugin_dir / "README.md").is_file() and (plugin_dir / "LICENSE").is_file()


def test_grok_build_plugin_starts_this_version():
    plugin_dir = ROOT / "plugins" / "gemini-pro"
    plugin = json.loads((plugin_dir / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".cursor-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert plugin["version"] == __version__
    assert plugin["mcpServers"]["gemini-pro"] == {
        "command": "uvx",
        "args": ["--from", f"gemini-pro-mcp=={__version__}", "gemini-pro-mcp"],
    }
    assert (plugin_dir / plugin["logo"]).is_file()
    listed = market["plugins"][0]
    assert listed["name"] == plugin["name"]
    assert (ROOT / listed["source"]).resolve() == plugin_dir
