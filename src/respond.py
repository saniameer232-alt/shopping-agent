
from . import llm

FEATURE_LABEL = {
    "anc": "active noise cancellation",
    "charging_case": "a charging case",
    "sweat_resistant": "sweat resistance",
    "long_battery": "long battery life",
    "spatial_audio": "spatial audio",
    "wireless_charging": "wireless charging",
    "gps": "built-in GPS",
    "heart_rate": "heart-rate tracking",
    "laptop_sleeve": "a laptop sleeve",
    "packable": "a packable design",
    "warm": "extra warmth",
    "breathable": "breathable fabric",
    "wireless": "wireless connectivity",
    "two_person": "space for two people",
    "three_season": "three-season protection",
    "vestibule": "extra vestibule storage",
}

NEED_LABEL = {
    "waterproof": "waterproof",
    "water_resistant": "water-resistant",
    "lightweight": "lightweight",
    "durable": "durable",
    "anc": "noise-cancelling",
    "wireless": "wireless",
}


def money(x: float) -> str:
    return f"${x:,.0f}" if float(x).is_integer() else f"${x:,.2f}"


def join(items: list) -> str:
    items = list(items)

    if len(items) <= 1:
        return "".join(items)

    return ", ".join(items[:-1]) + " and " + items[-1]


def clarifying_question(text: str) -> str:
    return (
        "I'd love to help! What kind of product are you looking for, "
        "and do you have a budget in mind? "
        "I can help with running shoes, hiking shoes, sneakers, earbuds, "
        "backpacks, watches, jackets and camping tents."
    )


def build_reply(res, q) -> str:
    if res.top is None:
        if q.max_price is not None:
            message = (
                f"I couldn't find a suitable {q.category or 'product'} "
                f"within your {money(q.max_price)} budget."
            )
        else:
            message = (
                "Sorry, I couldn't find a suitable matching product."
            )

        if res.avoid:
            message += (
                "\n\nI found products with conflicting review warnings, "
                "so I haven't recommended them."
            )

            for item in res.avoid:
                warning = item.warnings[0] if item.warnings else "review concerns"
                message += f"\n- **{item.product.title}**: {warning}."

        return message + " You can try a higher budget or different requirements."

    top = res.top
    product = top.product
    lines = []

    if top.matches:
        labels = [
            NEED_LABEL.get(need, need)
            for need in top.matches
        ]

        lines.append(
            f"My top pick is **{product.title}** "
            f"({money(product.price)}). "
            f"It's {join(labels)} and rated {product.rating}/5."
        )
    else:
        lines.append(
            f"The closest match is **{product.title}** "
            f"({money(product.price)}), rated {product.rating}/5."
        )

    if top.misses:
        labels = [
            NEED_LABEL.get(need, need)
            for need in top.misses
        ]

        lines.append(
            "Heads up: it isn't " + join(labels) + "."
        )

    for warning in top.warnings:
        lines.append(f"Review warning: {warning}.")

    if res.alternatives:
        lines.append("\nOther options:")

        for alternative in res.alternatives:
            p = alternative.product
            note = ""

            if alternative.misses:
                labels = [
                    NEED_LABEL.get(need, need)
                    for need in alternative.misses
                ]

                note = " (but it isn't " + join(labels) + ")"

            lines.append(
                f"- **{p.title}** ({money(p.price)}){note}"
            )

    if res.upsell:
        difference = res.upsell.price - product.price

        gains = [
            FEATURE_LABEL.get(feature, feature)
            for feature in res.upsell_gains[:3]
        ]

        lines.append(
            f"\nWorth considering: for {money(difference)} more, "
            f"**{res.upsell.title}** ({money(res.upsell.price)}) "
            f"adds {join(gains)}."
        )

    for item in res.avoid:
        warning = item.warnings[0] if item.warnings else "review concerns"

        lines.append(
            f"\nI'd skip **{item.product.title}**: {warning}."
        )

    return "\n".join(lines)


def polish(draft: str) -> str:
    system = (
        "You are a friendly shopping assistant. Rewrite the draft "
        "naturally and conversationally. Keep every product name, "
        "price, number and warning exactly as written. Do not add "
        "products, prices or claims. Keep product names in bold. "
        "Keep the response concise."
    )

    return llm.chat(system, draft, temperature=0.4)
