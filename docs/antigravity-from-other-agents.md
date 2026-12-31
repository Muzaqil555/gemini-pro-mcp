# Can you call Antigravity CLI from Claude Code, Codex or Cursor?

**Yes, since the start of December 2026.** Google's terms now permit running the unmodified Antigravity CLI (`agy`) as a tool or subagent of another agent, with your own subscription. Older answers say the opposite, because they describe the previous terms.

**But accounts still get suspended.** In December several people reported a suspension after using it this way. See [the risk](#the-risk) before you start.

Checked on 31 December 2026. This is a reading of public pages, not legal advice, and this project is not affiliated with Google. Terms change, so check the links before you rely on this.

## What Google says now

| Source | What it covers |
|---|---|
| [Antigravity terms, section 6](https://antigravity.google/terms) | Lists what counts as abuse, and says that calling the unmodified harness "as a tool or subagent from another harness" is permitted. |
| [Antigravity FAQ](https://antigravity.google/docs/faq/#can-i-use-antigravity-cli-headless-mode-from-another-harness-or-share-accounts) | Answers the question directly for headless mode (`agy -p`): permitted. |
| [Forum reply from an account marked "Google", 15 December 2026](https://discuss.ai.google.dev/t/211638/2) | Confirms that `agy acp`, `agy -p` and calling it as a tool or subagent are permitted. |
| [The New Stack, 1 December 2026](https://thenewstack.io/google-antigravity-orchestration-terms/) | Reports the change and why Google made it. |

| Permitted | Not permitted |
|---|---|
| Another agent calls `agy -p` as a tool | Using Antigravity's OAuth tokens in other software |
| A third-party interface runs `agy acp` | Changing or bypassing the Antigravity runtime |
| MCP servers, skills, hooks and plugins inside Antigravity | Using it as a raw model proxy for another agent's loop |
| | Sharing, pooling or reselling one subscription |

## The risk

Google suspends access automatically and doesn't publish what triggers it. These people say they used the official CLI and were suspended in December: [after a day of headless use](https://discuss.ai.google.dev/t/212134), [as a subagent of Claude Code](https://discuss.ai.google.dev/t/211789), and [through ACP](https://discuss.ai.google.dev/t/211638). Nobody outside Google can check what caused each case.

- A suspension covers Antigravity only, not the rest of your Google account.
- You can appeal once. According to the forum replies, there is no fixed timeline, and a second suspension is permanent.
- If you can't afford to lose Antigravity access, use an API key.

Our suggestions, not a guarantee: let your agent ask for single tasks, not run `agy` in a loop, keep one person per account, and remove apps you don't recognize from [your Google account's connections](https://myaccount.google.com/permissions).

## Why so many answers say no

Until the change, the FAQ said that wrapping `agy` inside third-party coding agents was not supported on consumer plans. Replies on Google's developer forum repeated that through November, for example in [this thread](https://discuss.ai.google.dev/t/203835). Those threads still rank in search. Look at the date of an answer before you trust it.

## How to do it

### With plain `agy`

Sign in once with `agy`, then let your agent run:

```bash
agy -p "Review the diff in changes.diff. List bugs with file and line."
```

Two things to know:

- `agy -p` starts every MCP server in your Antigravity config before it answers. With many servers this can take minutes ([antigravity-cli#2355](https://github.com/google-antigravity/antigravity-cli/issues/2355)).
- Limit what it may do with `--sandbox` and permission rules, because the other agent writes the prompt, not you.

### With gemini-pro-mcp

[gemini-pro-mcp](https://github.com/Muzaqil555/gemini-pro-mcp) is this repository: an MCP server that gives your agent a `gemini_ask` tool on top of `agy`. Setup finds your clients and adds the server:

```bash
uvx gemini-pro-mcp setup
```

How it relates to the terms:

- It runs the official `agy` that you installed and signed in to. It doesn't read or copy the token: the sign-in stays in the system keyring, where `agy` reads it.
- It is a tool that your agent calls for a review or a search. It doesn't replace the model behind your agent.
- With Antigravity CLI 1.6.6 or later it uses `agy acp` with a settings folder that has no MCP servers, so answers don't wait for them. With older versions it uses `agy -p`.

None of this protects you from the automatic suspensions described above.

**The browser tools are a separate matter.** The `flow_*`, `notebook_*`, `gemini_app` and `google_*` tools automate Google's websites. The Antigravity terms above don't cover them, and they may conflict with Google's other terms. They are off by default.

## When to use an API key instead

Use a [Gemini API key](https://aistudio.google.com/apikey) if Gemini should be the model that drives your own agent, if you are building a product for other people, or if several people need access.

## Found something outdated?

[Open an issue](https://github.com/Muzaqil555/gemini-pro-mcp/issues) with a link to the current text.
