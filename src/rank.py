
from dataclasses import dataclass, field
from typing import Optional

from .schema import Product, Query

FEATURE_WEIGHT = {
    "anc": 3,
    "gps": 2,
    "heart_rate": 2,
    "spatial_audio": 2,
    "wireless_charging": 1.5,
}


@dataclass
class Ranked:
    product: Product
    score: float
    matches: list = field(default_factory=list)
    misses: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    contradiction: bool = False
    over_budget: float = 0.0


@dataclass
class RankResult:
    top: Optional[Ranked]
    alternatives: list
    upsell: Optional[Product]
    upsell_gains: list
    avoid: list


def check_need(p: Product, need: str) -> str:
    if need == "waterproof":
        if p.water == "waterproof":
            return "yes"
        if p.water == "water_resistant":
            return "partial"
        return "no"

    if need == "water_resistant":
        return "yes" if p.water in ("waterproof", "water_resistant") else "no"

    if need == "lightweight":
        return "yes" if p.lightweight else "no"

    if need == "durable":
        return "no" if p.review_durability_issue else "yes"

    return "yes" if need in p.features else "no"


def score_product(p: Product, q: Query) -> Ranked:
    score = p.rating
    result = Ranked(product=p, score=0)

    for need in q.needs:
        status = check_need(p, need)

        if status == "yes":
            score += 5 if need == "waterproof" else 3
            result.matches.append(need)

        elif status == "partial":
            score -= 2
            result.misses.append(need)

        else:
            score -= 5 if need == "waterproof" else 4
            result.misses.append(need)

    wants_water = (
        "waterproof" in q.needs
        or "water_resistant" in q.needs
    )

    if wants_water and p.review_waterproof_contradiction:
        score -= 12
        result.contradiction = True
        result.warnings.append(
            "claims water protection, but reviewers say water gets in"
        )

    if "durable" in q.needs and p.review_durability_issue:
        result.warnings.append("reviewers report durability problems")

    if q.wants_basic:
        score -= p.price / 20

    result.score = score
    return result


def find_upsell(top: Ranked, ranked: list, q: Query):
    if top.contradiction:
        return None, []

    best = None
    top_product = top.product

    for result in ranked:
        product = result.product

        if product.id == top_product.id:
            continue

        if product.price <= top_product.price:
            continue

        if q.max_price is not None and product.price > q.max_price:
            continue

        if result.contradiction or result.misses:
            continue

        if product.rating < top_product.rating:
            continue

        if product.price > min(
            top_product.price * 2.5,
            top_product.price + 40
        ):
            continue

        gains = [
            feature for feature in product.features
            if feature not in top_product.features
        ]

        if not gains:
            continue

        key = (
            sum(FEATURE_WEIGHT.get(feature, 1) for feature in gains),
            -product.price
        )

        if best is None or key > best[0]:
            best = (key, product, gains)

    if best is None:
        return None, []

    gains = sorted(
        best[2],
        key=lambda feature: -FEATURE_WEIGHT.get(feature, 1)
    )

    return best[1], gains


def rank(candidates: list, q: Query) -> RankResult:
    # Never recommend products above the user's budget
    if q.max_price is not None:
        candidates = [
            p for p in candidates
            if p.price <= q.max_price
        ]

    ranked_all = [
        score_product(p, q)
        for p in candidates
    ]

    ranked_all.sort(
        key=lambda result: result.score,
        reverse=True
    )

    if not ranked_all:
        return RankResult(None, [], None, [], [])

    avoid = [
        result for result in ranked_all
        if result.contradiction
    ]

    # Strict waterproof requirement:
    # Water-resistant products are NOT waterproof.
    eligible = [
        result for result in ranked_all
        if not result.contradiction
        and (
            "waterproof" not in q.needs
            or check_need(result.product, "waterproof") == "yes"
        )
    ]

    if not eligible:
        return RankResult(None, [], None, [], avoid)

    top = eligible[0]

    upsell, gains = find_upsell(top, eligible, q)

    alternatives = [
        result for result in eligible[1:]
        if result.score > 0
        and not (upsell and result.product.id == upsell.id)
    ][:2]

    return RankResult(
        top,
        alternatives,
        upsell,
        gains,
        avoid
    )