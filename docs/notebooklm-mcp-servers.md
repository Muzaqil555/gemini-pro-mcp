# Which NotebookLM MCP server should you use?

Checked on 2 January 2027. Google now calls NotebookLM "Gemini Notebook". The popular `notebooklm-mcp` package [was archived in September 2026](https://github.com/PleasePrompto/notebooklm-mcp) and gets no more fixes, so here are the options that are still maintained.

We maintain the last one in the table. It isn't the best choice for everyone, and the table says when it isn't.

| | [Google's official server](https://developers.google.com/notebook/docs/mcp) | [notebooklm-py](https://github.com/teng-lin/notebooklm-py) | [gemini-pro-mcp](https://github.com/Muzaqil555/gemini-pro-mcp) |
|---|---|---|---|
| Create notebooks, add sources | Yes | Yes | Yes |
| Ask questions, get cited answers | No, [on the roadmap](https://developers.google.com/notebook/docs/roadmap) | Yes | Yes |
| Audio Overviews, slides and other outputs | No, on the roadmap | Yes | Yes |
| How it works | Google's public API (preview) | Google's undocumented APIs | Clicks through the website in a Chrome window that you sign in to |
| What you set up | A Google Cloud project and an OAuth token | A Python package and a Google sign-in | `uv`, Chrome and a Google sign-in |
| Google Workspace accounts | Not yet | See its docs | Not tested |
| Main risk | It's a preview and can change | Google can change those APIs without notice | It breaks when Google changes the page, and automating the site may conflict with Google's terms |
| Also does | | REST API, command line | Gemini code reviews, Deep Research, Jules, Flow video |

## How to choose

- **You only need to create notebooks and add sources:** use Google's server. It is the only one with official support.
- **You need the most NotebookLM features, or want to script it in Python:** use notebooklm-py. It is the largest of the community projects.
- **You want your agent to ask notebooks questions and also ask Gemini for code reviews:** use gemini-pro-mcp. It is slower, because it waits for real pages. A question takes about 20 seconds.

## Moving from notebooklm-mcp to gemini-pro-mcp

Your notebooks stay in your Google account, so there is nothing to export. Remove the old server from your client, then run:

```bash
uvx gemini-pro-mcp setup --browser
uvx --from "gemini-pro-mcp[flow]" gemini-pro-mcp flow-login
```

The second command opens a Chrome window. Sign in to Google there yourself. The server never sees your password.

| notebooklm-mcp | gemini-pro-mcp |
|---|---|
| `ask_question` | `notebook_ask` |
| `add_source` | `notebook_add_sources` (also takes local files and YouTube links) |
| `generate_audio`, `download_audio` | `notebook_studio` with `audio_overview` |
| `list_notebooks` | `notebook_list` (reads your account, so there is no separate library to keep) |
| `setup_auth` | `flow-login` in a terminal |

There is no replacement for its local library (tags, search) or for resuming a chat session by id.

## Something wrong here?

[Open an issue](https://github.com/Muzaqil555/gemini-pro-mcp/issues) with a link, and we'll correct it.
