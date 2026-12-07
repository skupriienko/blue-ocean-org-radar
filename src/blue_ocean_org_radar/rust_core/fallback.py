"""Pure-Python fallback parity engine for blue-ocean-org-radar."""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _as_float(val: Any) -> float | None:
    if isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    return None


def _extract_features(profile: Mapping[str, Any]) -> dict[str, float]:
    out: dict[str, float] = {}
    feats_raw = profile.get("features")
    feats = feats_raw if isinstance(feats_raw, Mapping) else profile
    for k, v in feats.items():
        if k == "name" or not isinstance(k, str):
            continue
        num = _as_float(v)
        if num is not None:
            norm_k = k.strip().lower()
            if norm_k:
                out[norm_k] = _clamp(num, 0.0, 10.0)
    return out


def ping() -> dict[str, Any]:
    return {
        "pong": True,
        "worker": "python-fallback",
        "forbid_unsafe": True,
    }


def analyze_errc_canvas(
    our_profile: Mapping[str, Any],
    competitors: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    our_feats = _extract_features(our_profile)
    all_keys: set[str] = set(our_feats.keys())
    comp_profiles: list[tuple[str, dict[str, float]]] = []

    for idx, comp in enumerate(competitors):
        name_raw = comp.get("name")
        name = name_raw if isinstance(name_raw, str) else f"competitor_{idx}"
        feats = _extract_features(comp)
        all_keys.update(feats.keys())
        comp_profiles.append((name, feats))

    sorted_keys = sorted(all_keys)
    our_active = {k for k, v in our_feats.items() if v > 0.0}
    our_norm = math.sqrt(sum(v * v for v in our_feats.values()))

    comp_sims: list[dict[str, Any]] = []
    sum_cos = 0.0
    sum_jaccard = 0.0

    for cname, cfeats in comp_profiles:
        dot = 0.0
        c_norm_sq = 0.0
        for k in sorted_keys:
            ov = our_feats.get(k, 0.0)
            cv = cfeats.get(k, 0.0)
            dot += ov * cv
            c_norm_sq += cv * cv
        c_norm = math.sqrt(c_norm_sq)
        if our_norm == 0.0 or c_norm == 0.0:
            cos = 0.0
        else:
            cos = _clamp(dot / (our_norm * c_norm), 0.0, 1.0)

        c_active = {k for k, v in cfeats.items() if v > 0.0}
        union_cnt = len(our_active | c_active)
        jac = (len(our_active & c_active) / union_cnt) if union_cnt > 0 else 0.0

        sum_cos += cos
        sum_jaccard += jac
        comp_sims.append({
            "name": cname,
            "cosine_similarity": round(cos, 4),
            "jaccard_similarity": round(jac, 4),
        })

    comp_count = len(comp_profiles)
    mean_cos = (sum_cos / comp_count) if comp_count > 0 else 0.0
    mean_jaccard = (sum_jaccard / comp_count) if comp_count > 0 else 0.0

    eliminate: list[str] = []
    reduce_list: list[str] = []
    raise_list: list[str] = []
    create: list[str] = []

    for k in sorted_keys:
        our_v = our_feats.get(k, 0.0)
        comp_avg = (sum(f.get(k, 0.0) for _, f in comp_profiles) / comp_count) if comp_count > 0 else 0.0
        if comp_avg >= 6.0 and our_v == 0.0:
            eliminate.append(k)
        elif our_v > 0.0 and comp_avg >= 7.0 and abs(our_v - comp_avg) <= 1.5:
            reduce_list.append(k)
        elif our_v >= 5.0 and comp_avg == 0.0:
            create.append(k)
        elif our_v > comp_avg + 1.5 and comp_avg > 0.0:
            raise_list.append(k)

    crowding = round(_clamp(mean_cos * 100.0, 0.0, 100.0), 2)
    differentiation = round(_clamp(100.0 - crowding, 0.0, 100.0), 2)

    return {
        "competitor_count": comp_count,
        "red_ocean_crowding_0_100": crowding,
        "blue_ocean_differentiation_0_100": differentiation,
        "mean_jaccard": round(mean_jaccard, 4),
        "eliminate": eliminate,
        "reduce": reduce_list,
        "raise": raise_list,
        "create": create,
        "competitor_similarities": comp_sims,
        "backend": "python",
    }


def scan_shoshin_outliers(
    records: Sequence[Mapping[str, Any]],
    *,
    max_rate: float = 0.02,
    severity_threshold: float = 0.75,
) -> dict[str, Any]:
    m_rate = _clamp(float(max_rate), 0.0, 1.0)
    sev_t = _clamp(float(severity_threshold), 0.0, 1.0)

    total = 0
    sum_sent = 0.0
    raw_outliers: list[tuple[float, str, float, float, str]] = []

    for idx, rec in enumerate(records):
        total += 1
        id_raw = rec.get("id")
        rid = id_raw if isinstance(id_raw, str) else f"rec_{idx}"
        sent = _clamp(_as_float(rec.get("sentiment_score")) or 0.0, -1.0, 1.0)
        sev = _clamp(_as_float(rec.get("severity")) or 0.0, 0.0, 1.0)
        churn = _clamp(_as_float(rec.get("churn_risk")) or 0.0, 0.0, 1.0)
        text_raw = rec.get("text")
        text = text_raw if isinstance(text_raw, str) else ""

        sum_sent += sent
        if sent <= -0.5 and (sev >= sev_t or churn >= sev_t):
            raw_outliers.append((max(sev, churn), rid, sent, churn, text))

    raw_outliers.sort(key=lambda x: (-x[0], x[1]))
    mean_sentiment = (sum_sent / total) if total > 0 else 0.0
    outlier_count = len(raw_outliers)
    outlier_rate = (outlier_count / total) if total > 0 else 0.0
    rare_outlier_alert = outlier_count > 0 and (outlier_rate <= m_rate or mean_sentiment > 0.0)

    outliers = [
        {
            "id": rid,
            "sentiment_score": round(sent, 4),
            "severity": round(sev, 4),
            "churn_risk": round(churn, 4),
            "text": text,
        }
        for sev, rid, sent, churn, text in raw_outliers
    ]

    return {
        "total_records": total,
        "mean_sentiment": round(mean_sentiment, 4),
        "outlier_count": outlier_count,
        "outlier_rate": round(outlier_rate, 4),
        "rare_outlier_alert": rare_outlier_alert,
        "outliers": outliers,
        "backend": "python",
    }


def score_luhmann_autopoiesis(messages: Sequence[Any]) -> dict[str, Any]:
    topic_counts: dict[str, int] = {}
    parsed_msgs: list[tuple[str, str, float, str]] = []

    for idx, item in enumerate(messages):
        if isinstance(item, Mapping):
            id_raw = item.get("id")
            mid = id_raw if isinstance(id_raw, str) else f"msg_{idx}"
            topic_raw = item.get("topic")
            topic = topic_raw.strip().lower() if isinstance(topic_raw, str) else "general"
            urg_raw = _as_float(item.get("urgency"))
            urgency = _clamp(urg_raw if urg_raw is not None else 0.5, 0.0, 1.0)
            text_raw = item.get("text")
            text = text_raw.strip() if isinstance(text_raw, str) else ""
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
            parsed_msgs.append((mid, topic, urgency, text))
        elif isinstance(item, str):
            mid = f"msg_{idx}"
            topic = "general"
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
            parsed_msgs.append((mid, topic, 0.5, item.strip()))

    msg_count = len(parsed_msgs)
    unique_topics = len(topic_counts)
    coupled_msgs = sum(1 for _, t, _, _ in parsed_msgs if topic_counts.get(t, 0) >= 2)
    coupling_index = _clamp((coupled_msgs / msg_count) if msg_count > 0 else 0.0, 0.0, 1.0)
    autopoiesis_score = round(coupling_index * 100.0, 2)

    daily_signal: dict[str, Any] | None = None
    if parsed_msgs:
        best = max(
            parsed_msgs,
            key=lambda x: (x[2] + (topic_counts.get(x[1], 1) * 0.05), x[0]),
        )
        # Note: tie-breaker in Rust is b.0.cmp(&a.0) which picks lexicographically smaller id on tie;
        # use (-salience, id) with min() to match Rust's tie-breaking exactly.
        best = min(
            parsed_msgs,
            key=lambda x: (-(x[2] + (topic_counts.get(x[1], 1) * 0.05)), x[0]),
        )
        daily_signal = {
            "id": best[0],
            "topic": best[1],
            "urgency": round(best[2], 4),
            "summary": best[3],
        }

    return {
        "message_count": msg_count,
        "unique_topics": unique_topics,
        "topic_coupling_index": round(coupling_index, 4),
        "autopoiesis_score_0_100": autopoiesis_score,
        "daily_signal": daily_signal,
        "backend": "python",
    }
