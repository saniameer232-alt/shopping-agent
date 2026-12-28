
from . import llm
from .understand import understand
from .retrieve import load_catalog, retrieve
from .rank import rank
from .respond import (
    build_reply,
    clarifying_question,
    polish,
)


class ShoppingAgent:
    def __init__(
        self,
        catalog_path: str = "data/catalog.json",
        use_llm: bool = True
    ):
        self.catalog = load_catalog(catalog_path)
        self.use_llm = use_llm and llm.available()
        self.pending = None

    def compare_products(self, message: str):
        text = message.lower()

        compare_words = (
            "compare",
            "comparison",
            "difference between",
            "vs",
            "versus",
        )

        if not any(word in text for word in compare_words):
            return None

        matched = []

        for product in self.catalog:
            if product.title.lower() in text:
                matched.append(product)

        if len(matched) < 2:
            return None

        matched = matched[:2]

        lines = ["Here's a comparison of the two products:\n"]

        for product in matched:
            water = product.water.replace("_", " ")

            lines.append(
                f"**{product.title}**\n"
                f"- Price: ${product.price:,.2f}\n"
                f"- Rating: {product.rating}/5\n"
                f"- Water protection: {water}\n"
                f"- Lightweight: {'Yes' if product.lightweight else 'No'}\n"
                f"- Intended use: "
                f"{', '.join(product.intended_use) if product.intended_use else 'Not specified'}\n"
                f"- Features: "
                f"{', '.join(product.features) if product.features else 'Not specified'}\n"
                f"- Review summary: {product.review_summary}\n"
            )

        first, second = matched

        if first.rating > second.rating:
            better = first.title
        elif second.rating > first.rating:
            better = second.title
        else:
            better = "Both products have the same rating"

        lines.append(f"**Rating comparison:** {better}.")

        cheaper = min(matched, key=lambda p: p.price)
        lines.append(
            f"**More affordable:** {cheaper.title}."
        )

        return "\n".join(lines)

    def chat(self, message: str) -> str:
        # Product comparison
        comparison = self.compare_products(message)

        if comparison:
            self.pending = None
            return comparison

        text = f"{self.pending}. {message}" if self.pending else message

        q = understand(text)

        if q.vague:
            self.pending = text
            return clarifying_question(text)

        self.pending = None

        candidates = retrieve(self.catalog, q)
        results = rank(candidates, q)

        reply = build_reply(results, q)

        if self.use_llm:
            try:
                reply = polish(reply)
            except Exception as error:
                print("LLM polish failed:", error)

        return reply
