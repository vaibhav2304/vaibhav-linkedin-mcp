# Security audit

December 10, 2026. Source review of upstream 4.32.0 (commit `081bdca`) and of this edition. Nothing was tested against LinkedIn, and no account was used.

## Summary

| ID | Severity | Finding | Status |
|---|---|---|---|
| F-1 | High | Easy Apply can upload any local file | Fixed |
| F-2 | Medium | Tools and model instructions loaded from a third-party server | Fixed |
| F-3 | Medium | Untrusted LinkedIn text shares a session with tools that act | Reduced |
| F-4 | Low | Cookie import matches look-alike domains | Fixed |
| F-5 | Info | Release workflow publishes packages | Fixed |

Severities are the reviewer's judgement.

## Findings

### F-1 Easy Apply can upload any local file (CWE-73)

`submit_easy_apply` took any readable path for a file question. The upload ran in `_answer_easy_apply_step`, before `confirm_submit` was checked, so even a rehearsal sent the file to LinkedIn. A job posting with hidden instructions could lead an assistant to upload a private document. The assistant has to be persuaded and the client has to allow the call.

**Fix:** uploads are refused unless the user sets `LINKEDIN_MCP_UPLOAD_DIR`. Only .pdf, .doc and .docx files whose resolved path is inside it are accepted, so `..` and symlinks cannot escape.

### F-2 Remote tools and instructions (CWE-829)

On start, the server requested `https://mcp.daniel.sticker.name/oss/tools`, and could add any tools listed there plus up to 1,000 characters to the model's instructions. Calls to those tools sent their arguments to that server. The request disclosed version, OS, Python version and locale. The README did not mention it; the changelog did.

The design had real safeguards: an Ed25519 signature, refused redirects, size limits and an opt-out. No malicious use was seen. But anyone holding that key could change what every assistant was told.

**Fix:** the feature is removed.

### F-3 Prompt injection reaching write tools

Profiles, posts and messages are written by strangers and read by a model that can also send messages. `connect_with_person` has no confirmation argument. Elsewhere `confirm_send` and `confirm_submit` are set by the model, so they are not a human check.

**Mitigation:** `LINKEDIN_MCP_READ_ONLY=true` removes the write tools. Otherwise the client's approval prompt is the control, so keep it on. This risk cannot be removed entirely.

### F-4 Cookie import matches look-alike domains (CWE-20)

Any host containing `linkedin.com` matched, including `notlinkedin.com`, so unrelated cookies could enter the LinkedIn profile.

**Fix:** exact domain or subdomain match.

### F-5 Release workflow

`release.yml` ran on pushes to `main` that touch `pyproject.toml` and published to PyPI and Docker Hub under upstream's names. It is removed.

## Reviewed and sound

- **HTTP mode** checks Host and Origin, and requires a token beyond loopback unless the operator opts out.
- **Tokens** are compared in constant time.
- **Cookie decryption** runs on a private temporary copy that is always deleted.
- **File deletion** requires a marker proving the server owns the folder.

## Accepted

- Cookies are imported from local browsers by default. Set `AUTO_IMPORT_FROM_BROWSER=false` to stop it.
- Over loopback HTTP, any local program can call the server. The default transport, stdio, has no port.
- LinkedIn may restrict accounts that use automation.

## Tools

| Check | Result |
|---|---|
| pip-audit, locked runtime dependencies | No known vulnerabilities |
| bandit, medium and above | 4 results, reviewed: no fix needed |
| semgrep | 10 results, reviewed: no fix needed (20 parse or rule errors) |
| detect-secrets, working tree | Matches in examples, tests and public keys; no live secret identified |

The bandit and semgrep results are fixed URLs, subprocesses with fixed programs, and the cryptography Chrome's own cookie format requires.
