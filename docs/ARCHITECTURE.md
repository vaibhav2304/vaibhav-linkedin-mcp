# How it works

```mermaid
flowchart LR
    C[Claude] -->|MCP over stdio| S[server.py<br/>middleware]
    S --> T[tools/<br/>27 tools]
    T --> D[dependencies.py<br/>setup and login gate]
    D --> X[linkedin/<br/>page workflows]
    X --> B[drivers/ and core/<br/>Chromium]
    B --> L[(linkedin.com)]
    B --- P[(~/.linkedin-mcp<br/>your session)]
```

The server does not call LinkedIn's private API. It opens LinkedIn pages in a real browser, signed in as you, and returns the visible text for Claude to interpret.

## A call, step by step

Example: "Show me Satya Nadella's experience."

1. Claude calls `get_person_profile` with a username and `sections="experience"`.
2. `sequential_tool_middleware.py` queues it. One call uses the browser at a time, across every Claude session on the machine.
3. `dependencies.py` makes sure Chromium is installed and you are signed in.
4. `linkedin/identifiers.py` turns a name or URL into a safe username.
5. `linkedin/person.py` opens one page per section. `linkedin/capture.py` scrolls and reads it.
6. `linkedin/text.py` and `link_metadata.py` clean the text and links.
7. Claude receives `{url, sections, references}`.

## The pieces

### 1. Entry and settings
| File | Job |
|---|---|
| `__main__.py`, `cli_main.py` | Start up; `--login`, `--logout`, transport |
| `config/` | Read and validate settings |
| `server.py` | Build the server, register tools, apply read-only mode |
| `server_role.py` | Whether this process drives a browser or forwards |

### 2. Tools
`tools/` defines what Claude sees: `person.py`, `company.py`, `job.py`, `messaging.py`, `feed.py`, `post.py`. Each validates its input, then calls a workflow.

### 3. LinkedIn workflows
`linkedin/` knows LinkedIn's pages. `extractor.py` is the front door.

| File | Job |
|---|---|
| `navigation.py`, `session.py` | Open pages and notice sign-outs |
| `capture.py`, `content.py`, `text.py` | Scroll, read, clean |
| `person.py`, `company.py`, `posts.py`, `feed.py` | Reading workflows |
| `jobs.py`, `job_pages.py`, `job_policy.py` | Job search and Easy Apply |
| `conversations.py`, `message_sender.py` | Read and send messages |
| `connection.py`, `connection_actions.py` | Invitations |
| `search_urls.py`, `identifiers.py` | Build safe URLs |

Its import graph is in [linkedin-architecture.md](linkedin-architecture.md).

### 4. Browser
| File | Job |
|---|---|
| `bootstrap.py` | Install Chromium, run login |
| `drivers/browser.py`, `core/browser.py` | Start, reuse and close the browser |
| `browser_launch.py`, `hidden_target.py` | Launch options; keep the window out of sight |
| `core/throttle.py` | Notice LinkedIn's rate limiting |

### 5. Login and session
| File | Job |
|---|---|
| `browser_import/` | Reuse a session from Chrome, Brave, Edge and others |
| `setup.py`, `login_*.py` | Sign-in windows, including inside chat for Docker |
| `session_state.py` | Save and restore the session |
| `private_state.py`, `windows_acl.py` | Files only you can read |
| `profile_claim.py` | Never delete a folder the server doesn't own |

### 6. Sharing the browser
Several Claude windows share one LinkedIn session. `profile_lease.py` hands the browser between processes. `daemon/` is optional: one background process owns the browser for all of them (`--daemon`).

### 7. Processes and errors
`process_*.py` and `installer_*.py` clean up child processes. `error_handler.py` and `error_diagnostics.py` turn failures into clear messages with credentials redacted.

## Changing things

- **Add a tool:** write it in `tools/`, its workflow in `linkedin/`. If it changes anything on LinkedIn, add it to `WRITE_TOOLS` in `server.py`.
- **LinkedIn changed a page:** start in `linkedin/`.
- **Contributor rules:** [AGENTS.md](../AGENTS.md), inherited from upstream.
