/* =========================================================================
   loom-timeline-core.js — THE iMOVIE TIMELINE EXPORT, the board's half of it.

   Export ▾ → "Timeline for iMovie". This says WHAT is in the cut: every rendered shot in board
   order, its ★ take's clip, trims and crop, its code, title and act, and whether it has its own
   sound. The server measures the clips and writes the timeline file, because its times are whole
   frames of each clip's own rate, which the board doesn't know (moonglade/loom_timeline.py).

   The ★ take is read through selectedTakeView, as Play, ⇧ Render and the EDL read it, so all four
   use the same trims. "Own sound" is loom-bed-core.js's one definition: the music dips under it.

   Same discipline as the other pure modules: NO React, no DOM, no window, no fetch.
   ========================================================================= */

import { flat } from "./loom-core.js";
import { selectedTakeView } from "./loom-takes-core.js";
import { hasOwnAudio } from "./loom-bed-core.js";

const num = (v) => { const n = Number(v); return Number.isFinite(n) ? n : null; };

/** timelinePlan(project) -> {shots: [{mid, code, title, act, in, out, crop, own_audio}], skipped} */
export const timelinePlan = (project) => {
  const shots = [], skipped = [];
  (project && Array.isArray(project.acts) ? flat(project) : []).forEach((e) => {
    const v = selectedTakeView(e.c);
    if (!v || !v.mid) { skipped.push(e.code); return; }
    shots.push({ mid: String(v.mid), code: e.code, title: String(e.c.title || ""), act: String((e.a && e.a.name) || ""),
      in: num(v.trimIn) || 0, out: v.trimOut != null ? num(v.trimOut) : null, crop: v.crop || null,
      own_audio: hasOwnAudio(e.c, project) });
  });
  return { shots, skipped };
};
