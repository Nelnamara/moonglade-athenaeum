"""FakePixAI -- the second adapter behind the PixAI transport seam.

`moonglade.pixai_client.PixAIClient` is the one road to PixAI. This is the other implementation
of that same road: same five verbs, same credential choice, same identity attributes, but
answering from responses a test registered instead of from a socket. It carries the
`_is_pixai_client` marker, so `_client_of()` hands it through untouched and every module
primitive (`gql`, `gql_adhoc`, `gql_mutate`, `_rest_get`, `_rest_post`) lands on it.

WHY THIS EXISTS. The suite used to substitute PixAI only by patching private names --
`core._make_session`, `core.gql_adhoc`, `core._rest_get`, `core._rest_post` -- a few
hundred times, each test hand-rolling its own stub. Offline-ness was a habit maintained by
those patches: a new test that forgot one, or a code path that reached for a helper nobody
thought to stub, would try the real network. Here it is structural. A FakePixAI answers
only what a test registered and refuses everything else BY NAME, so the failure mode is a
readable "nobody registered `createGenerationTask`" instead of a live request.

REGISTERING.

    fake.on("me", {"me": {"id": "42"}})                   # a GraphQL operation
    fake.on("me", lambda call: {...})                     # ...computed from the call
    fake.on("/kaisuuken/summary", {"kaisuukens": []})     # a REST path (leading slash)
    fake.fail("me", core.PixAIError("401 Unauthorized"))  # raise instead of answer

A callable answer is handed the recorded call itself -- `.verb`, `.op`, `.document`,
`.variables`, `.path`, `.params`, `.body` -- one rule for both roads. It is the whole call
rather than just the variables because three of this app account queries are anonymous
documents that all key to `me` (the account read, the free/paid credit split, the quota
log), and telling them apart means reading the document.

READING BACK.

    fake.calls                     # every call, in order: .verb .op .variables .body ...
    fake.calls_for("me")           # just that operation's
    fake.mutations("createGenerationTask")   # how many times it was MUTATED -- the count
                                             # that makes a double-spend visible

OPERATION NAMES. Keyed off the document: `mutation createGenerationTask(...)` is
`createGenerationTask`. Plenty of this app's documents are anonymous (`query{ me{ id } }`,
`mutation($id: ID!, $input: ...) { updateGenerationTask(...) }`), so an anonymous document
is keyed by its first ROOT FIELD -- `me`, `updateGenerationTask` -- which is the name a
reader would use for it anyway. The task detail and model detail documents are NAMED
(`TaskDetail`, `ModelVersion`) so they key by those names and never collide with the
generation poll's anonymous `task` document (`_GEN_STATUS`). There is no saved-request
verb: no operation rides a hash any more (#92).
"""
import re
from types import SimpleNamespace


class UnregisteredOperation(AssertionError):
    """A test asked the fake for something nobody registered.

    An AssertionError rather than a bespoke exception on purpose: reaching an unregistered
    operation is a test-authoring mistake (or a code path that just grew a new call), and
    it should read as a failed test, not as an error the code under test might catch. Note
    the app catches `PixAIError` in a lot of fail-soft places -- if this inherited from
    that, a missing registration would silently become an empty result."""


_OP_HEAD = re.compile(r"^\s*(query|mutation|subscription)\s*([A-Za-z_][A-Za-z0-9_]*)?",
                      re.IGNORECASE)
_FIELD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def operation_name(document):
    """The name this fake keys `document` by.

    A named operation gives its own name. An anonymous one is keyed by its first root
    field, because that IS how this codebase refers to those documents (`me`, `task`,
    `updateGenerationTask`). Returns "" for anything that is not a GraphQL document."""
    text = str(document or "")
    head = _OP_HEAD.match(text)
    if not head:
        return ""
    if head.group(2):
        return head.group(2)
    brace = text.find("{", head.end())
    if brace < 0:
        return ""
    field = _FIELD.search(text, brace + 1)
    return field.group(0) if field else ""


class FakePixAI:
    """A PixAI transport adapter that answers from a registry and records every call.

    Interface-compatible with `moonglade.pixai_client.PixAIClient`: `query`, `mutate`,
    `rest_get`, `rest_post`, `rest_put`, `rest_patch`, `for_create`, plus
    `user_id` / `auth_kind`. A PUT or PATCH is registered under "PUT <path>" / "PATCH <path>",
    so it can never be answered by the GET or POST registered for the same path.
    `mutate` takes no `retries` argument here EITHER -- the rule has to hold on both
    adapters, or a test could pass against a fake that allows what the real client
    forbids."""
    _is_pixai_client = True

    def __init__(self, user_id="u-test", auth_kind="api-key"):
        self.user_id = user_id
        self.auth_kind = auth_kind
        self.calls = []
        self._answers = {}
        self._errors = {}
        # The Authorization header run_watch reads off the session before subscribing.
        # A recognisable non-credential; nothing here ever authenticates anything.
        self.headers = {"Authorization": "Bearer fake-pixai-test-key",
                        "Accept": "application/json"}
        self.cookies = {}

    def __repr__(self):
        return "<FakePixAI {} calls, {} registered>".format(len(self.calls),
                                                            len(self._answers))

    # -- registering ---------------------------------------------------------
    def on(self, key, response):
        """Answer `key` with `response`. `key` is a GraphQL operation name, or a REST path
        (anything starting with "/"). `response` is a value, or a callable handed the
        recorded call (`.document`, `.variables`, `.params`, `.body`, ...). Returns self, so
        registrations chain."""
        self._answers[key] = response
        self._errors.pop(key, None)
        return self

    def fail(self, key, error):
        """Raise `error` when `key` is asked for -- the road for testing what the app does
        with a refusal (a PixAIError, a requests exception, anything)."""
        self._errors[key] = error
        self._answers.pop(key, None)
        return self

    def _resolve(self, key, kind, call):
        if key in self._errors:
            raise self._errors[key]
        if key not in self._answers:
            known = ", ".join(sorted(self._answers) + sorted(self._errors)) or "nothing"
            raise UnregisteredOperation(
                "FakePixAI was asked for the {} {!r}, which no test registered. "
                "Register it with fake.on({!r}, <response>) (or fake.fail(...) to make it "
                "refuse). Currently registered: {}.".format(kind, key, key, known))
        answer = self._answers[key]
        return answer(call) if callable(answer) else answer

    def _record(self, **kw):
        fields = dict(verb=None, op="", document=None, variables=None, retries=0,
                      path=None, params=None, body=None)
        fields.update(kw)
        call = SimpleNamespace(**fields)
        self.calls.append(call)
        return call

    # -- the verbs -----------------------------------------------------------
    def query(self, document, variables=None, retries=None, timeout=120):
        """`timeout` mirrors the real client's signature (the per-attempt socket timeout a
        caller under a wall-clock ceiling passes down) and is recorded on the call, so a
        test can assert the timeout a read was given."""
        return self._graphql("query", document, variables, retries, timeout=timeout)

    def mutate(self, document, variables=None):
        """No `retries` parameter, exactly as on the real client. `fake.mutations(op)`
        counts how many times a document was submitted, which is how a test asserts a
        spend fired ONCE without inspecting a retry argument at all."""
        return self._graphql("mutate", document, variables, 0)

    def _graphql(self, verb, document, variables, retries, **extra):
        op = operation_name(document)
        call = self._record(verb=verb, op=op, document=document, variables=variables,
                            retries=retries, **extra)
        return self._resolve(op, "GraphQL operation", call)

    def rest_get(self, path, params=None, timeout=30):
        call = self._record(verb="rest_get", op=path, path=path, params=params)
        return self._resolve(path, "REST GET path", call)

    def rest_post(self, path, body=None, timeout=60):
        call = self._record(verb="rest_post", op=path, path=path, body=body)
        return self._resolve(path, "REST POST path", call)

    def rest_put(self, path, body=None, timeout=60):
        call = self._record(verb="rest_put", op=path, path=path, body=body)
        return self._resolve("PUT " + path, "REST PUT path", call)

    def rest_patch(self, path, body=None, timeout=60):
        call = self._record(verb="rest_patch", op=path, path=path, body=body)
        return self._resolve("PATCH " + path, "REST PATCH path", call)

    def create(self, kind, body):
        """THE create door's verb, answered from the registry under the door's own path
        (`/task/create`, `/task/fixer`, ...): `fake.on("/task/create", {"id": "T1"})`. The call
        records `verb="create"`, `kind` and the body. The door's pre-send rules that need no
        network hold here too, so a test cannot pass against a fake that allows what the real
        door refuses: the kind must be in the table, scene and enhance need a `web-jwt` fake,
        and the body is checked by the real wire guard. No `retries` parameter."""
        from moonglade import backup as core
        from moonglade import gen_params
        from moonglade.pixai_client import (CREATE_PATHS, CREATE_WEB_JWT_KINDS,
                                            CREATE_WRAPPED_KINDS)
        path = CREATE_PATHS.get(kind)
        if path is None:
            raise core.LocalRefusal("no create route named {!r}".format(kind))
        if kind in CREATE_WEB_JWT_KINDS and self.auth_kind != "web-jwt":
            raise core.LocalRefusal("this runs only on the website sign-in")
        # The real door's own steps (3.24): the template gate, then final_body -- the known
        # drops, the wrapper on image/edit/video, the flatten on refvideo -- then the guard.
        gen_params.check_video_recipes(kind, body)
        final = gen_params.final_body(kind, body)
        gen_params.check_wire(kind, final)
        call = self._record(verb="create", op=path, path=path, body=final)
        call.kind = kind
        # the internal P after the known drops, as the observation step compares it
        call.parameters = (final.get("parameters") if kind in CREATE_WRAPPED_KINDS
                           else gen_params.rest_wire(kind, body))
        return self._resolve(path, "create route", call)

    def for_create(self, require=None):
        """The fake IS the create adapter. The mirror-vs-key choice is the real client's
        rule and is tested there (dev/tests/test_pixai_client.py::TestForCreate); a test that
        wants to exercise it drives `core._session_for_create` / `PixAIClient.for_create`
        directly rather than through this. `require="web-jwt"` refuses unless this fake was
        built with that identity, as the real client refuses without an armed Mirror."""
        if require is not None and self.auth_kind != require:
            from moonglade import backup as core
            raise core.LocalRefusal("this runs only on the website sign-in")
        return self

    def creates(self, path=None):
        """How many times the create door was asked -- for one route, or in total."""
        return len([c for c in self.calls
                    if c.verb == "create" and (path is None or c.op == path)])

    # -- the transition surface ---------------------------------------------
    @property
    def session(self):
        raise UnregisteredOperation(
            "FakePixAI has no requests.Session -- that is the point. A path that reaches "
            "for `.session` (or calls `.get`/`.post` on the client) is one of the call "
            "sites still speaking HTTP itself: resolve_media, download, refresh_jwt. "
            "(task_detail_gql and the model version reads ride query() with named "
            "documents -- register 'TaskDetail' / 'ModelVersion' -- and delete_task rides "
            "rest_post(), so register '/task/<id>/delete'.) "
            "Stub the HTTP call directly instead of routing it through the fake.")

    def get(self, url, **kwargs):
        raise UnregisteredOperation(
            "FakePixAI was asked to GET {!r} directly. It answers verbs, not URLs -- see "
            "the note on `.session`.".format(url))

    def post(self, url, **kwargs):
        raise UnregisteredOperation(
            "FakePixAI was asked to POST {!r} directly. It answers verbs, not URLs -- see "
            "the note on `.session`.".format(url))

    # -- reading the recording ----------------------------------------------
    def calls_for(self, key):
        """Every recorded call against one operation name or REST path."""
        return [c for c in self.calls if c.op == key]

    def mutations(self, key=None):
        """How many MUTATE calls were made -- for `key`, or in total.

        This is the fake's half of the spend rule: `assert fake.mutations(
        "createGenerationTask") == 1` says the generation was submitted once, measured at
        the seam, with no retry argument anywhere in the assertion."""
        return len([c for c in self.calls
                    if c.verb == "mutate" and (key is None or c.op == key)])

class OfflinePixAI(FakePixAI):
    """A PixAI that cannot be reached: every verb raises the `PixAIError` the real client ends
    in when the network is down, instantly (the real road retries with backoff first).

    For a test that serves the real app but whose assertions are not about PixAI -- the render
    harness -- where an unstubbed page load would otherwise reach api.pixai.art with a made-up
    key (#98). The app's fail-soft paths already answer an unreachable PixAI (the header chip
    shows no credits, the stats show no coverage), so nothing a test asserts moves. Unlike
    FakePixAI it never asks for a registration, and its verbs, `get` and `post` do not raise the
    AssertionError a forgotten one is -- the app would not catch that. Calls are still recorded.
    (`.session` is inherited and still raises it: nothing the harness serves reads it.)"""

    def _resolve(self, key, kind, call):
        from moonglade import backup as core
        raise core.PixAIError("PixAI is unreachable in tests (offline): {} {!r}".format(kind, key))

    def get(self, url, **kwargs):
        import requests
        raise requests.ConnectionError("offline in tests: GET {!r}".format(url))

    def post(self, url, **kwargs):
        import requests
        raise requests.ConnectionError("offline in tests: POST {!r}".format(url))
