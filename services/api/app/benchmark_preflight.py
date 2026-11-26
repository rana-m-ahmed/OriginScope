"""Manifest admission is data QA, never a certificate of license rights or independent ancestry."""

from collections import Counter, defaultdict

from .benchmark_contracts import DatasetPreflight, PreflightIssue


def cross_role_hash_screen(images):
    """Optional curator-provided dHash screening, using four bands for Hamming distance at most 3."""
    buckets = defaultdict(lambda: defaultdict(set))
    comparisons = 0
    for image in images:
        if not (fingerprint := image.get("declared_dhash64")):
            continue
        digest = int(fingerprint, 16)
        role = image["role"]
        for index in range(4):
            band = buckets[index, (digest >> (index * 16)) & 0xFFFF]
            for other_role, values in band.items():
                if other_role == role:
                    continue
                for other in values:
                    comparisons += 1
                    if comparisons > 100_000:
                        return "INCOMPLETE"
                    if (digest ^ other).bit_count() <= 3:
                        return "POTENTIAL_DUPLICATE"
            band[role].add(digest)
    return "NO_MATCH"


def preflight(manifest: dict) -> DatasetPreflight:
    images = manifest["images"]
    issues = []

    def issue(code, detail, severity="BLOCK"):
        issues.append(PreflightIssue(code=code, severity=severity, detail=detail))

    if manifest["rights"] != "DECLARED_PRIVATE_USE_ALLOWED":
        issue("RIGHTS_NOT_ADMITTED", "Private-use rights must be explicitly declared before evaluation.")
    if manifest["license"].strip().lower() in ("unknown", "none", "n/a", ""):
        issue("LICENSE_UNKNOWN", "A source/license record is required; no redistribution right is inferred.")
    counts = Counter(i["image_id"] for i in images)
    if any(n > 1 for n in counts.values()):
        issue("DUPLICATE_IMAGE_IDS", "Each selection identity must be unique.")
    by_hash, by_group = defaultdict(list), defaultdict(set)
    label_formats = defaultdict(set)
    for image in images:
        by_hash[image["sha256"]].append(image)
        by_group["parent:" + image["parent_id"] if image.get("parent_id") else "hash:" + image["sha256"]].add(
            image["role"]
        )
        for parent in image.get("related_parent_ids", []):
            by_group["parent:" + parent].add(image["role"])
        label_formats[image["label"]].add(image["format"])
    if any(len(group) > 1 for group in by_hash.values()):
        issue(
            "EXACT_DUPLICATES",
            "Duplicate payloads must be resolved; repeated files are not independent images.",
        )
    if any(len({i["label"] for i in group}) > 1 for group in by_hash.values()):
        issue("CONFLICTING_DUPLICATE_LABELS", "The same bytes have conflicting declared labels.")
    if any(len({i["role"] for i in group}) > 1 for group in by_hash.values()) or any(
        len(roles) > 1 for roles in by_group.values()
    ):
        issue("CROSS_ROLE_LEAKAGE", "Exact bytes or declared source/parent groups cross data roles.")
    hash_screen = cross_role_hash_screen(images)
    if hash_screen == "POTENTIAL_DUPLICATE":
        issue("CROSS_ROLE_PERCEPTUAL_MATCH", "Declared visual fingerprints are very similar across roles. Inspect their ancestry.")
    elif hash_screen == "INCOMPLETE":
        issue("INCOMPLETE_PERCEPTUAL_SCREEN", "The bounded visual fingerprint screen was incomplete.", "WARNING")
    if any(i["role"] in ("TRAIN", "CALIBRATION", "LOCKED_COMPARATIVE", "FINAL_CONFIRMATION") for i in images):
        issue(
            "ROLE_NOT_SUPPORTED",
            "This local evaluator admits DEVELOPMENT/QA_FIXTURE only; it cannot consume sealed or calibration roles.",
        )
    if manifest["task"] == "FULL_SYNTHETIC_ORIGIN_BINARY":
        if {i["label"] for i in images} != {0, 1}:
            issue(
                "BINARY_LABELS_REQUIRED",
                "Binary-origin evaluation requires both 0=authentic and 1=fully synthetic labels.",
            )
        if label_formats[0] and label_formats[1] and not label_formats[0] & label_formats[1]:
            issue(
                "FORMAT_LABEL_CONFOUNDED",
                "Class and original format are completely separated; a detector comparison would be confounded.",
            )
        if any(not i.get("parent_id") for i in images):
            issue("PARENT_GROUPS_REQUIRED", "Record source/parent groups before binary evaluation.")
        issue(
            "LABELS_UNVERIFIED",
            "Labels are curator declarations, not independently verified ground truth.",
            "WARNING",
        )
    if manifest["ancestry"] == "UNVERIFIED":
        issue(
            "ANCESTRY_UNVERIFIED",
            "Upstream training exposure and near-duplicate/scene ancestry are not excluded.",
            "WARNING",
        )
    if manifest["exposure"] != "DECLARED_UNEXPOSED":
        issue("DEVELOPMENT_EXPOSURE", "This set cannot supply pristine independent confirmation.", "WARNING")
    issue(
        "NO_INDEPENDENCE_CERTIFICATION",
        "Even reviewed declarations do not establish independent ancestry or legal redistribution rights.",
        "WARNING",
    )
    return DatasetPreflight(
        status="BLOCKED" if any(i.severity == "BLOCK" for i in issues) else "READY_DEVELOPMENT_ONLY",
        unique_images=len(by_hash),
        manifest_rows=len(images),
        source_count=len({i["source"] for i in images}),
        parent_count=len(by_group),
        format_label_counts=dict(Counter(f"{i['format']}|label={i['label']}" for i in images)),
        issues=issues,
    )
