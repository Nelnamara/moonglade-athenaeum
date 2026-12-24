"""/api/task-prompt/<task_id> -- a failed run's prompt, read back from PixAI for Activity.

A failed run leaves no library row, so the job log is what vouches for it; a task in neither is
refused (the owner's credentials must not read arbitrary task ids). A read that fails is an
error, never an empty prompt."""
import pytest

from moonglade import backup as core
from moonglade import full_meta
from moonglade import jobs as jobs_mod
from moonglade import task_reads as task_reads_mod
from tests.conftest import login_client

TID = "9000000000000007099"


def _cli(tmp_path, monkeypatch, task):
    monkeypatch.setattr(core, "_make_session", lambda *a, **k: object())
    asked = []

    def detail(session, tid, retries=3):
        asked.append((tid, retries))
        if isinstance(task, Exception):
            raise task
        return task
    monkeypatch.setattr(task_reads_mod, "task_detail_gql", detail)
    return login_client(tmp_path), asked


def test_a_failed_runs_prompt_comes_back_whole(tmp_path, monkeypatch):
    text = "@image1 walks in.\n\nKeep consistent: Her " + "x" * 1500
    cli, asked = _cli(tmp_path, monkeypatch,
                      {"status": "failed", "parameters": {"referenceVideo": {"prompt": text}}})
    jobs_mod.append_job_event(tmp_path, TID, status="failed", error="PixAI failed it")
    assert cli.get("/api/task-prompt/" + TID).get_json() == {"task_id": TID, "prompt": text}
    assert asked == [(TID, 1)], "one read, no retry ladder"


def test_a_task_this_app_does_not_know_is_refused_unread(tmp_path, monkeypatch):
    cli, asked = _cli(tmp_path, monkeypatch, {"parameters": {"prompts": "someone else's"}})
    r = cli.get("/api/task-prompt/" + TID)
    assert r.status_code == 404 and "prompt" not in r.get_json()
    assert asked == []


@pytest.mark.parametrize("task", [None, RuntimeError("read timed out")])
def test_a_read_that_fails_is_an_error_not_an_empty_prompt(tmp_path, monkeypatch, task):
    cli, _ = _cli(tmp_path, monkeypatch, task)
    jobs_mod.append_job_event(tmp_path, TID, status="failed")
    d = cli.get("/api/task-prompt/" + TID).get_json()
    assert d.get("error") and "prompt" not in d


@pytest.mark.parametrize("params, want", [
    ({"referenceVideo": {"prompt": "ref"}}, "ref"),
    ({"i2vPro": {"prompts": "first frame"}}, "first frame"),
    ({"i2v": {"prompts": "older video"}}, "older video"),
    ({"chat": {"prompts": "edit"}}, "edit"),
    ({"prompts": "image"}, "image"),
    ({"i2vPro": {"prompts": " "}}, ""),
    ({}, ""), (None, ""),
])
def test_sent_prompt_reads_every_kind(params, want):
    assert full_meta.sent_prompt({"parameters": params}) == want
