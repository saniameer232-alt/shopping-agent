
import re
from .schema import Query

CATEGORY_PATTERNS = [
    ("hiking shoes", r"hiking shoe|hiking boot|trekking shoe|trekking boot|\bfor hiking\b|\bfor trekking\b"),
    ("camping tents", r"camping tent|camping tents|\btent\b|\btents\b"),
    ("sneakers", r"sneaker|trainer"),
    ("running shoes", r"running shoe|runner|jogging|\brunning\b|\bshoes?\b"),
    ("earbuds", r"earbud|earphone|airpod|headphone"),
    ("backpacks", r"backpack|rucksack|\bbag\b"),
    ("watches", r"watch|smartwatch|fitness band|tracker"),
    ("jackets", r"jacket|raincoat|parka|coat"),
]

NEED_PATTERNS = {
    "waterproof": r"water[- ]?proof|fully waterproof",
    "water_resistant": r"water[- ]resistant|\brain\b|drizzle|wet weather|splash",
    "lightweight": r"lightweight|ultralight|\blight\b(?! rain)",
    "durable": r"durab|fall(ing)? apart|last long|holds? up|sturdy|won'?t break",
    "anc": r"noise[- ]cancel|\banc\b",
    "wireless": r"wireless|bluetooth",
}

BASIC_PATTERN = r"cheap|basic|budget|simple|inexpensive|no[- ]frills"

PRICE_PATTERNS = [
    r"(?:under|below|less than|up to|max(?:imum)?|within|<)\s*\$?\s*(\d+(?:\.\d+)?)",
    r"\$\s*(\d+(?:\.\d+)?)",
]


def understand(text: str) -> Query:
    t = text.lower()

    category = None
    for name, pattern in CATEGORY_PATTERNS:
        if re.search(pattern, t):
            category = name
            break

    max_price = None
    for pattern in PRICE_PATTERNS:
        match = re.search(pattern, t)
        if match:
            max_price = float(match.group(1))
            break

    needs = [
        need for need, pattern in NEED_PATTERNS.items()
        if re.search(pattern, t)
    ]

    if "waterproof" in needs and "water_resistant" in needs:
        needs.remove("water_resistant")

    wants_basic = bool(re.search(BASIC_PATTERN, t))
    vague = category is None

    return Query(
        category=category,
        max_price=max_price,
        needs=needs,
        wants_basic=wants_basic,
        vague=vague,
        raw=text,
    )
