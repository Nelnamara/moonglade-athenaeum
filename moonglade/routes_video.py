"""moonglade/routes_video.py -- the read-only video catalog routes (3.24, DESIGN_3.24 3.1, 5.1).

GET /api/video/catalog               the engines and the templates (moonglade.video_catalog)
GET /api/video/template-art/<toolId> a template's cover picture, proxied from PixAI's image CDN
                                     the way /api/pixai-cdn/thumb is (same host guard, same tier)
"""
from flask import jsonify


def _vc():
    """moonglade.video_catalog, looked up per request (not bound at import), so the module the
    routes read is always the one in sys.modules -- a test's stand-in never outlives its test."""
    from moonglade import video_catalog
    return video_catalog


def register(app, ctx):
    from moonglade.web_tiers import LOGIN, tier
    _gen_session = ctx._gen_session

    @app.route("/api/video/catalog")
    @tier(LOGIN)
    def api_video_catalog():
        """Read-only. Fails soft: an unreadable config gives the table's engines, an unreadable
        template list gives no templates."""
        try:
            _core, session = _gen_session()
        except Exception:                                        # noqa: BLE001
            session = None
        out = _vc().catalog(session)
        if session is None and not out["templates"]:
            out["templates"] = []
        return jsonify(out)

    @app.route("/api/video/template-art/<tool_id>")
    @tier(LOGIN)
    def api_video_template_art(tool_id):
        import urllib.parse as _up
        import requests as _rq
        from moonglade.scenes import pixai_cdn_url_ok
        from moonglade.web_policy import harden_file_response
        url = _vc().template_art_url(tool_id)
        if not url:
            return ("no art", 404)
        if not pixai_cdn_url_ok(url):
            return ("forbidden host", 403)
        try:
            r = _rq.get(url, timeout=20)
            if r.status_code != 200:
                return ("upstream %d" % r.status_code, 502)
            resp = app.response_class(r.content,
                                      mimetype=r.headers.get("content-type", "image/webp"))
            resp.headers["Cache-Control"] = "public, max-age=86400"
            return harden_file_response(resp, _up.urlparse(url).path.rsplit("/", 1)[-1])
        except Exception:                                        # noqa: BLE001
            return ("fetch failed", 502)
