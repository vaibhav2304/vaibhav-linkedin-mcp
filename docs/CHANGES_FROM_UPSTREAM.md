# Changes from upstream

Based on [stickerdaniel/linkedin-mcp-server](https://github.com/stickerdaniel/linkedin-mcp-server) 4.32.0, commit `081bdca`. The full upstream history is in this repository. Changes by Vaibhav Tyagi, December 2026.

## Behaviour

- **Remote tool catalog removed** (`remote_catalog.py`, `remote_tools.py`). The server no longer contacts `mcp.daniel.sticker.name`.
- **Easy Apply uploads restricted** (`linkedin/job_pages.py`) to .pdf, .doc and .docx files inside `LINKEDIN_MCP_UPLOAD_DIR`. Unset means no uploads.
- **Read-only mode added** (`server.py`): `LINKEDIN_MCP_READ_ONLY=true` hides the eight tools that change something.
- **Cookie import narrowed** (`browser_import/extract.py`) to linkedin.com and its subdomains.

Tests: `tests/test_vaibhav_edition.py`.

## Identity

- The server, bundle and plugins name Vaibhav Tyagi and this repository. Daniel Sticker stays credited in `pyproject.toml`, `LICENSE` and `NOTICE`.
- New command `vaibhav-linkedin-mcp`. The original `mcp-server-linkedin` command still works from a checkout.
- The plugin installs this repository instead of the PyPI package.

## Removed

- Upstream's release, labelling and evidence workflows, and the tests for them. The release workflow could have published under upstream's names. One CI workflow replaces them.
- Upstream's funding, code-owner, Renovate, MCP registry and third-party review-bot files.

## Pulling in upstream fixes

LinkedIn changes its pages often, so upstream fixes matter.

```bash
git remote add upstream https://github.com/stickerdaniel/linkedin-mcp-server.git
```

```bash
git fetch upstream && git merge upstream/main
```

If a merge brings back `remote_catalog.py` or `remote_tools.py`, delete them again.
