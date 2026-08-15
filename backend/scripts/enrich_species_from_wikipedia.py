from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import math
import random
import re
import socket
import sys
import time
from io import BytesIO
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any
from urllib.parse import urlparse

import httpx
from PIL import Image, ImageFilter, ImageOps, ImageStat, UnidentifiedImageError
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.database import SessionLocal, engine
from app.models.species import Species
from app.models.species_enrichment import SpeciesEnrichmentStaging


HEADING_RE = re.compile(r"^(={2,6})\s*(.+?)\s*\1$")
HABITAT_TERMS = (
    "habitat",
    "distribution",
    "range",
    "occurrence",
    "biogeography",
)
ECOLOGY_TERMS = ("ecology",)
HABITAT_EVIDENCE_RE = re.compile(
    r"\b(habitats?|inhabit(?:s|ed|ing)?|occur(?:s|red|ring)? in|"
    r"live(?:s|d)? in|native to|distributed (?:in|across|throughout)|"
    r"range extends)\b",
    re.IGNORECASE,
)
INTRO_RANGE_EVIDENCE_RE = re.compile(
    r"\b(?:native to|endemic to|distributed (?:in|across|throughout)|"
    r"(?:natural )?range (?:extends|stretches|is)|"
    r"occurs? (?:across|throughout)|found (?:across|throughout))\b",
    re.IGNORECASE,
)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
RANGE_TERMS = ("distribution", "range", "occurrence", "biogeography")
DIET_TERMS = ("diet", "feeding", "food", "foraging", "prey")
BEHAVIOR_TERMS = (
    "behaviour",
    "behavior",
    "ecology",
    "reproduction",
    "breeding",
    "social",
    "communication",
)
LIFESPAN_TERMS = ("lifespan", "life span", "longevity", "life expectancy")
LIFESPAN_EVIDENCE_RE = re.compile(
    r"\b(?:life ?span|longevity|life expectancy|can live|lives? for|"
    r"survive(?:s)? (?:for |up to ))\b[^.!?]{0,100}?"
    r"(?P<years>\d+(?:\.\d+)?(?:\s*(?:-|–|to)\s*\d+(?:\.\d+)?)?\s+years?)",
    re.IGNORECASE,
)
PARTIAL_IMPORT_ISSUES = {"habitat_section_missing", "chinese_summary_missing"}
LOCK_NAME = "earth_atlas:wikipedia_enrichment"
MIN_REQUEST_DELAY_SECONDS = 2.5
GBIF_API_ROOT = "https://api.gbif.org/v1"
EOL_API_ROOT = "https://eol.org/api"
BHL_API_ROOT = "https://www.biodiversitylibrary.org/api3"
INATURALIST_API_ROOT = "https://api.inaturalist.org/v1"
WIKIDATA_API_ROOT = "https://www.wikidata.org/w/api.php"
COMMONS_API_ROOT = "https://commons.wikimedia.org/w/api.php"
OPENVERSE_API_ROOT = "https://api.openverse.org/v1"
GBIF_KINGDOM_KEYS = {"Animalia": 1, "Fungi": 5, "Plantae": 6}
DEFAULT_DISCOVERY_STATE_PATH = (
    Path(__file__).resolve().parents[2]
    / "tmp"
    / "species-enrichment"
    / "gbif_discovery_state.json"
)
RESOURCE_PIC_ROOT = Path(__file__).resolve().parents[2] / "resource_pic"
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
MIN_IMAGE_PIXELS = 800_000
MIN_IMAGE_WIDTH = 800
MIN_IMAGE_HEIGHT = 600
MIN_IMAGE_ENTROPY = 4.0
MIN_IMAGE_EDGE_VARIANCE = 30.0
MAX_IMAGE_ASPECT_RATIO = 3.0
IMAGE_CANDIDATE_MULTIPLIER = 4
MIN_IMAGE_CANDIDATE_POOL = 40
PERCEPTUAL_HASH_DISTANCE = 4
MAX_BHL_RESPONSE_BYTES = 8 * 1024 * 1024
MAX_BHL_REQUEST_SECONDS = 15
MAX_BHL_ITEMS_PER_SPECIES = 5
GBIF_IMAGE_LICENSES = ("CC0_1_0", "CC_BY_4_0")
FATAL_VALIDATION_ISSUES = {
    "disambiguation_page",
    "missing_page_id",
    "missing_revision_id",
    "invalid_scientific_name",
    "scientific_name_not_found",
    "wikipedia_page_missing",
}


class WikipediaUnavailable(RuntimeError):
    pass


class EnrichmentLockLost(RuntimeError):
    pass


class BhlQuerySkipped(RuntimeError):
    pass


@dataclass
class WikipediaPage:
    page_id: int | None
    title: str
    url: str
    revision_id: int | None
    revision_timestamp: datetime | None
    extract: str
    zh_title: str | None
    is_disambiguation: bool = False


@dataclass
class ValidationResult:
    score: int
    issues: list[str]
    approved: bool


@dataclass(frozen=True)
class TaxonCandidate:
    gbif_key: int
    scientific_name: str
    kingdom: str
    phylum: str | None = None
    class_name: str | None = None
    order_name: str | None = None
    family: str | None = None
    genus: str | None = None


@dataclass(frozen=True)
class SpeciesImageCandidate:
    occurrence_key: int | str
    identifier: str
    source_url: str | None
    license: str
    license_url: str
    creator: str | None
    title: str | None
    source: str = "GBIF occurrence media"


@dataclass(frozen=True)
class ImageQualityAssessment:
    accepted: bool
    reason: str | None
    width: int
    height: int
    megapixels: float
    entropy: float
    edge_variance: float
    score: float
    perceptual_hash: str


@dataclass
class SpeciesImageDownloadResult:
    urls: list[str]
    downloaded: int = 0
    errors: int = 0
    evaluated: int = 0
    rejected_quality: int = 0
    duplicates: int = 0
    not_selected: int = 0
    source_errors: int = 0
    source_candidates: dict[str, int] = field(default_factory=dict)
    primary_candidates: int = 0
    fallback_candidates: int = 0
    primary_selected: int = 0
    fallback_selected: int = 0
    fallback_used: bool = False


@dataclass
class SupplementalSpeciesMetadata:
    common_name: str | None = None
    common_name_zh: str | None = None
    conservation_status: str | None = None
    diet: str | None = None
    habitat: str | None = None
    geographic_range: str | None = None
    lifespan: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    sources: dict[str, Any] = field(default_factory=dict)


def split_sections(extract: str) -> tuple[str, list[dict[str, str]]]:
    intro_lines: list[str] = []
    sections: list[dict[str, str]] = []
    current_title: str | None = None
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        if current_title is not None:
            value = "\n".join(current_lines).strip()
            if value:
                sections.append({"title": current_title, "text": value})
        current_lines = []

    for line in extract.splitlines():
        match = HEADING_RE.match(line.strip())
        if match:
            flush()
            current_title = match.group(2).strip()
            continue
        if current_title is None:
            intro_lines.append(line)
        else:
            current_lines.append(line)
    flush()
    return "\n".join(intro_lines).strip(), sections


def relevant_sections(
    sections: list[dict[str, str]], terms: tuple[str, ...]
) -> list[dict[str, str]]:
    return [
        section
        for section in sections
        if any(
            re.search(rf"\b{re.escape(term)}\b", section["title"], re.IGNORECASE)
            for term in terms
        )
    ]


def habitat_sections(sections: list[dict[str, str]]) -> list[dict[str, str]]:
    primary = relevant_sections(sections, HABITAT_TERMS)
    ecology_with_habitat = [
        section
        for section in relevant_sections(sections, ECOLOGY_TERMS)
        if HABITAT_EVIDENCE_RE.search(section["text"])
    ]
    return primary + [section for section in ecology_with_habitat if section not in primary]


def compact_text(sections: list[dict[str, str]], limit: int = 12000) -> str | None:
    parts = [f'{section["title"]}: {section["text"]}' for section in sections]
    value = "\n\n".join(parts).strip()
    return value[:limit] if value else None


def can_partially_import(
    validation_score: int,
    validation_issues: list[str] | None,
    summary: str | None,
    min_score: int = 80,
) -> bool:
    issues = set(validation_issues or [])
    return (
        validation_score >= min_score
        and len((summary or "").strip()) >= 100
        and "habitat_section_missing" in issues
        and issues.issubset(PARTIAL_IMPORT_ISSUES)
    )


def extract_intro_range(summary: str | None, limit: int = 4000) -> str | None:
    sentences = [
        sentence.strip()
        for sentence in SENTENCE_SPLIT_RE.split(summary or "")
        if INTRO_RANGE_EVIDENCE_RE.search(sentence)
    ]
    value = " ".join(sentences[:2]).strip()
    return value[:limit] if value else None


def extract_lifespan(extract: str | None) -> str | None:
    match = LIFESPAN_EVIDENCE_RE.search(extract or "")
    return match.group("years")[:50] if match else None


def extract_diet(sections: list[dict[str, str]]) -> str | None:
    selected = relevant_sections(sections, DIET_TERMS)
    if not selected:
        return None
    text_value = " ".join(section["text"] for section in selected)
    normalized = text_value.casefold()
    classifications = (
        ("omnivor", "omnivore"),
        ("insectivor", "insectivore"),
        ("carnivor", "carnivore"),
        ("herbivor", "herbivore"),
        ("folivor", "herbivore"),
        ("frugivor", "herbivore"),
        ("granivor", "herbivore"),
    )
    for evidence, label in classifications:
        if evidence in normalized:
            return label
    first_sentence = next(
        (sentence.strip() for sentence in SENTENCE_SPLIT_RE.split(text_value) if sentence.strip()),
        "",
    )
    if not first_sentence:
        return None
    shortened = first_sentence[:100].rsplit(" ", 1)[0]
    return shortened or first_sentence[:100]


def merge_supplemental_metadata(
    species: Species, metadata: SupplementalSpeciesMetadata
) -> None:
    if metadata.common_name and normalized_name(species.common_name) == normalized_name(species.scientific_name):
        species.common_name = metadata.common_name[:255]
    if metadata.common_name_zh and not species.common_name_zh:
        species.common_name_zh = metadata.common_name_zh[:255]
    if metadata.conservation_status and species.conservation_status == "DD":
        species.conservation_status = metadata.conservation_status
    if metadata.diet and not species.diet:
        species.diet = metadata.diet[:100]
    if metadata.habitat and not species.habitat:
        species.habitat = metadata.habitat
    if metadata.geographic_range and not species.geographic_range:
        species.geographic_range = metadata.geographic_range
    if metadata.lifespan and not species.lifespan:
        species.lifespan = metadata.lifespan[:50]
    if metadata.latitude is not None and species.latitude is None:
        species.latitude = metadata.latitude
    if metadata.longitude is not None and species.longitude is None:
        species.longitude = metadata.longitude
    if metadata.sources:
        details = dict(species.habitat_details or {})
        details["supplemental_sources"] = metadata.sources
        species.habitat_details = details


def combine_supplemental_metadata(
    *items: SupplementalSpeciesMetadata,
) -> SupplementalSpeciesMetadata:
    combined = SupplementalSpeciesMetadata()
    for item in items:
        for field_name in (
            "common_name",
            "common_name_zh",
            "conservation_status",
            "diet",
            "habitat",
            "geographic_range",
            "lifespan",
            "latitude",
            "longitude",
        ):
            if getattr(combined, field_name) is None and getattr(item, field_name) is not None:
                setattr(combined, field_name, getattr(item, field_name))
        combined.sources.update(item.sources)
    return combined


def normalized_name(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).casefold()


def category_for_taxon(kingdom: str, class_name: str | None) -> str:
    if kingdom == "Plantae":
        return "\u690d\u7269"
    if kingdom == "Fungi":
        return "\u83cc\u7c7b"
    if class_name == "Insecta":
        return "\u6606\u866b"
    if class_name in {
        "Actinopterygii",
        "Chondrichthyes",
        "Myxini",
        "Petromyzonti",
    }:
        return "\u9c7c\u7c7b"
    return "\u52a8\u7269"


def normalized_image_license(value: str | None) -> tuple[str, str] | None:
    license_value = (value or "").strip().lower().replace("https://", "http://")
    if "creativecommons.org/publicdomain/zero/1.0" in license_value:
        return "CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/"
    if "creativecommons.org/publicdomain/mark/1.0" in license_value:
        return "Public Domain", "https://creativecommons.org/publicdomain/mark/1.0/"
    match = re.search(
        r"creativecommons\.org/licenses/(by(?:-sa)?)/(\d\.\d)", license_value
    )
    if not match:
        return None
    code, version = match.groups()
    label = f"CC {code.upper()} {version}"
    return label, f"https://creativecommons.org/licenses/{code}/{version}/"


def allowed_image_license(value: str | None) -> tuple[str, str] | None:
    details = normalized_image_license(value)
    if details is None:
        return None
    label, _ = details
    if label == "Public Domain" or label.startswith("CC0"):
        return details
    if re.fullmatch(r"CC BY \d\.\d", label):
        return details
    return None


def occurrence_matches_taxon(
    occurrence: dict[str, Any], taxon: TaxonCandidate
) -> bool:
    try:
        species_key = int(occurrence.get("speciesKey"))
    except (TypeError, ValueError):
        return False
    species_name = str(occurrence.get("species") or "")
    issues = set(occurrence.get("issues") or [])
    return (
        species_key == taxon.gbif_key
        and normalized_name(species_name) == normalized_name(taxon.scientific_name)
        and "TAXON_MATCH_FUZZY" not in issues
        and "TAXON_MATCH_HIGHERRANK" not in issues
    )


def image_extension(data: bytes, content_type: str | None) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return ".gif"
    return None


def safe_remote_image_url(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    if parsed.hostname.lower() in {"localhost", "localhost.localdomain"}:
        return False
    try:
        addresses = {
            item[4][0]
            for item in socket.getaddrinfo(parsed.hostname, parsed.port or 443)
        }
    except OSError:
        return False
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if not ip.is_global:
            return False
    return bool(addresses)


def download_remote_image(
    client: httpx.Client, url: str
) -> tuple[bytes, str | None]:
    if not safe_remote_image_url(url):
        raise ValueError("unsafe or unreachable image URL")
    with client.stream(
        "GET", url, headers={"Accept": "image/jpeg,image/png,image/webp,image/gif"}
    ) as response:
        response.raise_for_status()
        if not safe_remote_image_url(str(response.url)):
            raise ValueError("image redirect resolved to an unsafe URL")
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > MAX_IMAGE_BYTES:
            raise ValueError("image exceeds maximum allowed size")
        chunks: list[bytes] = []
        size = 0
        for chunk in response.iter_bytes():
            size += len(chunk)
            if size > MAX_IMAGE_BYTES:
                raise ValueError("image exceeds maximum allowed size")
            chunks.append(chunk)
        return b"".join(chunks), response.headers.get("Content-Type")


def taxon_from_gbif_payload(payload: dict[str, Any]) -> TaxonCandidate | None:
    rank = str(payload.get("rank") or "").upper()
    status = str(payload.get("taxonomicStatus") or payload.get("status") or "").upper()
    match_type = str(payload.get("matchType") or "").upper()
    scientific_name = re.sub(
        r"\s+", " ", str(payload.get("canonicalName") or "").strip()
    )
    kingdom = str(payload.get("kingdom") or "").strip()
    key = payload.get("key") or payload.get("usageKey")
    if (
        not key
        or rank != "SPECIES"
        or status != "ACCEPTED"
        or match_type == "NONE"
        or kingdom not in GBIF_KINGDOM_KEYS
        or len(scientific_name.split()) < 2
        or len(scientific_name) > 191
    ):
        return None
    return TaxonCandidate(
        gbif_key=int(key),
        scientific_name=scientific_name,
        kingdom=kingdom,
        phylum=(str(payload.get("phylum") or "").strip() or None),
        class_name=(str(payload.get("class") or "").strip() or None),
        order_name=(str(payload.get("order") or "").strip() or None),
        family=(str(payload.get("family") or "").strip() or None),
        genus=(str(payload.get("genus") or "").strip() or None),
    )


def load_discovery_state(path: Path) -> dict[str, int]:
    defaults = {str(key): 0 for key in GBIF_KINGDOM_KEYS.values()}
    if not path.exists():
        return defaults
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return defaults
    offsets = payload.get("facet_offsets") if isinstance(payload, dict) else None
    if not isinstance(offsets, dict):
        return defaults
    for key in defaults:
        try:
            defaults[key] = max(0, int(offsets.get(key, 0)))
        except (TypeError, ValueError):
            defaults[key] = 0
    return defaults


def save_discovery_state(path: Path, offsets: dict[str, int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "facet_offsets": offsets,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary.replace(path)


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def target_is_species_complex(scientific_name: str, intro: str) -> bool:
    name = re.escape(normalized_name(scientific_name))
    normalized_intro = normalized_name(intro)
    patterns = (
        rf"\bthe {name} (?:species )?complex\b",
        rf"\b{name} (?:species )?complex consists\b",
    )
    return any(re.search(pattern, normalized_intro) for pattern in patterns)


def validate_page(
    scientific_name: str,
    page: WikipediaPage,
    zh_summary: str | None,
    min_score: int = 80,
) -> ValidationResult:
    intro, sections = split_sections(page.extract)
    extracted_habitat_sections = habitat_sections(sections)
    issues: list[str] = []
    score = 0

    if len(scientific_name.split()) < 2:
        issues.append("invalid_scientific_name")

    if page.page_id:
        score += 10
    else:
        issues.append("missing_page_id")
    if page.revision_id:
        score += 10
    else:
        issues.append("missing_revision_id")
    if page.is_disambiguation:
        issues.append("disambiguation_page")
    else:
        score += 10

    name = normalized_name(scientific_name)
    searchable = normalized_name(intro)
    if name in searchable:
        score += 35
    else:
        issues.append("scientific_name_not_found")

    if target_is_species_complex(scientific_name, intro):
        issues.append("taxon_scope_ambiguous")

    if len(intro) >= 100:
        score += 15
    else:
        issues.append("summary_too_short")
    if extracted_habitat_sections:
        score += 15
    else:
        issues.append("habitat_section_missing")
    if zh_summary:
        score += 5
    else:
        issues.append("chinese_summary_missing")

    fatal = any(issue in FATAL_VALIDATION_ISSUES for issue in issues)
    review_required = {
        "habitat_section_missing",
        "summary_too_short",
        "taxon_scope_ambiguous",
    }
    approved = not fatal and not review_required.intersection(issues) and score >= min_score
    return ValidationResult(score=score, issues=issues, approved=approved)


def build_payload(
    scientific_name: str, page: WikipediaPage, zh_summary: str | None
) -> dict[str, Any]:
    intro, sections = split_sections(page.extract)
    return {
        "scientific_name": scientific_name,
        "page_id": page.page_id,
        "page_title": page.title,
        "url": page.url,
        "revision_id": page.revision_id,
        "revision_timestamp": (
            page.revision_timestamp.isoformat() if page.revision_timestamp else None
        ),
        "summary": intro,
        "summary_zh": zh_summary,
        "habitat_sections": habitat_sections(sections),
        "range_sections": relevant_sections(sections, RANGE_TERMS),
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }


class WikipediaClient:
    def __init__(
        self,
        user_agent: str,
        delay: float,
        jitter: float,
        retries: int = 5,
    ) -> None:
        self.delay = max(delay, MIN_REQUEST_DELAY_SECONDS)
        self.jitter = max(jitter, 0.0)
        self.retries = retries
        self.last_request_at = 0.0
        self.client = httpx.Client(
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _throttle(self) -> None:
        interval = self.delay + random.uniform(0, self.jitter)
        elapsed = time.monotonic() - self.last_request_at
        if elapsed < interval:
            time.sleep(interval - elapsed)

    def _request(self, language: str, params: dict[str, str]) -> dict[str, Any]:
        url = f"https://{language}.wikipedia.org/w/api.php"
        params = {**params, "maxlag": "5"}
        for attempt in range(self.retries + 1):
            self._throttle()
            response = self.client.get(url, params=params)
            self.last_request_at = time.monotonic()
            if response.status_code == 403:
                raise WikipediaUnavailable(
                    "Wikipedia rejected this network address with HTTP 403"
                )
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else min(2**attempt, 60)
                time.sleep(wait + random.uniform(0, self.jitter))
                continue
            response.raise_for_status()
            payload = response.json()
            api_error = payload.get("error") or {}
            if api_error.get("code") == "maxlag":
                if attempt == self.retries:
                    raise WikipediaUnavailable("Wikipedia remained under high load")
                time.sleep(min(2**attempt, 60) + random.uniform(0, self.jitter))
                continue
            return payload
        raise RuntimeError("Wikipedia request retries exhausted")

    def _query_page(
        self, title: str, language: str, intro_only: bool = False
    ) -> dict[str, Any] | None:
        params = {
            "action": "query",
            "format": "json",
            "formatversion": "2",
            "prop": "extracts|info|pageprops|revisions",
            "titles": title,
            "redirects": "1",
            "explaintext": "1",
            "inprop": "url",
            "rvprop": "ids|timestamp",
        }
        if language == "en":
            params["prop"] += "|langlinks"
            params["lllang"] = "zh"
        if intro_only:
            params["exintro"] = "1"
        payload = self._request(language, params)
        pages = payload.get("query", {}).get("pages", [])
        if not pages or pages[0].get("missing"):
            return None
        return pages[0]

    def _search_title(self, scientific_name: str) -> str | None:
        payload = self._request(
            "en",
            {
                "action": "query",
                "format": "json",
                "formatversion": "2",
                "list": "search",
                "srsearch": f'"{scientific_name}"',
                "srnamespace": "0",
                "srlimit": "3",
            },
        )
        results = payload.get("query", {}).get("search", [])
        return results[0]["title"] if results else None

    def fetch(self, scientific_name: str) -> tuple[WikipediaPage, str | None] | None:
        page = self._query_page(scientific_name, "en")
        if page is None:
            fallback_title = self._search_title(scientific_name)
            if fallback_title:
                page = self._query_page(fallback_title, "en")
        if page is None:
            return None

        revision = (page.get("revisions") or [{}])[0]
        revision_time = revision.get("timestamp")
        parsed_time = (
            datetime.fromisoformat(revision_time.replace("Z", "+00:00")).replace(
                tzinfo=None
            )
            if revision_time
            else None
        )
        zh_links = page.get("langlinks") or []
        zh_title = zh_links[0].get("title") if zh_links else None
        zh_summary = None
        if zh_title:
            zh_page = self._query_page(zh_title, "zh", intro_only=True)
            if zh_page:
                zh_summary = (zh_page.get("extract") or "").strip() or None

        return (
            WikipediaPage(
                page_id=page.get("pageid"),
                title=page["title"],
                url=page.get("fullurl")
                or f'https://en.wikipedia.org/wiki/{page["title"].replace(" ", "_")}',
                revision_id=revision.get("revid"),
                revision_timestamp=parsed_time,
                extract=(page.get("extract") or "").strip(),
                zh_title=zh_title,
                is_disambiguation="disambiguation" in (page.get("pageprops") or {}),
            ),
            zh_summary,
        )


class GbifClient:
    source_name = "GBIF occurrence media"
    source_tier = "fallback"

    def __init__(self, user_agent: str, retries: int = 3) -> None:
        self.retries = retries
        self.client = httpx.Client(
            base_url=GBIF_API_ROOT,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        for attempt in range(self.retries + 1):
            response = self.client.get(path, params=params)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else min(2**attempt, 30)
                time.sleep(wait + random.uniform(0, 0.5))
                continue
            response.raise_for_status()
            return response.json()
        raise RuntimeError("GBIF request retries exhausted")

    def match(self, scientific_name: str) -> TaxonCandidate | None:
        payload = self._get(
            "/species/match", {"name": scientific_name, "strict": "true"}
        )
        return taxon_from_gbif_payload(payload)

    def taxon(self, key: int) -> TaxonCandidate | None:
        return taxon_from_gbif_payload(self._get(f"/species/{key}"))

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 40
    ) -> list[SpeciesImageCandidate]:
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        per_license = max(10, limit // len(GBIF_IMAGE_LICENSES))
        for license_key in GBIF_IMAGE_LICENSES:
            payload = self._get(
                "/occurrence/search",
                {
                    "taxon_key": str(taxon.gbif_key),
                    "media_type": "StillImage",
                    "occurrence_status": "PRESENT",
                    "basis_of_record": "HUMAN_OBSERVATION",
                    "license": license_key,
                    "limit": str(per_license),
                },
            )
            for occurrence in payload.get("results") or []:
                if not occurrence_matches_taxon(occurrence, taxon):
                    continue
                occurrence_license = allowed_image_license(
                    occurrence.get("license")
                )
                for media in occurrence.get("media") or []:
                    identifier = str(media.get("identifier") or "").strip()
                    if (
                        media.get("type") != "StillImage"
                        or not identifier
                        or identifier in seen_urls
                    ):
                        continue
                    license_details = occurrence_license or allowed_image_license(
                        media.get("license")
                    )
                    if license_details is None:
                        continue
                    seen_urls.add(identifier)
                    license_name, license_url = license_details
                    creator = (
                        media.get("creator")
                        or occurrence.get("rightsHolder")
                        or occurrence.get("recordedBy")
                        or occurrence.get("institutionCode")
                    )
                    candidates.append(
                        SpeciesImageCandidate(
                            occurrence_key=int(occurrence["key"]),
                            identifier=identifier,
                            source_url=(
                                media.get("references")
                                or occurrence.get("references")
                            ),
                            license=license_name,
                            license_url=license_url,
                            creator=(str(creator).strip() if creator else None),
                            title=(
                                str(media.get("title")).strip()
                                if media.get("title")
                                else None
                            ),
                            source="GBIF occurrence media",
                        )
                    )
                    if len(candidates) >= limit:
                        break
                if len(candidates) >= limit:
                    break
            if len(candidates) >= limit:
                break
        candidates.sort(
            key=lambda item: (
                0 if item.license.startswith("CC0") else 1,
                0 if item.creator else 1,
                item.occurrence_key,
            )
        )
        return candidates

    def download_image(self, url: str) -> tuple[bytes, str | None]:
        return download_remote_image(self.client, url)

    def popular_species_keys(
        self, kingdom_key: int, offset: int, limit: int
    ) -> list[int]:
        payload = self._get(
            "/occurrence/search",
            {
                "limit": "0",
                "facet": "speciesKey",
                "facetLimit": str(limit),
                "facetOffset": str(offset),
                "taxonKey": str(kingdom_key),
                "occurrenceStatus": "PRESENT",
            },
        )
        facets = payload.get("facets") or []
        counts = facets[0].get("counts", []) if facets else []
        keys: list[int] = []
        for item in counts[:limit]:
            try:
                keys.append(int(item["name"]))
            except (KeyError, TypeError, ValueError):
                continue
        return keys

    def discover(
        self, offsets: dict[str, int], scan_limit: int
    ) -> tuple[list[TaxonCandidate], dict[str, int]]:
        candidates: list[TaxonCandidate] = []
        next_offsets = dict(offsets)
        per_kingdom = max(1, (scan_limit + len(GBIF_KINGDOM_KEYS) - 1) // len(GBIF_KINGDOM_KEYS))
        seen_keys: set[int] = set()
        for kingdom_key in GBIF_KINGDOM_KEYS.values():
            state_key = str(kingdom_key)
            offset = offsets.get(state_key, 0)
            keys = self.popular_species_keys(kingdom_key, offset, per_kingdom)
            if not keys and offset:
                offset = 0
                keys = self.popular_species_keys(kingdom_key, offset, per_kingdom)
            next_offsets[state_key] = offset + len(keys)
            for key in keys:
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                taxon = self.taxon(key)
                if taxon is not None:
                    candidates.append(taxon)
                if len(candidates) >= scan_limit:
                    return candidates, next_offsets
        return candidates, next_offsets

    def occurrence_metadata(
        self, taxon: TaxonCandidate, limit: int = 100
    ) -> SupplementalSpeciesMetadata:
        payload = self._get(
            "/occurrence/search",
            {
                "taxonKey": str(taxon.gbif_key),
                "occurrenceStatus": "PRESENT",
                "hasCoordinate": "true",
                "limit": str(min(max(limit, 1), 300)),
            },
        )
        countries: list[str] = []
        latitudes: list[float] = []
        longitudes: list[float] = []
        for occurrence in payload.get("results") or []:
            if not occurrence_matches_taxon(occurrence, taxon):
                continue
            country = str(occurrence.get("country") or "").strip()
            if country and country not in countries:
                countries.append(country)
            try:
                latitude = float(occurrence["decimalLatitude"])
                longitude = float(occurrence["decimalLongitude"])
            except (KeyError, TypeError, ValueError):
                continue
            if -90 <= latitude <= 90 and -180 <= longitude <= 180:
                latitudes.append(latitude)
                longitudes.append(longitude)
        coordinate_count = min(len(latitudes), len(longitudes))
        return SupplementalSpeciesMetadata(
            geographic_range=(
                "Countries represented in sampled GBIF occurrence records: "
                + ", ".join(countries[:25])
                if countries
                else None
            ),
            latitude=(round(float(median(latitudes)), 6) if latitudes else None),
            longitude=(round(float(median(longitudes)), 6) if longitudes else None),
            sources={
                "gbif_occurrences": {
                    "taxon_key": taxon.gbif_key,
                    "url": f"https://www.gbif.org/species/{taxon.gbif_key}",
                    "sample_size": coordinate_count,
                    "countries": countries[:25],
                    "coordinate_method": "median_of_exact_taxon_coordinate_sample",
                }
            },
        )


def canonical_binomial(value: str | None) -> str:
    text_value = re.sub(r"<[^>]+>", " ", str(value or ""))
    match = re.search(
        r"\b([A-Z][A-Za-z-]+)\s+([a-z][A-Za-z-]+)\b",
        text_value,
    )
    return normalized_name(" ".join(match.groups())) if match else ""


def inaturalist_image_license(value: str | None) -> tuple[str, str] | None:
    code = str(value or "").strip().casefold()
    if code == "cc0":
        return "CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/"
    if code == "cc-by":
        return "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"
    return None


def inaturalist_large_image_url(photo: dict[str, Any]) -> str:
    explicit = str(
        photo.get("large_url") or photo.get("original_url") or ""
    ).strip()
    if explicit:
        return explicit
    square = str(photo.get("url") or "").strip()
    return re.sub(r"/square(?=\.[A-Za-z0-9]+(?:\?|$))", "/large", square)


class InaturalistClient:
    """Use the manually curated photos shown on an exact iNaturalist taxon page."""

    source_name = "iNaturalist curated taxon photos"
    source_tier = "primary"

    def __init__(self, user_agent: str, retries: int = 3) -> None:
        self.retries = retries
        self.last_request_at = 0.0
        self.client = httpx.Client(
            base_url=INATURALIST_API_ROOT,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        for attempt in range(self.retries + 1):
            elapsed = time.monotonic() - self.last_request_at
            if elapsed < 1.0:
                time.sleep(1.0 - elapsed)
            response = self.client.get(path, params=params)
            self.last_request_at = time.monotonic()
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else min(2**attempt, 30)
                time.sleep(wait + random.uniform(0, 0.5))
                continue
            response.raise_for_status()
            return response.json()
        raise RuntimeError("iNaturalist request retries exhausted")

    def _exact_taxon(self, scientific_name: str) -> dict[str, Any] | None:
        payload = self._get(
            "/taxa",
            {
                "q": scientific_name,
                "rank": "species",
                "is_active": "true",
                "per_page": 10,
            },
        )
        target = normalized_name(scientific_name)
        for result in payload.get("results") or []:
            if normalized_name(str(result.get("name") or "")) == target:
                return result
        return None

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 40
    ) -> list[SpeciesImageCandidate]:
        matched = self._exact_taxon(taxon.scientific_name)
        if matched is None:
            return []
        try:
            taxon_id = int(matched["id"])
        except (KeyError, TypeError, ValueError):
            return []
        payload = self._get(f"/taxa/{taxon_id}")
        details = next(
            (
                item
                for item in payload.get("results") or []
                if int(item.get("id") or 0) == taxon_id
                and normalized_name(str(item.get("name") or ""))
                == normalized_name(taxon.scientific_name)
            ),
            None,
        )
        if details is None:
            return []
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        for taxon_photo in details.get("taxon_photos") or []:
            photo = taxon_photo.get("photo") or {}
            license_details = inaturalist_image_license(photo.get("license_code"))
            if license_details is None:
                continue
            dimensions = photo.get("original_dimensions") or {}
            try:
                width = int(dimensions.get("width") or 0)
                height = int(dimensions.get("height") or 0)
            except (TypeError, ValueError):
                width = height = 0
            if width and height and (
                width < MIN_IMAGE_WIDTH
                or height < MIN_IMAGE_HEIGHT
                or width * height < MIN_IMAGE_PIXELS
            ):
                continue
            identifier = inaturalist_large_image_url(photo)
            if not identifier or identifier in seen_urls:
                continue
            seen_urls.add(identifier)
            license_name, license_url = license_details
            photo_id = str(photo.get("id") or identifier)
            source_url = str(photo.get("native_page_url") or "").strip()
            candidates.append(
                SpeciesImageCandidate(
                    occurrence_key=f"inat_{photo_id}",
                    identifier=identifier,
                    source_url=(
                        source_url
                        or f"https://www.inaturalist.org/taxa/{taxon_id}"
                    ),
                    license=license_name,
                    license_url=license_url,
                    creator=(
                        str(photo.get("attribution_name") or "").strip() or None
                    ),
                    title=taxon.scientific_name,
                    source=self.source_name,
                )
            )
            if len(candidates) >= limit:
                break
        return candidates

    def download_image(self, url: str) -> tuple[bytes, str | None]:
        return download_remote_image(self.client, url)


class InaturalistObservationClient(InaturalistClient):
    """Research-grade observations used only after curated sources are insufficient."""

    source_name = "iNaturalist research-grade observations"
    source_tier = "fallback"

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 120
    ) -> list[SpeciesImageCandidate]:
        matched = self._exact_taxon(taxon.scientific_name)
        if matched is None:
            return []
        try:
            taxon_id = int(matched["id"])
        except (KeyError, TypeError, ValueError):
            return []
        payload = self._get(
            "/observations",
            {
                "taxon_id": taxon_id,
                "quality_grade": "research",
                "photos": "true",
                "photo_license": "cc0,cc-by",
                "per_page": min(limit, 200),
                "order_by": "votes",
                "order": "desc",
            },
        )
        target = normalized_name(taxon.scientific_name)
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        for observation in payload.get("results") or []:
            observed_taxon = observation.get("taxon") or {}
            if canonical_binomial(observed_taxon.get("name")) != target:
                continue
            observation_id = str(observation.get("id") or "")
            user = observation.get("user") or {}
            creator = str(user.get("name") or user.get("login") or "").strip()
            for photo in observation.get("photos") or []:
                license_details = inaturalist_image_license(
                    photo.get("license_code")
                )
                if license_details is None:
                    continue
                identifier = inaturalist_large_image_url(photo)
                if not identifier or identifier in seen_urls:
                    continue
                dimensions = photo.get("original_dimensions") or {}
                try:
                    width = int(dimensions.get("width") or 0)
                    height = int(dimensions.get("height") or 0)
                except (TypeError, ValueError):
                    width = height = 0
                if width and height and (
                    width < MIN_IMAGE_WIDTH
                    or height < MIN_IMAGE_HEIGHT
                    or width * height < MIN_IMAGE_PIXELS
                ):
                    continue
                seen_urls.add(identifier)
                photo_id = str(photo.get("id") or identifier)
                license_name, license_url = license_details
                candidates.append(
                    SpeciesImageCandidate(
                        occurrence_key=f"inat_obs_{observation_id}_{photo_id}",
                        identifier=identifier,
                        source_url=(
                            str(observation.get("uri") or "").strip()
                            or f"https://www.inaturalist.org/observations/{observation_id}"
                        ),
                        license=license_name,
                        license_url=license_url,
                        creator=creator or None,
                        title=taxon.scientific_name,
                        source=self.source_name,
                    )
                )
                if len(candidates) >= limit:
                    return candidates
        return candidates


def _metadata_value(metadata: dict[str, Any], key: str) -> str:
    value = metadata.get(key) or {}
    if isinstance(value, dict):
        value = value.get("value")
    return re.sub(r"<[^>]+>", " ", str(value or "")).strip()


def wikidata_claim_entity_ids(
    claims: dict[str, Any], property_id: str
) -> list[str]:
    values: list[str] = []
    for claim in claims.get(property_id) or []:
        value = ((claim.get("mainsnak") or {}).get("datavalue") or {}).get("value")
        if not isinstance(value, dict):
            continue
        entity_id = str(value.get("id") or "")
        if re.fullmatch(r"Q\d+", entity_id) and entity_id not in values:
            values.append(entity_id)
    return values


def wikidata_label(entity: dict[str, Any], *languages: str) -> str | None:
    labels = entity.get("labels") or {}
    for language in languages:
        value = str((labels.get(language) or {}).get("value") or "").strip()
        if value:
            return value
    return None


def conservation_status_from_label(value: str | None) -> str | None:
    label = (value or "").casefold()
    ordered = (
        ("extinct in the wild", "EW"),
        ("critically endangered", "CR"),
        ("near threatened", "NT"),
        ("least concern", "LC"),
        ("data deficient", "DD"),
        ("vulnerable", "VU"),
        ("endangered", "EN"),
        ("extinct", "EX"),
    )
    return next((code for phrase, code in ordered if phrase in label), None)


class WikidataMetadataClient:
    """Read structured taxon fields from the Wikidata item linked to a validated page."""

    def __init__(self, user_agent: str, retries: int = 3) -> None:
        self.retries = retries
        self.client = httpx.Client(
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _get(self, params: dict[str, Any]) -> dict[str, Any]:
        request_params = {
            **params,
            "format": "json",
            "formatversion": "2",
            "maxlag": "5",
        }
        for attempt in range(self.retries + 1):
            response = self.client.get(WIKIDATA_API_ROOT, params=request_params)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else min(2**attempt, 30)
                time.sleep(wait + random.uniform(0, 0.5))
                continue
            response.raise_for_status()
            payload = response.json()
            if (payload.get("error") or {}).get("code") == "maxlag":
                if attempt == self.retries:
                    raise RuntimeError("Wikidata API remained under high load")
                time.sleep(min(2**attempt, 30))
                continue
            return payload
        raise RuntimeError("Wikidata request retries exhausted")

    def metadata_for_page(
        self, taxon: TaxonCandidate, page: WikipediaPage
    ) -> SupplementalSpeciesMetadata:
        payload = self._get(
            {
                "action": "wbgetentities",
                "sites": "enwiki",
                "titles": page.title,
                "props": "claims|labels|descriptions",
                "languages": "en|zh|zh-hans|zh-hant",
            }
        )
        entities = payload.get("entities") or {}
        target = normalized_name(taxon.scientific_name)
        entity_id = None
        entity: dict[str, Any] = {}
        for candidate_id, candidate in entities.items():
            claims = candidate.get("claims") or {}
            taxon_names = []
            for claim in claims.get("P225") or []:
                value = ((claim.get("mainsnak") or {}).get("datavalue") or {}).get("value")
                taxon_names.append(normalized_name(str(value or "")))
            if target in taxon_names:
                entity_id = candidate_id
                entity = candidate
                break
        if not entity_id:
            return SupplementalSpeciesMetadata()

        claims = entity.get("claims") or {}
        linked = {
            property_id: wikidata_claim_entity_ids(claims, property_id)
            for property_id in ("P141", "P1034", "P2974", "P183", "P2341")
        }
        linked_ids = list(dict.fromkeys(item for values in linked.values() for item in values))
        linked_entities: dict[str, Any] = {}
        if linked_ids:
            linked_payload = self._get(
                {
                    "action": "wbgetentities",
                    "ids": "|".join(linked_ids[:50]),
                    "props": "labels",
                    "languages": "en|zh|zh-hans|zh-hant",
                }
            )
            linked_entities = linked_payload.get("entities") or {}

        def labels_for(property_id: str) -> list[str]:
            values: list[str] = []
            for linked_id in linked[property_id]:
                label = wikidata_label(linked_entities.get(linked_id) or {}, "en")
                if label and label not in values:
                    values.append(label)
            return values

        status = next(
            (
                mapped_status
                for status_id in linked["P141"]
                if (
                    mapped_status := conservation_status_from_label(
                        wikidata_label(linked_entities.get(status_id) or {}, "en")
                    )
                )
            ),
            None,
        )
        food_sources = labels_for("P1034")
        habitats = labels_for("P2974")
        endemic_to = labels_for("P183")
        indigenous_to = labels_for("P2341")
        range_labels = list(dict.fromkeys(endemic_to + indigenous_to))

        lifespan = None
        for claim in claims.get("P2250") or []:
            value = ((claim.get("mainsnak") or {}).get("datavalue") or {}).get("value")
            if not isinstance(value, dict) or not str(value.get("unit") or "").endswith("/Q577"):
                continue
            try:
                amount = float(str(value.get("amount") or ""))
            except ValueError:
                continue
            lifespan = f"{amount:g} years"
            break

        common_name = wikidata_label(entity, "en")
        if common_name and normalized_name(common_name) == target:
            common_name = None
        return SupplementalSpeciesMetadata(
            common_name=common_name,
            common_name_zh=wikidata_label(entity, "zh-hans", "zh", "zh-hant"),
            conservation_status=status,
            diet=(", ".join(food_sources)[:100] or None),
            habitat=("Wikidata habitats: " + ", ".join(habitats) if habitats else None),
            geographic_range=(
                "Wikidata native or endemic range: " + ", ".join(range_labels)
                if range_labels
                else None
            ),
            lifespan=lifespan,
            sources={
                "wikidata": {
                    "entity_id": entity_id,
                    "url": f"https://www.wikidata.org/wiki/{entity_id}",
                    "properties": [
                        property_id for property_id, values in linked.items() if values
                    ] + (["P2250"] if lifespan else []),
                }
            },
        )


class WikimediaDepictsClient:
    """Use Commons files explicitly tagged as depicting the exact Wikidata taxon."""

    source_name = "Wikimedia Commons exact depicts"
    source_tier = "primary"

    def __init__(self, user_agent: str, retries: int = 3) -> None:
        self.retries = retries
        self.client = httpx.Client(
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _get(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        request_params = {**params, "format": "json", "formatversion": "2", "maxlag": "5"}
        for attempt in range(self.retries + 1):
            response = self.client.get(url, params=request_params)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else min(2**attempt, 30)
                time.sleep(wait + random.uniform(0, 0.5))
                continue
            response.raise_for_status()
            payload = response.json()
            if (payload.get("error") or {}).get("code") == "maxlag":
                if attempt == self.retries:
                    raise RuntimeError("Wikimedia API remained under high load")
                time.sleep(min(2**attempt, 30))
                continue
            return payload
        raise RuntimeError("Wikimedia request retries exhausted")

    def _taxon_qid(self, scientific_name: str) -> str | None:
        search = self._get(
            WIKIDATA_API_ROOT,
            {
                "action": "wbsearchentities",
                "search": scientific_name,
                "language": "en",
                "type": "item",
                "limit": 10,
            },
        )
        entity_ids = [
            str(item.get("id"))
            for item in search.get("search") or []
            if re.fullmatch(r"Q\d+", str(item.get("id") or ""))
        ]
        if not entity_ids:
            return None
        entities_payload = self._get(
            WIKIDATA_API_ROOT,
            {
                "action": "wbgetentities",
                "ids": "|".join(entity_ids),
                "props": "claims",
            },
        )
        target = normalized_name(scientific_name)
        entities = entities_payload.get("entities") or {}
        for entity_id in entity_ids:
            claims = (entities.get(entity_id) or {}).get("claims") or {}
            for claim in claims.get("P225") or []:
                value = (
                    ((claim.get("mainsnak") or {}).get("datavalue") or {}).get("value")
                )
                if normalized_name(str(value or "")) == target:
                    return entity_id
        return None

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 40
    ) -> list[SpeciesImageCandidate]:
        qid = self._taxon_qid(taxon.scientific_name)
        if qid is None:
            return []
        payload = self._get(
            COMMONS_API_ROOT,
            {
                "action": "query",
                "generator": "search",
                "gsrsearch": f"haswbstatement:P180={qid}",
                "gsrnamespace": 6,
                "gsrlimit": min(limit, 50),
                "prop": "imageinfo|info",
                "inprop": "url",
                "iiprop": "url|mime|size|extmetadata",
                "iiurlwidth": 2400,
            },
        )
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        for page in (payload.get("query") or {}).get("pages") or []:
            image_info = (page.get("imageinfo") or [{}])[0]
            mime = str(image_info.get("mime") or "")
            if mime not in {"image/jpeg", "image/png", "image/webp"}:
                continue
            try:
                width = int(image_info.get("width") or 0)
                height = int(image_info.get("height") or 0)
            except (TypeError, ValueError):
                continue
            if (
                width < MIN_IMAGE_WIDTH
                or height < MIN_IMAGE_HEIGHT
                or width * height < MIN_IMAGE_PIXELS
            ):
                continue
            extmetadata = image_info.get("extmetadata") or {}
            license_details = allowed_image_license(
                _metadata_value(extmetadata, "LicenseUrl")
            )
            if license_details is None:
                continue
            identifier = str(
                image_info.get("thumburl") or image_info.get("url") or ""
            ).strip()
            if not identifier or identifier in seen_urls:
                continue
            seen_urls.add(identifier)
            license_name, license_url = license_details
            page_id = str(page.get("pageid") or page.get("title") or identifier)
            candidates.append(
                SpeciesImageCandidate(
                    occurrence_key=f"commons_{page_id}",
                    identifier=identifier,
                    source_url=(str(page.get("canonicalurl") or "").strip() or None),
                    license=license_name,
                    license_url=license_url,
                    creator=(_metadata_value(extmetadata, "Artist") or None),
                    title=(str(page.get("title") or "").removeprefix("File:") or None),
                    source=self.source_name,
                )
            )
            if len(candidates) >= limit:
                break
        return candidates

    def download_image(self, url: str) -> tuple[bytes, str | None]:
        return download_remote_image(self.client, url)


class OpenverseClient:
    """Open-license aggregator queried by exact scientific name as a fallback."""

    source_name = "Openverse exact scientific-name media"
    source_tier = "fallback"

    def __init__(self, user_agent: str, retries: int = 3) -> None:
        self.retries = retries
        self.client = httpx.Client(
            base_url=OPENVERSE_API_ROOT,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _get(self, params: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(self.retries + 1):
            response = self.client.get("/images/", params=params)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                wait = float(retry_after) if retry_after else min(2**attempt, 30)
                time.sleep(wait + random.uniform(0, 0.5))
                continue
            response.raise_for_status()
            return response.json()
        raise RuntimeError("Openverse request retries exhausted")

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 120
    ) -> list[SpeciesImageCandidate]:
        target = normalized_name(taxon.scientific_name)
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        page = 1
        while len(candidates) < limit and page <= 4:
            payload = self._get(
                {
                    "q": f'"{taxon.scientific_name}"',
                    "license": "cc0,by,pdm",
                    "category": "photograph,illustration",
                    "size": "large",
                    "mature": "false",
                    "page_size": min(50, limit),
                    "page": page,
                }
            )
            results = payload.get("results") or []
            if not results:
                break
            for media in results:
                title = str(media.get("title") or "")
                tags = {
                    normalized_name(str(tag.get("name") or ""))
                    for tag in media.get("tags") or []
                    if isinstance(tag, dict)
                }
                if canonical_binomial(title) != target and target not in tags:
                    continue
                if media.get("mature") is True:
                    continue
                license_details = allowed_image_license(media.get("license_url"))
                if license_details is None:
                    continue
                try:
                    width = int(media.get("width") or 0)
                    height = int(media.get("height") or 0)
                except (TypeError, ValueError):
                    continue
                if (
                    width < MIN_IMAGE_WIDTH
                    or height < MIN_IMAGE_HEIGHT
                    or width * height < MIN_IMAGE_PIXELS
                ):
                    continue
                identifier = str(media.get("url") or "").strip()
                if not identifier or identifier in seen_urls:
                    continue
                seen_urls.add(identifier)
                license_name, license_url = license_details
                provider = str(media.get("provider") or media.get("source") or "")
                candidates.append(
                    SpeciesImageCandidate(
                        occurrence_key=f"openverse_{media.get('id')}",
                        identifier=identifier,
                        source_url=(
                            str(media.get("foreign_landing_url") or "").strip()
                            or str(media.get("detail_url") or "").strip()
                            or None
                        ),
                        license=license_name,
                        license_url=license_url,
                        creator=(str(media.get("creator") or "").strip() or None),
                        title=title or None,
                        source=(
                            f"{self.source_name} ({provider})"
                            if provider
                            else self.source_name
                        ),
                    )
                )
                if len(candidates) >= limit:
                    return candidates
            if page >= int(payload.get("page_count") or page):
                break
            page += 1
        return candidates

    def download_image(self, url: str) -> tuple[bytes, str | None]:
        return download_remote_image(self.client, url)


class EolClient:
    source_name = "Encyclopedia of Life"
    source_tier = "fallback"

    def __init__(self, user_agent: str, retries: int = 3) -> None:
        self.retries = retries
        self.client = httpx.Client(
            base_url=EOL_API_ROOT,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )

    def close(self) -> None:
        self.client.close()

    def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(self.retries + 1):
            response = self.client.get(path, params=params)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.retries:
                    response.raise_for_status()
                time.sleep(min(2**attempt, 30) + random.uniform(0, 0.5))
                continue
            response.raise_for_status()
            return response.json()
        raise RuntimeError("EOL request retries exhausted")

    def _page_id(self, scientific_name: str) -> int | None:
        payload = self._get(
            "/search/1.0.json",
            {"q": scientific_name, "page": 1, "exact": "true"},
        )
        target = normalized_name(scientific_name)
        for result in payload.get("results") or []:
            if normalized_name(str(result.get("title") or "")) != target:
                continue
            try:
                return int(result["id"])
            except (KeyError, TypeError, ValueError):
                continue
        return None

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 40
    ) -> list[SpeciesImageCandidate]:
        page_id = self._page_id(taxon.scientific_name)
        if page_id is None:
            return []
        target = normalized_name(taxon.scientific_name)
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        page_number = 1
        while len(candidates) < limit and page_number <= 4:
            payload = self._get(
                f"/pages/1.0/{page_id}.json",
                {
                    "details": "true",
                    "images_per_page": min(75, limit),
                    "images_page": page_number,
                    "videos_per_page": 0,
                    "sounds_per_page": 0,
                    "maps_per_page": 0,
                    "texts_per_page": 0,
                    "licenses": "all",
                    "vetted": 1,
                },
            )
            concept = payload.get("taxonConcept") or {}
            if canonical_binomial(concept.get("scientificName")) != target:
                return []
            data_objects = concept.get("dataObjects") or []
            if not data_objects:
                break
            for media in data_objects:
                if not str(media.get("dataType") or "").endswith("StillImage"):
                    continue
                identifier = str(
                    media.get("mediaURL") or media.get("eolMediaURL") or ""
                ).strip()
                if not identifier or identifier in seen_urls:
                    continue
                license_details = allowed_image_license(media.get("license"))
                if license_details is None:
                    continue
                license_name, license_url = license_details
                record_key = str(media.get("identifier") or identifier)
                creator = media.get("rightsHolder") or media.get("rights")
                candidates.append(
                    SpeciesImageCandidate(
                        occurrence_key=record_key,
                        identifier=identifier,
                        source_url=(str(media.get("source") or "").strip() or None),
                        license=license_name,
                        license_url=license_url,
                        creator=(str(creator).strip() if creator else None),
                        title=(
                            str(media.get("title")).strip()
                            if media.get("title")
                            else None
                        ),
                        source=self.source_name,
                    )
                )
                seen_urls.add(identifier)
                if len(candidates) >= limit:
                    break
            if len(data_objects) < min(75, limit):
                break
            page_number += 1
        return candidates

    def download_image(self, url: str) -> tuple[bytes, str | None]:
        return download_remote_image(self.client, url)


class BhlClient:
    source_name = "Biodiversity Heritage Library"
    source_tier = "fallback"

    def __init__(self, api_key: str, user_agent: str, retries: int = 3) -> None:
        if not api_key.strip():
            raise ValueError("BHL_API_KEY is required")
        self.api_key = api_key.strip()
        self.retries = retries
        self.client = httpx.Client(
            timeout=httpx.Timeout(12, connect=8),
            follow_redirects=True,
            headers={"User-Agent": user_agent, "Accept": "application/json"},
        )
        self._rights_cache: dict[str, tuple[str, str, str | None] | None] = {}

    def close(self) -> None:
        self.client.close()

    def _get(self, params: dict[str, Any]) -> dict[str, Any]:
        request_params = {**params, "format": "json", "apikey": self.api_key}
        for attempt in range(self.retries + 1):
            started = time.monotonic()
            try:
                with self.client.stream(
                    "GET", BHL_API_ROOT, params=request_params
                ) as response:
                    if response.status_code == 429 or response.status_code >= 500:
                        if attempt == self.retries:
                            response.raise_for_status()
                        time.sleep(min(2**attempt, 30) + random.uniform(0, 0.5))
                        continue
                    response.raise_for_status()
                    chunks: list[bytes] = []
                    size = 0
                    for chunk in response.iter_bytes():
                        size += len(chunk)
                        if size > MAX_BHL_RESPONSE_BYTES:
                            raise BhlQuerySkipped("response exceeded 8 MiB")
                        if time.monotonic() - started > MAX_BHL_REQUEST_SECONDS:
                            raise BhlQuerySkipped("response exceeded 15 seconds")
                        chunks.append(chunk)
                payload = json.loads(b"".join(chunks))
            except httpx.TimeoutException as exc:
                raise BhlQuerySkipped("request timed out") from exc
            if str(payload.get("Status") or "").casefold() != "ok":
                raise RuntimeError(
                    f"BHL API error: {payload.get('ErrorMessage') or 'unknown error'}"
                )
            return payload
        raise RuntimeError("BHL request retries exhausted")

    def _item_license(self, item_id: str) -> tuple[str, str, str | None] | None:
        if item_id in self._rights_cache:
            return self._rights_cache[item_id]
        payload = self._get(
            {"op": "GetItemMetadata", "id": item_id, "idtype": "bhl"}
        )
        item = (payload.get("Result") or [{}])[0]
        explicit_license = allowed_image_license(item.get("LicenseUrl"))
        if explicit_license is not None:
            result = (*explicit_license, str(item.get("HoldingInstitution") or "").strip() or None)
            self._rights_cache[item_id] = result
            return result
        status = re.sub(
            r"[_\s]+", " ", str(item.get("CopyrightStatus") or "").casefold()
        ).strip()
        if not any(
            marker in status
            for marker in ("public domain", "not in copyright", "out of copyright")
        ):
            self._rights_cache[item_id] = None
            return None
        result = (
            "Public Domain",
            "https://about.biodiversitylibrary.org/help/copyright-and-reuse/",
            str(item.get("HoldingInstitution") or "").strip() or None,
        )
        self._rights_cache[item_id] = result
        return result

    def image_candidates(
        self, taxon: TaxonCandidate, limit: int = 40
    ) -> list[SpeciesImageCandidate]:
        try:
            payload = self._get(
                {"op": "GetNameMetadata", "name": taxon.scientific_name}
            )
        except BhlQuerySkipped as exc:
            print(
                f"image_source_skipped {taxon.scientific_name} "
                f"source={self.source_name}: {exc}",
                file=sys.stderr,
                flush=True,
            )
            return []
        target = normalized_name(taxon.scientific_name)
        candidates: list[SpeciesImageCandidate] = []
        seen_urls: set[str] = set()
        items_checked = 0
        for name_record in payload.get("Result") or []:
            if canonical_binomial(name_record.get("NameCanonical")) != target:
                continue
            for title in name_record.get("Titles") or []:
                title_text = str(title.get("ShortTitle") or "").strip()
                for item in title.get("Items") or []:
                    item_id = str(item.get("ItemID") or "").strip()
                    if not item_id:
                        continue
                    if items_checked >= MAX_BHL_ITEMS_PER_SPECIES:
                        return candidates
                    items_checked += 1
                    try:
                        item_license = self._item_license(item_id)
                    except BhlQuerySkipped:
                        continue
                    if item_license is None:
                        continue
                    license_name, license_url, institution = item_license
                    for page in item.get("Pages") or []:
                        page_types = {
                            str(value.get("PageTypeName") or "").strip().casefold()
                            for value in (page.get("PageTypes") or [])
                            if isinstance(value, dict)
                        }
                        page_prefixes = {
                            str(value.get("Prefix") or "").strip().casefold()
                            for value in (page.get("PageNumbers") or [])
                            if isinstance(value, dict)
                        }
                        if "illustration" not in page_types and "plate" not in page_prefixes:
                            continue
                        identifier = str(page.get("FullSizeImageUrl") or "").strip()
                        if not identifier or identifier in seen_urls:
                            continue
                        page_id = str(page.get("PageID") or "").strip()
                        candidates.append(
                            SpeciesImageCandidate(
                                occurrence_key=page_id,
                                identifier=identifier,
                                source_url=(
                                    str(page.get("PageUrl") or "").strip() or None
                                ),
                                license=license_name,
                                license_url=license_url,
                                creator=institution,
                                title=(title_text or f"BHL illustration page {page_id}"),
                                source=self.source_name,
                            )
                        )
                        seen_urls.add(identifier)
                        if len(candidates) >= limit:
                            return candidates
        return candidates

    def download_image(self, url: str) -> tuple[bytes, str | None]:
        return download_remote_image(self.client, url)


def enrich_species(
    species: Species,
    page: WikipediaPage,
    zh_summary: str | None,
    overwrite_habitat: bool,
    overwrite_description: bool,
) -> None:
    intro, sections = split_sections(page.extract)
    extracted_habitat_sections = habitat_sections(sections)
    range_sections = relevant_sections(sections, RANGE_TERMS)
    behavior_sections = relevant_sections(sections, BEHAVIOR_TERMS)
    habitat_text = compact_text(extracted_habitat_sections)
    range_text = compact_text(range_sections) or extract_intro_range(intro)
    behavior_text = compact_text(behavior_sections)
    diet_value = extract_diet(sections)
    lifespan_value = extract_lifespan(page.extract)

    enrich_species_metadata(species, page, zh_summary)
    species.habitat_details = {
        "source": "Wikipedia",
        "source_language": "en",
        "source_url": page.url,
        "source_page_id": page.page_id,
        "source_revision_id": page.revision_id,
        "sections": extracted_habitat_sections,
        "range_sections": range_sections,
        "diet_sections": relevant_sections(sections, DIET_TERMS),
        "behavior_sections": behavior_sections,
        "lifespan_evidence": lifespan_value,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
    if range_text:
        species.geographic_range = range_text
    if habitat_text and (overwrite_habitat or not species.habitat):
        species.habitat = habitat_text
    if intro and (overwrite_description or not species.description):
        species.description = intro
    if diet_value and not species.diet:
        species.diet = diet_value
    if behavior_text and not species.behavior:
        species.behavior = behavior_text
    if lifespan_value and not species.lifespan:
        species.lifespan = lifespan_value
    species.updated_at = utc_now_naive()


def enrich_species_metadata(
    species: Species, page: WikipediaPage, zh_summary: str | None
) -> None:
    intro, _ = split_sections(page.extract)
    species.wikipedia_url = page.url
    species.wikipedia_page_title = page.title
    species.wikipedia_revision_id = page.revision_id
    species.wikipedia_summary = intro or None
    species.wikipedia_summary_zh = zh_summary
    species.source_updated_at = page.revision_timestamp
    species.updated_at = utc_now_naive()


def build_new_species(
    taxon: TaxonCandidate,
    page: WikipediaPage,
    zh_summary: str | None,
    supplemental: SupplementalSpeciesMetadata | None = None,
) -> Species:
    page_title = re.sub(r"\s+", " ", page.title.strip())
    common_name = (
        page_title
        if normalized_name(page_title) != normalized_name(taxon.scientific_name)
        else taxon.scientific_name
    )
    species = Species(
        scientific_name=taxon.scientific_name,
        common_name=common_name[:255],
        common_name_zh=((page.zh_title or "")[:255] or None),
        kingdom=taxon.kingdom[:50],
        category=category_for_taxon(taxon.kingdom, taxon.class_name),
        phylum=(taxon.phylum or "")[:50] or None,
        class_name=(taxon.class_name or "")[:50] or None,
        order_name=(taxon.order_name or "")[:50] or None,
        family=(taxon.family or "")[:50] or None,
        genus=(taxon.genus or "")[:50] or None,
        conservation_status="DD",
        observation_count=0,
        is_featured=False,
    )
    enrich_species(
        species,
        page,
        zh_summary,
        overwrite_habitat=False,
        overwrite_description=False,
    )
    species.habitat_details["taxonomy_source"] = {
        "name": "GBIF Backbone Taxonomy",
        "usage_key": taxon.gbif_key,
    }
    if supplemental is not None:
        merge_supplemental_metadata(species, supplemental)
    return species


def resource_pic_folder_name(taxon: TaxonCandidate) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", taxon.scientific_name.casefold()).strip("_")
    return f"{slug}_{taxon.gbif_key}"


def _perceptual_hash(image: Image.Image) -> str:
    grayscale = image.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    pixels = list(grayscale.getdata())
    bits = 0
    for row in range(8):
        for column in range(8):
            bits = (bits << 1) | int(
                pixels[row * 9 + column] > pixels[row * 9 + column + 1]
            )
    return f"{bits:016x}"


def perceptual_hash_distance(left: str, right: str) -> int:
    try:
        return (int(left, 16) ^ int(right, 16)).bit_count()
    except (TypeError, ValueError):
        return 64


def assess_image_quality(data: bytes) -> ImageQualityAssessment:
    try:
        with Image.open(BytesIO(data)) as source:
            width, height = source.size
            if width * height > MAX_IMAGE_PIXELS:
                raise ValueError("image pixel count exceeds safety limit")
            source.load()
            image = ImageOps.exif_transpose(source).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError(f"invalid image: {exc}") from exc

    width, height = image.size
    pixels = width * height
    megapixels = round(pixels / 1_000_000, 3)
    aspect_ratio = max(width, height) / max(1, min(width, height))
    grayscale = ImageOps.contain(image.convert("L"), (512, 512))
    entropy = float(grayscale.entropy())
    edges = grayscale.filter(ImageFilter.FIND_EDGES)
    if edges.width > 10 and edges.height > 10:
        edges = edges.crop((5, 5, edges.width - 5, edges.height - 5))
    edge_variance = float(ImageStat.Stat(edges).var[0])
    image_hash = _perceptual_hash(image)

    reason: str | None = None
    if width < MIN_IMAGE_WIDTH or height < MIN_IMAGE_HEIGHT or pixels < MIN_IMAGE_PIXELS:
        reason = "low_resolution"
    elif aspect_ratio > MAX_IMAGE_ASPECT_RATIO:
        reason = "extreme_aspect_ratio"
    elif entropy < MIN_IMAGE_ENTROPY:
        reason = "low_visual_information"
    elif edge_variance < MIN_IMAGE_EDGE_VARIANCE:
        reason = "likely_blurry"

    resolution_score = min(45.0, 18.0 * math.log2(max(1.0, pixels / MIN_IMAGE_PIXELS) + 1.0))
    sharpness_score = min(45.0, 6.0 * math.log2(max(1.0, edge_variance)))
    information_score = min(20.0, entropy * 2.5)
    score = round(resolution_score + sharpness_score + information_score, 3)
    return ImageQualityAssessment(
        accepted=reason is None,
        reason=reason,
        width=width,
        height=height,
        megapixels=megapixels,
        entropy=round(entropy, 3),
        edge_variance=round(edge_variance, 3),
        score=score,
        perceptual_hash=image_hash,
    )


def quality_metadata(quality: ImageQualityAssessment) -> dict[str, Any]:
    return {
        "accepted": quality.accepted,
        "reason": quality.reason,
        "width": quality.width,
        "height": quality.height,
        "megapixels": quality.megapixels,
        "entropy": quality.entropy,
        "edge_variance": quality.edge_variance,
        "score": quality.score,
        "perceptual_hash": quality.perceptual_hash,
    }


def download_species_images(
    image_clients: Any,
    taxon: TaxonCandidate,
    root: Path,
    max_images: int,
    progress_callback: Any | None = None,
) -> SpeciesImageDownloadResult:
    if max_images <= 0:
        return SpeciesImageDownloadResult(urls=[])
    folder_name = resource_pic_folder_name(taxon)
    target_dir = root / folder_name
    metadata_path = target_dir / "metadata.json"
    metadata: dict[str, Any] = {
        "scientific_name": taxon.scientific_name,
        "gbif_key": taxon.gbif_key,
        "images": [],
    }
    if metadata_path.exists():
        try:
            loaded = json.loads(metadata_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("images"), list):
                metadata = loaded
        except (OSError, ValueError, TypeError):
            pass

    result = SpeciesImageDownloadResult(urls=[])
    valid_existing: list[dict[str, Any]] = []
    rejected_images = [
        item
        for item in (metadata.get("rejected_images") or [])
        if isinstance(item, dict)
    ]
    seen_sources: set[str] = set()
    seen_hashes: set[str] = set()
    seen_perceptual_hashes: list[str] = []
    for image in rejected_images:
        seen_sources.add(str(image.get("original_url") or ""))
    for image in metadata.get("images") or []:
        if not isinstance(image, dict):
            continue
        filename = str(image.get("filename") or "")
        image_path = target_dir / filename
        if not filename or not image_path.is_file():
            continue
        try:
            quality = assess_image_quality(image_path.read_bytes())
        except (OSError, ValueError) as exc:
            quality = None
            image["rejected_reason"] = f"invalid_existing_image: {exc}"
        seen_sources.add(str(image.get("original_url") or ""))
        seen_hashes.add(str(image.get("sha256") or ""))
        if quality is None or not quality.accepted:
            image["quality"] = quality_metadata(quality) if quality else None
            image["rejected_reason"] = (
                quality.reason if quality else image["rejected_reason"]
            )
            image["rejected_at"] = datetime.now(timezone.utc).isoformat()
            rejected_images.append(image)
            result.rejected_quality += 1
            continue
        image["quality"] = quality_metadata(quality)
        valid_existing.append(image)
        seen_perceptual_hashes.append(quality.perceptual_hash)
    metadata["images"] = valid_existing
    if len(valid_existing) >= max_images:
        valid_existing.sort(
            key=lambda item: float((item.get("quality") or {}).get("score") or 0),
            reverse=True,
        )
        result.urls = [
            str(item["public_url"]) for item in valid_existing[:max_images]
        ]
        return result

    candidate_limit = min(
        200,
        max(
            MIN_IMAGE_CANDIDATE_POOL,
            max_images * IMAGE_CANDIDATE_MULTIPLIER + len(seen_sources),
        ),
    )
    clients = (
        list(image_clients)
        if isinstance(image_clients, (list, tuple))
        else [image_clients]
    )
    staged: list[dict[str, Any]] = []
    primary_clients = [
        client
        for client in clients
        if getattr(client, "source_tier", "primary") != "fallback"
    ]
    fallback_clients = [
        client
        for client in clients
        if getattr(client, "source_tier", "primary") == "fallback"
    ]

    def collect_tier(source_clients: list[Any], tier: str) -> None:
        candidate_groups: list[tuple[Any, list[SpeciesImageCandidate]]] = []
        for source_client in source_clients:
            source_name = str(
                getattr(
                    source_client,
                    "source_name",
                    source_client.__class__.__name__,
                )
            )
            try:
                source_candidates = source_client.image_candidates(
                    taxon, limit=candidate_limit
                )
                result.source_candidates[source_name] = len(source_candidates)
                if tier == "primary":
                    result.primary_candidates += len(source_candidates)
                else:
                    result.fallback_candidates += len(source_candidates)
                candidate_groups.append((source_client, source_candidates))
            except Exception as exc:
                result.source_errors += 1
                result.source_candidates[source_name] = 0
                print(
                    f"image_source_failed {taxon.scientific_name} "
                    f"source={source_name}: {exc}",
                    file=sys.stderr,
                    flush=True,
                )
            finally:
                if progress_callback is not None:
                    progress_callback()

        candidates: list[tuple[Any, SpeciesImageCandidate]] = []
        combined_limit = candidate_limit * max(1, len(candidate_groups))
        candidate_index = 0
        while len(candidates) < combined_limit:
            added = False
            for source_client, source_candidates in candidate_groups:
                if candidate_index >= len(source_candidates):
                    continue
                candidates.append((source_client, source_candidates[candidate_index]))
                added = True
                if len(candidates) >= combined_limit:
                    break
            if not added:
                break
            candidate_index += 1

        tier_evaluated = 0
        for source_client, candidate in candidates:
            if tier_evaluated >= candidate_limit:
                break
            if candidate.identifier in seen_sources:
                continue
            try:
                data, content_type = source_client.download_image(candidate.identifier)
                result.evaluated += 1
                tier_evaluated += 1
                extension = image_extension(data, content_type)
                if extension is None:
                    raise ValueError("downloaded content is not a supported image")
                quality = assess_image_quality(data)
                candidate_record = {
                    "original_url": candidate.identifier,
                    "source_url": candidate.source_url,
                    "source": candidate.source,
                    "source_tier": tier,
                    "occurrence_key": candidate.occurrence_key,
                    "source_record_key": str(candidate.occurrence_key),
                    "creator": candidate.creator,
                    "title": candidate.title,
                    "license": candidate.license,
                    "license_url": candidate.license_url,
                    "quality": quality_metadata(quality),
                }
                seen_sources.add(candidate.identifier)
                if not quality.accepted:
                    candidate_record["rejected_reason"] = quality.reason
                    candidate_record["rejected_at"] = (
                        datetime.now(timezone.utc).isoformat()
                    )
                    rejected_images.append(candidate_record)
                    result.rejected_quality += 1
                    continue
                digest = hashlib.sha256(data).hexdigest()
                if digest in seen_hashes:
                    result.duplicates += 1
                    continue
                duplicate_index = next(
                    (
                        index
                        for index, item in enumerate(staged)
                        if perceptual_hash_distance(
                            quality.perceptual_hash,
                            item["quality"].perceptual_hash,
                        )
                        <= PERCEPTUAL_HASH_DISTANCE
                    ),
                    None,
                )
                if any(
                    perceptual_hash_distance(quality.perceptual_hash, existing_hash)
                    <= PERCEPTUAL_HASH_DISTANCE
                    for existing_hash in seen_perceptual_hashes
                ):
                    result.duplicates += 1
                    continue
                staged_item = {
                    "candidate": candidate,
                    "record": candidate_record,
                    "data": data,
                    "extension": extension,
                    "digest": digest,
                    "quality": quality,
                    "source_tier": tier,
                }
                if duplicate_index is not None:
                    result.duplicates += 1
                    existing = staged[duplicate_index]
                    should_replace = (
                        existing["source_tier"] == "fallback" and tier == "primary"
                    ) or (
                        existing["source_tier"] == tier
                        and quality.score > existing["quality"].score
                    )
                    if should_replace:
                        staged[duplicate_index] = staged_item
                    continue
                staged.append(staged_item)
            except Exception as exc:
                result.errors += 1
                print(
                    f"image_download_failed {taxon.scientific_name}: {exc}",
                    file=sys.stderr,
                    flush=True,
                )
            finally:
                if progress_callback is not None:
                    progress_callback()

    collect_tier(primary_clients, "primary")
    if len(valid_existing) + len(staged) < max_images and fallback_clients:
        result.fallback_used = True
        collect_tier(fallback_clients, "fallback")

    remaining = max(0, max_images - len(valid_existing))
    staged.sort(
        key=lambda item: (
            0 if item["source_tier"] == "primary" else 1,
            -item["quality"].score,
        )
    )
    selected = staged[:remaining]
    result.not_selected = max(0, len(staged) - len(selected))
    for item in selected:
        candidate = item["candidate"]
        digest = item["digest"]
        record_key = re.sub(
            r"[^A-Za-z0-9_-]+", "_", str(candidate.occurrence_key)
        ).strip("_")[:80] or "image"
        filename = f"{record_key}_{digest[:12]}{item['extension']}"
        target_dir.mkdir(parents=True, exist_ok=True)
        image_path = target_dir / filename
        temporary_path = image_path.with_suffix(image_path.suffix + ".tmp")
        temporary_path.write_bytes(item["data"])
        temporary_path.replace(image_path)
        public_url = f"/resource_pic/{folder_name}/{filename}"
        item["record"].update(
            {
                "filename": filename,
                "public_url": public_url,
                "sha256": digest,
                "bytes": len(item["data"]),
                "downloaded_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        valid_existing.append(item["record"])
        seen_hashes.add(digest)
        seen_perceptual_hashes.append(item["quality"].perceptual_hash)
        result.downloaded += 1
        if item["source_tier"] == "primary":
            result.primary_selected += 1
        else:
            result.fallback_selected += 1

    primary_source_names = {
        InaturalistClient.source_name,
        WikimediaDepictsClient.source_name,
    }
    valid_existing.sort(
        key=lambda item: (
            0
            if item.get("source_tier") == "primary"
            or item.get("source") in primary_source_names
            else 1,
            -float((item.get("quality") or {}).get("score") or 0),
        )
    )
    metadata["images"] = valid_existing
    metadata["rejected_images"] = rejected_images[-500:]
    metadata["target_count"] = max_images
    metadata["quality_status"] = (
        "complete" if len(valid_existing) >= max_images else "incomplete"
    )
    if metadata["images"] or metadata["rejected_images"]:
        target_dir.mkdir(parents=True, exist_ok=True)
        metadata["updated_at"] = datetime.now(timezone.utc).isoformat()
        temporary_metadata = metadata_path.with_suffix(".json.tmp")
        temporary_metadata.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        temporary_metadata.replace(metadata_path)
    result.urls = [
        str(item["public_url"]) for item in metadata["images"][:max_images]
    ]
    return result


def scientific_names_from_file(path: Path) -> list[str]:
    names: list[str] = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        value = line.strip()
        if value and not value.startswith("#"):
            names.append(value)
    return names


def fetch_supplemental_metadata(
    taxon: TaxonCandidate,
    page: WikipediaPage,
    gbif_client: GbifClient,
    wikidata_client: WikidataMetadataClient,
    counters: dict[str, int],
) -> SupplementalSpeciesMetadata:
    items: list[SupplementalSpeciesMetadata] = []
    try:
        wikidata_metadata = wikidata_client.metadata_for_page(taxon, page)
        items.append(wikidata_metadata)
        if wikidata_metadata.sources:
            counters["wikidata_enriched"] += 1
    except Exception as exc:
        counters["supplemental_errors"] += 1
        print(
            f"metadata_warning {taxon.scientific_name} source=wikidata: {exc}",
            file=sys.stderr,
            flush=True,
        )
    try:
        occurrence_metadata = gbif_client.occurrence_metadata(taxon)
        items.append(occurrence_metadata)
        if occurrence_metadata.latitude is not None or occurrence_metadata.geographic_range:
            counters["gbif_occurrence_enriched"] += 1
    except Exception as exc:
        counters["supplemental_errors"] += 1
        print(
            f"metadata_warning {taxon.scientific_name} source=gbif_occurrences: {exc}",
            file=sys.stderr,
            flush=True,
        )
    return combine_supplemental_metadata(*items)


def run_species_discovery(
    db: Any,
    wikipedia_client: WikipediaClient,
    gbif_client: GbifClient,
    wikidata_client: WikidataMetadataClient,
    args: argparse.Namespace,
    counters: dict[str, int],
) -> None:
    explicit_names = list(args.add_scientific_name or [])
    if args.add_from_file:
        explicit_names.extend(scientific_names_from_file(args.add_from_file))

    existing_names = {
        normalized_name(value)
        for value in db.scalars(select(Species.scientific_name))
    }
    candidates: list[TaxonCandidate] = []
    next_offsets: dict[str, int] | None = None

    if explicit_names:
        seen_names: set[str] = set()
        for raw_name in explicit_names:
            name = re.sub(r"\s+", " ", raw_name.strip())
            normalized = normalized_name(name)
            if not name or normalized in seen_names:
                continue
            seen_names.add(normalized)
            if normalized in existing_names:
                counters["existing"] += 1
                print(f"existing {name}", flush=True)
                continue
            taxon = gbif_client.match(name)
            if taxon is None:
                counters["rejected"] += 1
                print(f"taxonomy_rejected {name}", flush=True)
                continue
            candidates.append(taxon)
    else:
        offsets = load_discovery_state(args.discovery_state)
        candidates, next_offsets = gbif_client.discover(
            offsets, args.discovery_scan_limit
        )

    unique_candidates: list[TaxonCandidate] = []
    seen_candidates: set[str] = set()
    for taxon in candidates:
        normalized = normalized_name(taxon.scientific_name)
        if normalized in seen_candidates:
            continue
        seen_candidates.add(normalized)
        unique_candidates.append(taxon)

    for index, taxon in enumerate(unique_candidates, start=1):
        accepted_count = (
            counters["would_create"] if args.dry_run else counters["created"]
        )
        if args.discover_new and accepted_count >= args.discover_new:
            break
        counters["discovered"] += 1
        normalized = normalized_name(taxon.scientific_name)
        if normalized in existing_names:
            counters["existing"] += 1
            print(
                f"[{index}/{len(unique_candidates)}] existing "
                f"{taxon.scientific_name} gbif_key={taxon.gbif_key}",
                flush=True,
            )
            continue
        try:
            result = wikipedia_client.fetch(taxon.scientific_name)
            if result is None:
                counters["missing"] += 1
                print(
                    f"[{index}/{len(unique_candidates)}] missing "
                    f"{taxon.scientific_name} gbif_key={taxon.gbif_key}",
                    flush=True,
                )
                continue
            page, zh_summary = result
            counters["fetched"] += 1
            validation = validate_page(
                taxon.scientific_name,
                page,
                zh_summary,
                min_score=args.min_score,
            )
            if not validation.approved:
                status = (
                    "rejected"
                    if any(
                        issue in FATAL_VALIDATION_ISSUES
                        for issue in validation.issues
                    )
                    else "pending"
                )
                counters[status] += 1
                print(
                    f"[{index}/{len(unique_candidates)}] {status} "
                    f"{taxon.scientific_name} -> {page.title} "
                    f"score={validation.score} issues={validation.issues} "
                    f"gbif_key={taxon.gbif_key}",
                    flush=True,
                )
                continue
            if args.dry_run:
                counters["would_create"] += 1
                print(
                    f"[{index}/{len(unique_candidates)}] would_create "
                    f"{taxon.scientific_name} -> {page.title} "
                    f"gbif_key={taxon.gbif_key}",
                    flush=True,
                )
                continue

            species = build_new_species(
                taxon,
                page,
                zh_summary,
                fetch_supplemental_metadata(
                    taxon, page, gbif_client, wikidata_client, counters
                ),
            )
            if args.images_per_species:
                image_result = download_species_images(
                    gbif_client,
                    taxon,
                    args.resource_pic_dir,
                    args.images_per_species,
                )
                species.image_urls = image_result.urls or None
                counters["images_downloaded"] += image_result.downloaded
                counters["image_errors"] += image_result.errors
                counters["images_rejected_quality"] += (
                    image_result.rejected_quality
                )
                counters["image_duplicates"] += image_result.duplicates
                if not image_result.urls:
                    counters["images_missing"] += 1
            db.add(species)
            db.flush()
            staging = stage_result(db, species, page, zh_summary, validation)
            staging.status = "imported"
            staging.imported_at = utc_now_naive()
            db.commit()
            existing_names.add(normalized)
            counters["created"] += 1
            counters["imported"] += 1
            print(
                f"[{index}/{len(unique_candidates)}] created "
                f"{taxon.scientific_name} -> {page.title} "
                f"gbif_key={taxon.gbif_key}",
                flush=True,
            )
        except WikipediaUnavailable:
            db.rollback()
            raise
        except Exception as exc:
            db.rollback()
            counters["errors"] += 1
            print(
                f"failed {taxon.scientific_name}: {exc}",
                file=sys.stderr,
                flush=True,
            )
            if counters["errors"] >= args.max_errors:
                break

    if next_offsets is not None and not args.dry_run:
        save_discovery_state(args.discovery_state, next_offsets)


def page_from_staging(staging: SpeciesEnrichmentStaging) -> WikipediaPage:
    payload = staging.payload or {}
    revision_timestamp = payload.get("revision_timestamp")
    parsed_timestamp = (
        datetime.fromisoformat(revision_timestamp).replace(tzinfo=None)
        if revision_timestamp
        else None
    )
    return WikipediaPage(
        page_id=staging.wikipedia_page_id,
        title=staging.wikipedia_page_title,
        url=staging.wikipedia_url,
        revision_id=staging.wikipedia_revision_id,
        revision_timestamp=parsed_timestamp,
        extract=payload.get("summary") or "",
        zh_title=None,
    )


def stage_result(
    db: Any,
    species: Species,
    page: WikipediaPage,
    zh_summary: str | None,
    validation: ValidationResult,
) -> SpeciesEnrichmentStaging:
    staging = db.scalar(
        select(SpeciesEnrichmentStaging).where(
            SpeciesEnrichmentStaging.species_id == species.id,
            SpeciesEnrichmentStaging.wikipedia_revision_id == page.revision_id,
        )
    )
    if staging is None:
        staging = SpeciesEnrichmentStaging(
            species_id=species.id,
            scientific_name=species.scientific_name,
            wikipedia_page_id=page.page_id,
            wikipedia_revision_id=page.revision_id,
            wikipedia_page_title=page.title,
            wikipedia_url=page.url,
            payload={},
            validation_score=validation.score,
            status="pending",
            fetched_at=utc_now_naive(),
        )
        db.add(staging)
    staging.payload = build_payload(species.scientific_name, page, zh_summary)
    staging.validation_score = validation.score
    staging.validation_issues = validation.issues
    staging.error_message = None
    staging.reviewed_at = utc_now_naive()
    if validation.approved:
        staging.status = "approved"
    elif any(issue in FATAL_VALIDATION_ISSUES for issue in validation.issues):
        staging.status = "rejected"
    else:
        staging.status = "pending"
    db.commit()
    return staging


def stage_missing_result(db: Any, species: Species) -> SpeciesEnrichmentStaging:
    staging = db.scalar(
        select(SpeciesEnrichmentStaging).where(
            SpeciesEnrichmentStaging.species_id == species.id,
            SpeciesEnrichmentStaging.wikipedia_revision_id == 0,
        )
    )
    now = utc_now_naive()
    if staging is None:
        staging = SpeciesEnrichmentStaging(
            species_id=species.id,
            scientific_name=species.scientific_name,
            wikipedia_page_id=0,
            wikipedia_revision_id=0,
            wikipedia_page_title=species.scientific_name,
            wikipedia_url="",
            payload={},
            validation_score=0,
            status="rejected",
            fetched_at=now,
        )
        db.add(staging)
    staging.payload = {
        "scientific_name": species.scientific_name,
        "page_id": None,
        "page_title": None,
        "url": None,
        "revision_id": None,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    }
    staging.validation_score = 0
    staging.validation_issues = ["wikipedia_page_missing"]
    staging.status = "rejected"
    staging.error_message = None
    staging.reviewed_at = now
    staging.imported_at = None
    db.commit()
    return staging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Enrich species from Wikipedia")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--scientific-name")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--overwrite-habitat", action="store_true")
    parser.add_argument("--overwrite-description", action="store_true")
    parser.add_argument("--delay", type=float, default=2.5)
    parser.add_argument("--jitter", type=float, default=0.75)
    parser.add_argument("--min-score", type=int, default=80)
    parser.add_argument("--max-errors", type=int, default=10)
    parser.add_argument("--stage-only", action="store_true")
    parser.add_argument("--import-staged-partials", action="store_true")
    parser.add_argument("--backfill-staged-ranges", action="store_true")
    parser.add_argument(
        "--add-scientific-name",
        action="append",
        default=[],
        help="Resolve one scientific name through GBIF and add it after Wikipedia validation; repeatable",
    )
    parser.add_argument(
        "--add-from-file",
        type=Path,
        help="UTF-8 file containing one scientific name per line",
    )
    parser.add_argument(
        "--discover-new",
        type=int,
        default=0,
        metavar="COUNT",
        help="Automatically add up to COUNT validated species discovered from GBIF occurrence data",
    )
    parser.add_argument(
        "--discovery-scan-limit",
        type=int,
        default=120,
        metavar="COUNT",
        help="Maximum GBIF taxa inspected during automatic discovery (default: 120)",
    )
    parser.add_argument(
        "--images-per-species",
        type=int,
        default=0,
        metavar="COUNT",
        help="Maximum validated GBIF images downloaded for each new species (default: 0)",
    )
    parser.add_argument(
        "--resource-pic-dir",
        type=Path,
        default=RESOURCE_PIC_ROOT,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--discovery-state",
        type=Path,
        default=DEFAULT_DISCOVERY_STATE_PATH,
        help=argparse.SUPPRESS,
    )
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    discovery_requested = bool(
        args.discover_new or args.add_scientific_name or args.add_from_file
    )
    if (
        args.discover_new < 0
        or args.discovery_scan_limit <= 0
        or args.images_per_species < 0
    ):
        print(
            "discovery counts must be non-negative and scan limit must be positive",
            file=sys.stderr,
        )
        return 2
    if args.discover_new and (args.add_scientific_name or args.add_from_file):
        print(
            "--discover-new cannot be combined with explicit add options",
            file=sys.stderr,
        )
        return 2
    if discovery_requested and any(
        (
            args.scientific_name,
            args.refresh,
            args.stage_only,
            args.import_staged_partials,
            args.backfill_staged_ranges,
        )
    ):
        print(
            "species discovery cannot be combined with enrichment/import modes",
            file=sys.stderr,
        )
        return 2
    settings = get_settings()
    client = WikipediaClient(
        settings.WIKIPEDIA_USER_AGENT,
        delay=args.delay,
        jitter=args.jitter,
    )
    counters = {
        "fetched": 0,
        "imported": 0,
        "partially_imported": 0,
        "ranges_backfilled": 0,
        "pending": 0,
        "rejected": 0,
        "missing": 0,
        "errors": 0,
        "discovered": 0,
        "created": 0,
        "existing": 0,
        "would_create": 0,
        "images_downloaded": 0,
        "images_missing": 0,
        "image_errors": 0,
        "images_rejected_quality": 0,
        "image_duplicates": 0,
        "wikidata_enriched": 0,
        "gbif_occurrence_enriched": 0,
        "supplemental_errors": 0,
        "supplemental_skipped": 0,
    }
    db = SessionLocal()
    gbif_client: GbifClient | None = None
    wikidata_client: WikidataMetadataClient | None = None

    with engine.connect() as lock_connection:
        acquired = lock_connection.execute(
            text("SELECT GET_LOCK(:name, 0)"), {"name": LOCK_NAME}
        ).scalar()
        if acquired != 1:
            print("another Wikipedia enrichment process is already running", file=sys.stderr)
            client.close()
            db.close()
            return 3
        try:
            if args.refresh:
                gbif_client = GbifClient(settings.WIKIPEDIA_USER_AGENT)
                wikidata_client = WikidataMetadataClient(settings.WIKIPEDIA_USER_AGENT)
            if discovery_requested:
                gbif_client = GbifClient(settings.WIKIPEDIA_USER_AGENT)
                wikidata_client = WikidataMetadataClient(settings.WIKIPEDIA_USER_AGENT)
                try:
                    run_species_discovery(
                        db, client, gbif_client, wikidata_client, args, counters
                    )
                except WikipediaUnavailable as exc:
                    db.rollback()
                    print(f"Wikipedia unavailable: {exc}", file=sys.stderr)
                    return 2
                except (httpx.HTTPError, OSError, ValueError) as exc:
                    db.rollback()
                    counters["errors"] += 1
                    print(f"species discovery failed: {exc}", file=sys.stderr)
                print(
                    "summary "
                    + " ".join(f"{key}={value}" for key, value in counters.items())
                )
                return 1 if counters["errors"] else 0

            if args.import_staged_partials:
                partial_statement = (
                    select(SpeciesEnrichmentStaging, Species)
                    .join(Species, Species.id == SpeciesEnrichmentStaging.species_id)
                    .where(SpeciesEnrichmentStaging.status == "pending")
                    .order_by(SpeciesEnrichmentStaging.scientific_name)
                )
                if args.scientific_name:
                    partial_statement = partial_statement.where(
                        SpeciesEnrichmentStaging.scientific_name
                        == args.scientific_name
                    )
                if args.limit:
                    partial_statement = partial_statement.limit(args.limit)
                partial_rows = list(db.execute(partial_statement))
                for index, (staging, species) in enumerate(partial_rows, start=1):
                    summary = (staging.payload or {}).get("summary")
                    if not can_partially_import(
                        staging.validation_score,
                        staging.validation_issues,
                        summary,
                        min_score=args.min_score,
                    ):
                        print(
                            f"[{index}/{len(partial_rows)}] held "
                            f"{species.scientific_name} issues="
                            f"{staging.validation_issues}",
                            flush=True,
                        )
                        continue
                    if not args.dry_run:
                        page = page_from_staging(staging)
                        enrich_species_metadata(
                            species,
                            page,
                            (staging.payload or {}).get("summary_zh"),
                        )
                        staging.status = "partially_imported"
                        staging.reviewed_at = utc_now_naive()
                        staging.imported_at = utc_now_naive()
                        db.commit()
                    counters["partially_imported"] += 1
                    print(
                        f"[{index}/{len(partial_rows)}] partially_imported "
                        f"{species.scientific_name}",
                        flush=True,
                    )
                print(
                    "summary "
                    + " ".join(f"{key}={value}" for key, value in counters.items())
                )
                return 0

            if args.backfill_staged_ranges:
                range_statement = (
                    select(SpeciesEnrichmentStaging, Species)
                    .join(Species, Species.id == SpeciesEnrichmentStaging.species_id)
                    .where(
                        SpeciesEnrichmentStaging.status.in_(
                            ("imported", "partially_imported")
                        ),
                        Species.geographic_range.is_(None),
                    )
                    .order_by(SpeciesEnrichmentStaging.scientific_name)
                )
                if args.scientific_name:
                    range_statement = range_statement.where(
                        SpeciesEnrichmentStaging.scientific_name
                        == args.scientific_name
                    )
                range_rows = list(db.execute(range_statement))
                imported_candidates = 0
                for staging, species in range_rows:
                    range_text = extract_intro_range(
                        (staging.payload or {}).get("summary")
                    )
                    if not range_text:
                        continue
                    imported_candidates += 1
                    if args.limit and imported_candidates > args.limit:
                        break
                    if not args.dry_run:
                        species.geographic_range = range_text
                        species.updated_at = utc_now_naive()
                        db.commit()
                    counters["ranges_backfilled"] += 1
                    print(
                        f"range_backfilled {species.scientific_name}: {range_text}",
                        flush=True,
                    )
                print(
                    "summary "
                    + " ".join(f"{key}={value}" for key, value in counters.items())
                )
                return 0

            statement = select(Species)
            if args.scientific_name:
                statement = statement.where(
                    Species.scientific_name == args.scientific_name
                )
            if not args.refresh:
                statement = statement.where(Species.wikipedia_revision_id.is_(None))
                already_staged = select(SpeciesEnrichmentStaging.id).where(
                    SpeciesEnrichmentStaging.species_id == Species.id
                )
                statement = statement.where(~already_staged.exists())
                statement = statement.order_by(Species.scientific_name)
            else:
                statement = statement.order_by(
                    Species.updated_at.is_not(None),
                    Species.updated_at,
                    Species.scientific_name,
                )
            if args.limit:
                statement = statement.limit(args.limit)
            species_rows = list(db.scalars(statement))

            for index, species in enumerate(species_rows, start=1):
                try:
                    owns_lock = lock_connection.execute(
                        text("SELECT IS_USED_LOCK(:name) = CONNECTION_ID()"),
                        {"name": LOCK_NAME},
                    ).scalar()
                    if owns_lock != 1:
                        raise EnrichmentLockLost(
                            "database advisory lock was lost; stopping before the next fetch"
                        )
                    result = client.fetch(species.scientific_name)
                    if result is None:
                        if not args.dry_run:
                            stage_missing_result(db, species)
                        counters["missing"] += 1
                        print(
                            f"[{index}/{len(species_rows)}] missing "
                            f"{species.scientific_name}",
                            flush=True,
                        )
                        continue
                    page, zh_summary = result
                    counters["fetched"] += 1
                    validation = validate_page(
                        species.scientific_name,
                        page,
                        zh_summary,
                        min_score=args.min_score,
                    )

                    if args.dry_run:
                        status = "approved" if validation.approved else "held"
                        print(
                            f"[{index}/{len(species_rows)}] {status} "
                            f"{species.scientific_name} -> {page.title} "
                            f"score={validation.score} issues={validation.issues}",
                            flush=True,
                        )
                        continue

                    staging = stage_result(
                        db, species, page, zh_summary, validation
                    )
                    if validation.approved and not args.stage_only:
                        enrich_species(
                            species,
                            page,
                            zh_summary,
                            args.overwrite_habitat,
                            args.overwrite_description,
                        )
                        if gbif_client is not None and wikidata_client is not None:
                            taxon = gbif_client.match(species.scientific_name)
                            if taxon is None:
                                counters["supplemental_skipped"] += 1
                            else:
                                merge_supplemental_metadata(
                                    species,
                                    fetch_supplemental_metadata(
                                        taxon,
                                        page,
                                        gbif_client,
                                        wikidata_client,
                                        counters,
                                    ),
                                )
                        staging.status = "imported"
                        staging.imported_at = utc_now_naive()
                        db.commit()
                        counters["imported"] += 1
                    elif staging.status == "rejected":
                        counters["rejected"] += 1
                    else:
                        counters["pending"] += 1
                    print(
                        f"[{index}/{len(species_rows)}] {staging.status} "
                        f"{species.scientific_name} -> {page.title} "
                        f"score={validation.score} issues={validation.issues}",
                        flush=True,
                    )
                except WikipediaUnavailable as exc:
                    db.rollback()
                    print(f"Wikipedia unavailable: {exc}", file=sys.stderr)
                    return 2
                except EnrichmentLockLost as exc:
                    db.rollback()
                    print(str(exc), file=sys.stderr)
                    return 4
                except Exception as exc:
                    db.rollback()
                    counters["errors"] += 1
                    print(
                        f"failed {species.scientific_name}: {exc}",
                        file=sys.stderr,
                        flush=True,
                    )
                    if counters["errors"] >= args.max_errors:
                        break
        finally:
            try:
                if not lock_connection.invalidated:
                    lock_connection.execute(
                        text("SELECT RELEASE_LOCK(:name)"), {"name": LOCK_NAME}
                    )
            except SQLAlchemyError as exc:
                print(f"warning: could not release advisory lock: {exc}", file=sys.stderr)
            client.close()
            if gbif_client is not None:
                gbif_client.close()
            if wikidata_client is not None:
                wikidata_client.close()
            db.close()

    print(
        "summary " + " ".join(f"{key}={value}" for key, value in counters.items())
    )
    return 1 if counters["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
