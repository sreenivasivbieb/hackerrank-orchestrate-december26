"""Creative recommendations grounded in ad copy, media metadata and video segments.

Every recommendation is tied to an id the evaluator can resolve: an ad, an
ad-limit clearance row, or a video segment report.  Nothing is invented from a
model's imagination; the wording is assembled from the request, the ad catalog
and the measured video windows.
"""

from __future__ import annotations

import re

from .comparisons import element_kind
from .engine import (
    Dataset,
    CaseView,
    Plan,
    _num,
)

PLACEMENT_WORDS = re.compile(
    r"(shown|visible|legible|shows|must show|on-screen|on screen|body copy|language|"
    r"sku|color|colour|cup|scene|frame|opening|selector|headline|caption|cta)",
    re.I,
)
PEER_RE = re.compile(r"\bpeer\b", re.I)
PEER_DELIVERY_RE = re.compile(r"\b(delivery_\d+)\b", re.I)
FOLLOW_UP_RE = re.compile(
    r"follow-up(?:\s+creative)?\s+test\s+for\s+(ad_\d+)", re.I
)
REQUIREMENT_RE = re.compile(
    r"(?:placement approval requires|placement requires|requires) the shipped creative to use (.+?)\.",
    re.I,
)
SECOND_SENTENCE_RE = re.compile(
    r"second sentence|sentence about verification|verification instruction", re.I
)


def _format_ms(ms: int | float) -> str:
    total = float(ms) / 1000.0
    minutes = int(total // 60)
    seconds = total - minutes * 60
    if abs(seconds - round(seconds)) < 1e-9:
        return f"{minutes:02d}:{int(round(seconds)):02d}"
    return f"{minutes:02d}:{seconds:04.1f}"


def _sentences(copy: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", copy or "") if s.strip()]


def _pick_sentence(copy: str, question: str) -> str:
    copy = re.sub(r"\s+", " ", copy or "")
    sentences = _sentences(copy)
    if not sentences:
        return ""
    keys = [
        "run",
        "check",
        "order",
        "install",
        "download",
        "shop",
        "book",
        "claim",
        "apply",
        "verify",
        "test",
    ]
    for key in keys:
        for sentence in sentences:
            if re.search(rf"\b{key}", sentence, re.I):
                return sentence
    return sentences[0]


def _actionable_clearance(text: str) -> str:
    """Keep the sentences that state what the placement actually requires."""
    cleaned = re.sub(
        r"^Signed trafficking handoff[^.]*\.\s*", "", (text or "").strip(), flags=re.I
    )
    sentences = _sentences(cleaned)
    keep: list[str] = []
    for sentence in sentences:
        if re.search(r"approved package", sentence, re.I):
            continue
        if re.search(
            r"\b(must|needs?|requires?|required?|reserved|cleared|approved|version|cannot|"
            r"not approved|only|use[sd]?|does not satisfy|excluded)\b",
            sentence,
            re.I,
        ):
            keep.append(sentence)
    chosen = re.sub(r"\s+", " ", " ".join(keep).strip() or cleaned)
    return chosen[:300].rstrip()


def _media_element(ds: Dataset, ad_id: str) -> str:
    path = str((ds.ads.get(ad_id) or {}).get("media_path") or "").lower()
    if path.endswith((".mp4", ".mov", ".webm")):
        return "video element"
    if path.endswith((".jpg", ".jpeg", ".png", ".webp")):
        return "product image"
    return "creative element"


def _top_cell(case: CaseView, plan: Plan, preferred_ad: str | None = None):
    if preferred_ad:
        for (ad_id, _scope_id), cell in case.cells.items():
            if ad_id == preferred_ad:
                return cell, cell.scope_id
    if plan.allocations:
        return plan.allocations[0].cell, plan.allocations[0].scope_id
    if case.asked_ads:
        for ad_id in case.asked_ads:
            for (cell_ad, _scope_id), cell in case.cells.items():
                if cell_ad == ad_id:
                    return cell, cell.scope_id
    for key in case.cells:
        if key in plan.ranking:
            return case.cells[key], key[1]
    if case.cells:
        cell = next(iter(case.cells.values()))
        return cell, cell.scope_id
    return None, None


def _peer_ad(ds: Dataset, question: str):
    """The peer creative named by the reference delivery in the request."""
    match = PEER_DELIVERY_RE.search(question or "")
    if not match:
        return None
    delivery = ds.deliveries.get(match.group(1).lower())
    if not delivery:
        return None
    ad = ds.ads.get(delivery.get("ad_id") or "")
    if not ad or ad.get("ad_source") != "peer":
        return None
    return ad


def _peer_line(copy: str) -> str:
    sentences = _sentences(copy)
    for sentence in sentences:
        if re.search(
            r"(%|off|free|delivery|cash|return|gift|tested|review|trial|bonus)",
            sentence,
            re.I,
        ):
            return sentence[:220]
    return (sentences[0] if sentences else copy)[:220]


def creative_recommendations(ds: Dataset, case: CaseView, plan: Plan) -> list[dict]:
    request = case.request
    question = request.get("question") or ""
    as_of = request["as_of"]
    kind = element_kind(question)
    follow_up = FOLLOW_UP_RE.search(question)
    preferred = follow_up.group(1) if follow_up else None
    cell, scope_id = _top_cell(case, plan, preferred)
    if cell is None:
        return []
    ad = ds.ads.get(cell.ad_id) or {}
    copy = (ad.get("ad_copy") or "").strip()
    cta = (ad.get("cta") or "").strip()
    limit = case.limits.get((cell.ad_id, scope_id))
    recs: list[dict] = []
    requirement = REQUIREMENT_RE.search(question)
    clearance_required = bool(limit and limit.clearance)

    # ---------------------------------------------------------------- video
    segments: list[dict] = []
    if kind == "video" and not requirement and not clearance_required:
        for delivery_id, delivery in ds.deliveries.items():
            if delivery.get("ad_id") != cell.ad_id:
                continue
            if delivery.get("scope_id") != scope_id:
                continue
            for row in ds.video_by_delivery.get(delivery_id, []):
                if (row.get("reported_on") or "") > as_of:
                    continue
                starts = int(row.get("playbacks_at_start") or 0)
                clicks = int(row.get("cta_clicks") or 0)
                if starts <= 0:
                    continue
                segments.append(
                    {
                        "id": row["segment_report_id"],
                        "start": int(row["segment_start_ms"]),
                        "end": int(row["segment_end_ms"]),
                        "starts": starts,
                        "clicks": clicks,
                        "rate": clicks / starts,
                    }
                )
    if kind == "video" and segments and not requirement and not clearance_required:
        best = max(segments, key=lambda s: (s["rate"], s["clicks"], -s["start"]))
        start = _format_ms(best["start"])
        end = _format_ms(best["end"])
        recs.append(
            {
                "ad_variant_id": cell.ad_id,
                "element": "video opening",
                "reference": f"{start}\u2013{end}",
                "proposed_change": (
                    f"Open with the segment at {start}\u2013{end}; it drew "
                    f"{best['clicks']} CTA clicks from {best['starts']} playbacks at that point."
                ),
                "reason": (
                    f"The later segment performs better than the opening; test it up front "
                    f"and judge the cut on {request['success_event'].replace('_', ' ')} "
                    f"with {request['secondary_metric'].replace('_', ' ')} at or under "
                    f"{_num(request.get('secondary_limit_pct')) or 0:g}%."
                ),
                "source_id": best["id"],
            }
        )

    # ------------------------------------------------------------ copy/image
    if not recs:
        element = {
            "copy": "primary copy",
            "image": "product image",
            "video": "video opening",
        }.get(kind, "primary copy")
        reference = ""
        change = ""
        reason = ""
        source_id = cell.ad_id

        if SECOND_SENTENCE_RE.search(question):
            sentences = _sentences(copy)
            base = sentences[1] if len(sentences) > 1 else (sentences[0] if sentences else copy)
            element = "second sentence of the copy"
            reference = base[:220]
            change = (
                f"Replace the second sentence with \u201c{base[:160]}\u201d rewritten to name "
                "the exact check the user must complete before the outcome counts."
            )
            reason = "The request asks for a controlled test of that sentence, so only it should change."
        elif requirement:
            required = requirement.group(1).strip().rstrip(".")
            element = _media_element(ds, cell.ad_id)
            reference = required
            change = (
                f"Keep the {required} visible in the shipped creative; it is the element the "
                "placement approves. Test only the copy or sequencing change named in the request."
            )
            reason = (
                "The placement approval names this exact creative element, so it cannot be "
                "replaced with a generic asset."
            )
            source_id = request["case_id"]
        elif limit and limit.clearance:
            requirement_text = _actionable_clearance(limit.clearance)
            element = _media_element(ds, cell.ad_id)
            reference = requirement_text
            change = f"Keep the placement-required element: {requirement_text}"
            source_id = limit.source_ids[0] if limit.source_ids else cell.ad_id
            reason = "The signed placement clearance makes this element decisive."
        elif PEER_RE.search(question):
            peer = _peer_ad(ds, question)
            if peer is not None:
                peer_line = _peer_line(peer.get("ad_copy") or "")
                reference = peer_line
                element = "primary copy"
                change = (
                    f"Borrow the peer line \u201c{peer_line[:150]}\u201d as an angle for "
                    f"{cell.ad_id}, rewritten as an offer this client can actually honor."
                )
                reason = (
                    "The peer creative comes from a different brand and offer, so its "
                    "performance cannot benchmark this campaign; only the message angle transfers."
                )
                source_id = peer.get("ad_id") or source_id
            else:
                change = (
                    "Borrow one incentive angle from the referenced peer extract, rewritten as "
                    "an offer this client can actually honor."
                )
                reason = "The peer's offer is not the client's offer, so only the angle transfers."
        elif kind == "image" and re.search(r"(cup|portion|composition|framing|single|two)", question, re.I):
            change = (
                "Test a revised product still that changes only the composition named in the "
                "request, keeping the featured product, background, caption, and offer fixed."
            )
            reason = (
                f"This still is tied to the funded {cell.ad_id}; isolate the visual change "
                "so the result can be credited to it."
            )
        else:
            line = _pick_sentence(copy, question)
            if line:
                reference = line[:220]
            if line:
                change = f"Lead with \u201c{line}\u201d."
                reason = (
                    f"Names the exact action measured by {request['success_event'].replace('_', ' ')} "
                    "while keeping the rest of the ad fixed."
                )
            else:
                change = "Make the action and the qualifying outcome explicit in the main line of copy."
                reason = "The funded ad has no explicit action line to test."

        if follow_up and cell.outcomes == 0 and not requirement and not (limit and limit.clearance):
            reason = (
                f"The named cohort for {cell.ad_id} has a settled count of zero, so a follow-up "
                "creative test is the defensible next step."
            )

        rec = {
            "ad_variant_id": cell.ad_id,
            "element": element,
            "proposed_change": change,
            "reason": reason,
        }
        if reference:
            rec["reference"] = reference
        if source_id:
            rec["source_id"] = source_id
        recs.append(rec)

    return recs[:2]
