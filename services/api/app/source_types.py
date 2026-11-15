"""Interpret only exact IPTC vocabulary identifiers, never arbitrary software names or URL substrings."""

PREFIXES = (
    "http://cv.iptc.org/newscodes/digitalsourcetype/",
    "https://cv.iptc.org/newscodes/digitalsourcetype/",
)
GENERATIVE_TYPES = {
    "trainedAlgorithmicMedia": "Created using generative AI",
    "compositeWithTrainedAlgorithmicMedia": "Edited using generative AI; may include captured material",
}


def generative_declaration(value: str) -> str | None:
    for prefix in PREFIXES:
        if value.startswith(prefix):
            return GENERATIVE_TYPES.get(value[len(prefix) :])
    return None
