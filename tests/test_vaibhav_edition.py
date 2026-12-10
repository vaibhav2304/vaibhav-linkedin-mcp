"""The safety changes this edition makes on top of the upstream server."""

import asyncio
import json
from pathlib import Path

import pytest

from linkedin_mcp_server.browser_import.extract import _is_linkedin_host
from linkedin_mcp_server.core.exceptions import InvalidAnswerError
from linkedin_mcp_server.linkedin import job_pages
from linkedin_mcp_server.server import WRITE_TOOLS, create_mcp_server

_CONTRACT = Path(__file__).parent / "fixtures" / "tool-contract" / "tools.json"
_RESUME_FIELD = {"label": "Upload resume", "type": "file", "ids": ["cv"]}


def _tool_names() -> set[str]:
    tools = asyncio.run(create_mcp_server().list_tools(run_middleware=False))
    return {tool.name for tool in tools}


def test_read_only_mode_hides_every_write_tool_and_nothing_else(monkeypatch):
    everything = _tool_names()
    monkeypatch.setenv("LINKEDIN_MCP_READ_ONLY", "true")

    assert everything - _tool_names() == WRITE_TOOLS


@pytest.mark.parametrize("value", ["", "0", "false", "off", "no"])
def test_read_only_mode_is_off_unless_asked_for(monkeypatch, value):
    monkeypatch.setenv("LINKEDIN_MCP_READ_ONLY", value)

    assert WRITE_TOOLS <= _tool_names()


def test_a_new_tool_is_classified_before_it_ships():
    """A tool not marked read-only is a write tool unless listed here."""
    document = json.loads(_CONTRACT.read_text(encoding="utf-8"))
    tools = document if isinstance(document, list) else document["tools"]
    unmarked = {
        tool["name"]
        for tool in tools
        if not (tool.get("annotations") or {}).get("readOnlyHint")
    }

    assert unmarked - WRITE_TOOLS == {
        "close_session",
        "get_conversation",
        "search_conversations",
    }


def _plan(path: Path):
    return job_pages.plan_easy_apply_answer(_RESUME_FIELD, str(path))


def test_uploads_are_off_without_a_folder(monkeypatch, tmp_path):
    monkeypatch.delenv(job_pages.UPLOAD_DIR_ENV, raising=False)
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"%PDF")

    with pytest.raises(InvalidAnswerError, match="File uploads are off"):
        _plan(resume)


def test_a_document_in_the_folder_is_uploaded(monkeypatch, tmp_path):
    monkeypatch.setenv(job_pages.UPLOAD_DIR_ENV, str(tmp_path))
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"%PDF")

    assert _plan(resume)[0].value == str(resume.resolve())


@pytest.mark.parametrize("escape", ["absolute", "dotdot", "symlink"])
def test_a_document_outside_the_folder_is_refused(monkeypatch, tmp_path, escape):
    folder = tmp_path / "resumes"
    folder.mkdir()
    secret = tmp_path / "tax-return.pdf"
    secret.write_bytes(b"%PDF")
    link = folder / "link.pdf"
    link.symlink_to(secret)
    monkeypatch.setenv(job_pages.UPLOAD_DIR_ENV, str(folder))
    path = {
        "absolute": secret,
        "dotdot": folder / ".." / "tax-return.pdf",
        "symlink": link,
    }[escape]

    with pytest.raises(InvalidAnswerError, match="Only files inside"):
        _plan(path)


def test_a_file_that_is_not_a_document_is_refused(monkeypatch, tmp_path):
    monkeypatch.setenv(job_pages.UPLOAD_DIR_ENV, str(tmp_path))
    key = tmp_path / "id_rsa"
    key.write_text("secret")

    with pytest.raises(InvalidAnswerError, match="Only .pdf"):
        _plan(key)


@pytest.mark.parametrize(
    ("host", "ours"),
    [
        ("linkedin.com", True),
        (".linkedin.com", True),
        (".www.linkedin.com", True),
        ("notlinkedin.com", False),
        ("linkedin.com.evil.example", False),
    ],
)
def test_only_linkedin_cookies_are_imported(host, ours):
    assert _is_linkedin_host(host) is ours
