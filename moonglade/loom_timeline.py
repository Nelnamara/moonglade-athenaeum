"""
moonglade/loom_timeline.py
==========================
The Loom's "Timeline for iMovie" export: the timeline file (Apple's FCPXML), the names its clips
carry, and the measurements it needs. The route is moonglade/routes_loom.py's
`/api/loom/export-timeline`; the shot list it is given is loom/src/loom-timeline-core.js's.

What iMovie was SEEN to open (10.4.4, the owner's Mac, 2026-12-26): FCPXML 1.10, one asset per
shot, each clip found by an address relative to the timeline file, a marker on every shot. Apple
does not list iMovie as opening these files, so the shape here stays the shape that was tried.

A timeline file is all whole frames. Each shot's in and out are whole frames of its own clip and
its length is whole frames of the cut, so shots meet exactly however many there are.
"""
import json
import re
import unicodedata
from collections import Counter
from fractions import Fraction
from urllib.parse import quote
from xml.sax.saxutils import quoteattr

from moonglade import media_tools as _media_tools
from moonglade.loom_files import LOOM_BED_DUCK_DB, LOOM_BED_FADE_IN, LOOM_BED_FADE_OUT, loom_bed_windows

CLIP_DIR = "Clips"
MUSIC_DIR = "Music"
# What iMovie reads. Anything else in the library is named in MISSING.txt instead.
CLIP_EXTS = (".mp4", ".mov", ".m4v")
# Music it reads as it is; the rest is converted to .m4a on the way in.
MUSIC_AS_IS = ("mp3", "wav", "m4a")
# Up to this far from 16:9 a clip fills the frame; past it the whole picture shows, with bars.
FILL_TOLERANCE = 0.03
DUCK_RAMP_S = 0.25

# The frame rates an iMovie project can have, by Apple's name for each at 1080p.
_RATES = {Fraction(24): "24", Fraction(25): "25", Fraction(30): "30", Fraction(50): "50",
          Fraction(60): "60", Fraction(24000, 1001): "2398", Fraction(30000, 1001): "2997",
          Fraction(60000, 1001): "5994"}

HOW_TO = (
    "HOW TO OPEN THIS IN IMOVIE (Mac)\r\n"
    "\r\n"
    "1. Keep everything in this folder together. The timeline looks for its clips beside it.\r\n"
    "2. Right-click the .fcpxml file and choose Open With > Other...\r\n"
    "3. Set Enable to All Applications and pick iMovie. Tick Always Open With to make a\r\n"
    "   double-click work from then on.\r\n"
    "\r\n"
    "The storyboard arrives as a project of its own: every shot in order, its trim still\r\n"
    "adjustable, and a marker with its number, shot code and name.\r\n"
    "\r\n"
    "If iMovie won't open it, import the Clips folder instead, choose View > Sort Clips By >\r\n"
    "Name, select them all and drag them to the timeline. They are numbered in order. Those are\r\n"
    "the whole clips, so the trims have to be made again.\r\n"
)


def clean_text(s, limit=80):
    """One line of text safe in an XML 1.0 attribute: control characters, lone surrogates and
    the two non-characters gone, runs of space collapsed."""
    s = re.sub("[\x00-\x1f\x7f-\x9f\ud800-\udfff\ufffe\uffff\u2028\u2029]", " ", str(s or ""))
    return re.sub(r"\s+", " ", s).strip()[:limit].strip()


def shot_names(i, total, code, title):
    """(label, file stem) for shot `i` (from 1) of `total`: "04_A04_Night watch". The label keeps
    the title as written; the file name keeps what is plain ASCII of it. The number and the code
    are always there, so an unnamed shot can still be told apart and the clips sort in order."""
    code = re.sub(r"[^A-Za-z0-9]", "", str(code or ""))[:8] or "SHOT"
    head = "%0*d_%s" % (max(2, len(str(total))), i, code)
    title = clean_text(title)
    plain = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii")
    plain = re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9 ()_-]", "", plain)).strip()[:48].strip()
    return head + ("_" + title if title else ""), head + ("_" + plain if plain else "")


def _rate(text):
    try:
        f = Fraction(str(text))
    except (ValueError, ZeroDivisionError):
        return None
    return f if 1 <= f <= 240 else None


def probe_clip(path):
    """{w, h, rate, frames, audio, audio_rate, audio_channels} for a clip, or None when it can't
    be measured. A header read, nothing decoded. Never raises."""
    r = _media_tools.run_ffprobe(
        ["-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate,avg_frame_rate,nb_frames,duration,sample_rate,"
         "channels:stream_disposition=attached_pic:format=duration", "-of", "json", str(path)],
        timeout=_media_tools.PROBE_TIMEOUT)
    if not r.ok:
        return None
    try:
        d = json.loads(r.stdout)
        streams = d.get("streams") or []
        v = next(s for s in streams if s.get("codec_type") == "video"
                 and not (s.get("disposition") or {}).get("attached_pic"))
        a = next((s for s in streams if s.get("codec_type") == "audio"), None)
        rate = _rate(v.get("r_frame_rate")) or _rate(v.get("avg_frame_rate"))
        w, h = int(v["width"]), int(v["height"])
        n = str(v.get("nb_frames") or "")
        dur = v.get("duration") or (d.get("format") or {}).get("duration")
        frames = int(n) if n.isdigit() else int(float(dur) * rate + Fraction(1, 2))
        if not rate or w <= 0 or h <= 0 or frames <= 0:
            return None
        return {"w": w, "h": h, "rate": rate, "frames": frames, "audio": a is not None,
                "audio_rate": int((a or {}).get("sample_rate") or 48000),
                "audio_channels": int((a or {}).get("channels") or 2)}
    except (StopIteration, KeyError, TypeError, ValueError, OverflowError):
        return None


def probe_music(path):
    """{dur, rate, channels} for a music file, or None."""
    r = _media_tools.run_ffprobe(
        ["-v", "error", "-select_streams", "a:0", "-show_entries",
         "stream=sample_rate,channels:format=duration", "-of", "json", str(path)],
        timeout=_media_tools.PROBE_TIMEOUT)
    if not r.ok:
        return None
    try:
        d = json.loads(r.stdout)
        s = d["streams"][0]
        dur = float(d["format"]["duration"])
        return {"dur": dur, "rate": int(s["sample_rate"]), "channels": int(s["channels"])} if dur > 0 else None
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def cut_rate(rates):
    """The project's frame rate: the one most shots have (the first of a tie), among the rates an
    iMovie project can have; 30 when no shot has one."""
    c = Counter(r for r in rates if r in _RATES)
    return c.most_common(1)[0][0] if c else Fraction(30)


def _half_up(x):
    return int(x + Fraction(1, 2))


def shot_frames(tin, tout, clip, rate):
    """(first frame, in the clip's own frames; length, in the cut's frames) for a trim in seconds.
    Always inside the clip and never empty."""
    total = Fraction(clip["frames"]) / clip["rate"]
    first = min(max(0, _half_up(Fraction(tin or 0) * clip["rate"])), clip["frames"] - 1)
    start = Fraction(first) / clip["rate"]
    end = total if tout is None else min(total, Fraction(_half_up(Fraction(tout) * clip["rate"])) / clip["rate"])
    n = _half_up((end - start) * rate)
    # Never past the clip's last frame: a rounded-up length would ask for one that isn't there.
    if start + Fraction(n) / rate > total:
        n = int((total - start) * rate)
    return first, max(1, n)


def _t(frames, rate):
    """`frames` at `rate` as the rational seconds the format wants: "388/30s"."""
    return "0s" if not frames else "%d/%ds" % (frames * rate.denominator, rate.numerator)


def _frame_len(rate):
    """One frame's length the way Apple writes it: "100/3000s" at 30, "1001/30000s" at 29.97."""
    k = 100 if rate.denominator == 1 else 1
    return "%d/%ds" % (rate.denominator * k, rate.numerator * k)


def _picture(shot):
    """How the clip sits in the 1080p frame: the shot's own crop, or filling it when the clip is
    16:9 near enough, or (nothing said) the whole picture with bars. A crop's edges are given as
    percentages of the clip's HEIGHT, all four of them."""
    c, clip = shot.get("crop"), shot["clip"]
    aspect = clip["w"] / clip["h"]
    if c:
        return ('<adjust-crop mode="crop"><crop-rect left="%.4f" top="%.4f" right="%.4f" bottom="%.4f"/></adjust-crop>'
                % (c["x"] * aspect * 100, c["y"] * 100, max(0.0, 1 - c["x"] - c["w"]) * aspect * 100,
                   max(0.0, 1 - c["y"] - c["h"]) * 100))
    return '<adjust-conform type="fill"/>' if abs(aspect / (16 / 9) - 1) <= FILL_TOLERANCE else ""


def _music_volume(level, length, windows, rate):
    """The music's level: the Loom's own rules (Play and Render follow the same ones), as one
    volume adjustment. It dips under a shot with its own sound, fades in over 2 s and out over 3."""
    level = max(-24, min(0, int(round(level))))
    low = level + LOOM_BED_DUCK_DB
    secs = float(Fraction(length) / rate)
    fr = lambda s: _t(_half_up(Fraction(s) * rate), rate)   # noqa: E731
    fades = ('<fadeIn type="easeIn" duration="%s"/><fadeOut type="easeOut" duration="%s"/>'
             % (fr(min(LOOM_BED_FADE_IN, secs / 2)), fr(min(LOOM_BED_FADE_OUT, secs / 2))))
    edge = 0.5 / float(rate)
    if len(windows) == 1 and windows[0][0] <= edge and windows[0][1] >= secs - edge:
        level, windows = low, []                             # under every shot: one steady level
    keys, last = [], -1
    for a, b in windows:
        for at, db in ((a - DUCK_RAMP_S, level), (a, low), (b, low), (b + DUCK_RAMP_S, level)):
            f = _half_up(Fraction(max(0.0, at)) * rate)
            if last < f <= length:
                keys.append('<keyframe time="%s" value="%ddB"/>' % (_t(f, rate), db))
                last = f
    if keys and windows[0][0] <= edge:                       # it opens ducked
        keys[0] = '<keyframe time="0s" value="%ddB"/>' % low
    anim = "<keyframeAnimation>%s</keyframeAnimation>" % "".join(keys) if keys else ""
    return ('<adjust-volume amount="%ddB"><param name="amount" value="%ddB">%s%s</param></adjust-volume>'
            % (level, level, fades, anim))


def build_fcpxml(name, shots, music=None):
    """The timeline file's text.

    shots   in cut order: {label, act, file, clip, tin, tout, crop, own_audio}. `clip` is
            probe_clip's answer, `file` the name inside CLIP_DIR.
    music   {label, file, info, db} with probe_music's answer in `info`, or None."""
    rate = cut_rate([s["clip"]["rate"] for s in shots])
    formats, assets, spine, spans, at = {}, [], [], [], 0
    timed = [shot_frames(s.get("tin"), s.get("tout"), s["clip"], rate) for s in shots]
    cut = sum(n for _f, n in timed)
    for _f, n in timed:
        spans.append(float(Fraction(n) / rate))

    music_xml = ""
    if music:
        i = music["info"]
        have = int(Fraction(i["dur"]) * rate)
        length = max(1, min(have, cut))
        wins = loom_bed_windows(spans, [s.get("own_audio") for s in shots], float(Fraction(length) / rate))
        first = timed[0][0]
        # Attached to the first shot, under it: its place is given on that shot's own clock.
        music_xml = ('<asset-clip ref="music" lane="-1" name=%s offset="%s" start="0s" duration="%s" audioRole="music">%s</asset-clip>'
                     % (quoteattr(music["label"]), _t(first, shots[0]["clip"]["rate"]), _t(length, rate),
                        _music_volume(music["db"], length, wins, rate)))

    for k, (s, (first, n)) in enumerate(zip(shots, timed), 1):
        c = s["clip"]
        fid = formats.setdefault((c["w"], c["h"], c["rate"]), "r%d" % (len(formats) + 2))
        sound = (' hasAudio="1" audioSources="1" audioChannels="%d" audioRate="%d"'
                 % (c["audio_channels"], c["audio_rate"])) if c["audio"] else ""
        assets.append('<asset id="a%d" name=%s start="0s" duration="%s" hasVideo="1" format="%s" videoSources="1"%s>'
                      '<media-rep kind="original-media" src=%s/></asset>'
                      % (k, quoteattr(s["label"]), _t(c["frames"], c["rate"]), fid, sound,
                         quoteattr("./" + CLIP_DIR + "/" + quote(s["file"]))))
        start = _t(first, c["rate"])
        act = clean_text(s.get("act"))
        spine.append('<asset-clip ref="a%d" name=%s offset="%s" start="%s" duration="%s" format="%s" tcFormat="NDF" audioRole="dialogue">'
                     '%s%s<marker start="%s" duration="%s" value=%s/></asset-clip>'
                     % (k, quoteattr(s["label"]), _t(at, rate), start, _t(n, rate), fid, _picture(s),
                        music_xml if k == 1 else "", start, _t(1, c["rate"]),
                        quoteattr(s["label"] + (" · " + act if act else ""))))
        at += n
    if music:
        i = music["info"]
        assets.append('<asset id="music" name=%s start="0s" duration="%s" hasAudio="1" audioSources="1" audioChannels="%d" audioRate="%d">'
                      '<media-rep kind="original-media" src=%s/></asset>'
                      % (quoteattr(music["label"]), _t(int(Fraction(i["dur"]) * rate) or 1, rate), i["channels"], i["rate"],
                         quoteattr("./" + MUSIC_DIR + "/" + quote(music["file"]))))
    fmts = ['<format id="r1" name="FFVideoFormat1080p%s" frameDuration="%s" width="1920" height="1080" colorSpace="1-1-1 (Rec. 709)"/>'
            % (_RATES[rate], _frame_len(rate))]
    fmts += ['<format id="%s" frameDuration="%s" width="%d" height="%d"/>' % (fid, _frame_len(r), w, h)
             for (w, h, r), fid in formats.items()]
    title = quoteattr(clean_text(name) or "Storyboard")
    return "\n".join(
        ['<?xml version="1.0" encoding="UTF-8"?>', "<!DOCTYPE fcpxml>", '<fcpxml version="1.10">', "<resources>"]
        + fmts + assets
        + ["</resources>", "<library><event name=%s><project name=%s>" % (title, title)
           + '<sequence format="r1" duration="%s" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>' % _t(cut, rate)]
        + spine + ["</spine></sequence></project></event></library>", "</fcpxml>", ""])
