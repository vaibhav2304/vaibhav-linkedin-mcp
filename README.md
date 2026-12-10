# LinkedIn MCP by Vaibhav Tyagi

Connect Claude (or any MCP client) to LinkedIn through your own browser session. Search people and companies, read profiles and jobs, and manage messages, all from chat.

**Author:** Vaibhav Tyagi · vaibhavtyagi121001@gmail.com

A hardened edition of [stickerdaniel/linkedin-mcp-server](https://github.com/stickerdaniel/linkedin-mcp-server) 4.32.0 by Daniel Sticker, used under Apache-2.0. Not affiliated with LinkedIn or Microsoft.

> **Account risk:** LinkedIn's User Agreement prohibits automated access, and accounts using it can be restricted or banned. Keep usage light, and never bulk-message or bulk-connect.

## What this edition changes

| | Original | This edition |
|---|---|---|
| Tools and Claude instructions loaded from the author's server at startup | On by default | **Removed** |
| Files Easy Apply can upload | Any file path | **Only documents in a folder you choose; off by default** |
| Read-only mode | No | **Yes** (`LINKEDIN_MCP_READ_ONLY`) |
| Browser cookie import | Any host containing `linkedin.com` | **Only linkedin.com and its subdomains** |

Details: [what changed](docs/CHANGES_FROM_UPSTREAM.md) · [security audit](docs/SECURITY_AUDIT.md) · [how it works](docs/ARCHITECTURE.md)

## Install

You need a LinkedIn account, [uv](https://docs.astral.sh/uv/getting-started/installation/), and SSH access to this repository on GitHub. On a Mac, install uv with:

```bash
brew install uv
```

Download the code. The other steps use this folder:

```bash
git clone git@github.com:vaibhav2304/vaibhav-linkedin-mcp.git ~/vaibhav-linkedin-mcp
```

### Claude Code

```bash
claude mcp add linkedin --scope user -- uv run --project ~/vaibhav-linkedin-mcp vaibhav-linkedin-mcp
```

Start a new `claude` session and run `/mcp`; `linkedin` should show as connected.

### Claude Desktop

1. Open **Settings → Developer → Edit Config**.
2. Add the `linkedin` entry below. Replace `YOUR_NAME`, and replace the `command` with what `which uv` prints if it differs.
3. Quit Claude completely (Cmd+Q) and reopen it.

```json
{
  "mcpServers": {
    "linkedin": {
      "command": "/opt/homebrew/bin/uv",
      "args": ["run", "--project", "/Users/YOUR_NAME/vaibhav-linkedin-mcp", "vaibhav-linkedin-mcp"],
      "env": { "LINKEDIN_MCP_READ_ONLY": "true" }
    }
  }
}
```

If the file already has an `mcpServers` section, add only the `linkedin` part inside it. Remove the `env` line to allow messages, invitations and applications.

## Sign in

The first LinkedIn request downloads a private Chromium browser, which can take a few minutes. The server then signs in one of two ways:

1. It reuses the session from a browser on your computer where you're already signed in. macOS may ask for keychain access.
2. If it finds none, it opens a LinkedIn window for you to sign in.

If a tool says setup or login is still in progress, wait 30 seconds and ask again. To sign in ahead of time:

```bash
uv run --project ~/vaibhav-linkedin-mcp vaibhav-linkedin-mcp --login
```

To never read cookies from your other browsers, set `AUTO_IMPORT_FROM_BROWSER=false`.

## Use it

Ask in plain language:

- "Show my LinkedIn profile and suggest a better headline."
- "Find product managers at Razorpay in Bangalore."
- "Summarise what Zomato posted on LinkedIn recently."
- "Find remote data analyst jobs posted in the past week."
- "Which of my recent LinkedIn messages need a reply?"
- "Draft a connection note to this person, and show me before sending."

## Tools

✍️ marks tools that can change something on LinkedIn. Read-only mode hides them.

| Area | Tool | What it does |
|---|---|---|
| People | `get_my_profile` | Read your own profile |
| | `get_person_profile` | Read someone's profile, by section |
| | `search_people` | Search by keyword, location, degree or company |
| | `get_sidebar_profiles` | List the profiles LinkedIn recommends |
| | ✍️ `connect_with_person` | Send or accept an invitation |
| Companies | `search_companies` | Find companies |
| | `get_company_profile` | Read company details |
| | `get_company_posts` | Read a company's posts |
| | `get_company_employees` | Find employees by name, title or skill |
| Jobs | `search_jobs` | Search job postings |
| | `get_job_details` | Read a posting |
| | `get_job_apply_url` | See how a posting takes applications |
| | `get_saved_jobs` | List your saved jobs |
| | ✍️ `save_job` | Save a job |
| | ✍️ `dismiss_job` | Hide a job for good |
| | ✍️ `get_easy_apply_form` | Open and read an application form |
| | ✍️ `submit_easy_apply` | Fill in and send an application |
| Messages | `get_inbox` | List conversations |
| | `get_conversation` | Read a conversation (this may mark it as read) |
| | `search_conversations` | Search messages |
| | ✍️ `send_message` | Send a message |
| | ✍️ `reply_to_conversation` | Reply in a thread |
| | ✍️ `archive_conversation` | Archive a thread |
| Posts | `get_feed` | Read your home feed |
| | `search_posts` | Search posts |
| Session | `get_session_status` | Check your login |
| | `close_session` | Close the browser |

It cannot publish posts, comment, like, or read post analytics.

## Settings

Set these as environment variables, in your client's `env` section.

| Setting | Default | What it does |
|---|---|---|
| `LINKEDIN_MCP_READ_ONLY` | off | `true` hides every ✍️ tool |
| `LINKEDIN_MCP_UPLOAD_DIR` | unset | The only folder Easy Apply may upload from (.pdf, .doc, .docx). Unset blocks uploads |
| `AUTO_IMPORT_FROM_BROWSER` | on | `false` never reads your other browsers' LinkedIn cookies |
| `HEADLESS` | `true` | `false` shows the browser window |
| `LOG_LEVEL` | `WARNING` | `DEBUG` for troubleshooting |

Docker, proxies and all command-line options: [original README](docs/UPSTREAM_README.md).

## Staying safe

- Start in read-only mode.
- Keep Claude's approval prompts on for ✍️ tools. Profiles, posts and messages are written by strangers and can contain text meant to manipulate an assistant.
- `connect_with_person` sends as soon as it is called, so check the name first.
- Never share `~/.linkedin-mcp`. It holds your LinkedIn session.

## Troubleshooting

| Problem | Fix |
|---|---|
| `linkedin` is missing in Claude | Quit Claude fully and reopen. Check `command` is the full path from `which uv` |
| "Setup in progress" or "login in progress" | Wait 30 seconds and ask again |
| Signed out, or the session expired | Run the server with `--logout`, then `--login` |
| LinkedIn shows a captcha | Run with `--login` and solve it in the window |
| "Browser is busy" | Another Claude session is using it. Retry shortly |
| "File uploads are off" | Set `LINKEDIN_MCP_UPLOAD_DIR` |
| A message or job tool is missing | Read-only mode is on |

## Update

```bash
git -C ~/vaibhav-linkedin-mcp pull
```

## Uninstall

Sign out and delete the saved session, remove the server from Claude, then delete the folder:

```bash
uv run --project ~/vaibhav-linkedin-mcp vaibhav-linkedin-mcp --logout
```

```bash
claude mcp remove linkedin --scope user
```

## Develop

```bash
uv sync --all-groups
```

```bash
uv run pytest -q -n auto --ignore=tests/differential
```

## License

[Apache-2.0](LICENSE). Original work copyright 2025-2026 Daniel Sticker; changes copyright 2026 Vaibhav Tyagi. See [NOTICE](NOTICE).
