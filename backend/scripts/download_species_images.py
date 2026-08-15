from __future__ import annotations

import argparse
import sys
from pathlib import Path

import httpx
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.database import SessionLocal, engine
from app.models.species import Species
from scripts.enrich_species_from_wikipedia import (
    BhlClient,
    EolClient,
    GbifClient,
    InaturalistClient,
    InaturalistObservationClient,
    OpenverseClient,
    RESOURCE_PIC_ROOT,
    WikimediaDepictsClient,
    download_species_images,
    normalized_name,
)


LOCK_NAME = "earth_atlas:species_image_download"
MIN_IMAGES_PER_SPECIES = 30


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Download at least 30 subject-focused images using curated sources "
            "first and broad open-license sources only as fallback"
        )
    )
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument(
        "--images-per-species",
        type=int,
        default=MIN_IMAGES_PER_SPECIES,
        help=(
            f"Validated images required per species (minimum and default: "
            f"{MIN_IMAGES_PER_SPECIES})"
        ),
    )
    parser.add_argument("--scientific-name", action="append", default=[])
    parser.add_argument(
        "--source",
        action="append",
        choices=(
            "inat",
            "commons",
            "inat-observations",
            "openverse",
            "eol",
            "gbif",
            "bhl",
        ),
        default=[],
        help=(
            "Image source to use; repeatable (default: all seven configured "
            "curated and fallback sources)"
        ),
    )
    parser.add_argument(
        "--include-existing",
        action="store_true",
        help="Also reprocess species that already meet the requested image count",
    )
    parser.add_argument(
        "--no-db-update",
        action="store_true",
        help="Download files and metadata without changing species.image_urls",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=RESOURCE_PIC_ROOT
    )
    parser.add_argument("--max-errors", type=int, default=10)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.limit <= 0 or args.max_errors <= 0:
        print("limits must be positive", file=sys.stderr)
        return 2
    if args.images_per_species < MIN_IMAGES_PER_SPECIES:
        print(
            f"--images-per-species must be at least {MIN_IMAGES_PER_SPECIES}",
            file=sys.stderr,
        )
        return 2

    counters = {
        "attempted": 0,
        "matched": 0,
        "updated": 0,
        "images_downloaded": 0,
        "images_missing": 0,
        "images_incomplete": 0,
        "image_errors": 0,
        "candidates_evaluated": 0,
        "images_rejected_quality": 0,
        "image_duplicates": 0,
        "images_not_selected": 0,
        "source_errors": 0,
        "sources_enabled": 0,
        "sources_disabled": 0,
        "gbif_candidates": 0,
        "inat_candidates": 0,
        "inat_observation_candidates": 0,
        "commons_candidates": 0,
        "openverse_candidates": 0,
        "eol_candidates": 0,
        "bhl_candidates": 0,
        "primary_candidates": 0,
        "fallback_candidates": 0,
        "primary_selected": 0,
        "fallback_selected": 0,
        "fallback_species": 0,
        "unmatched": 0,
        "skipped_existing": 0,
        "errors": 0,
    }
    settings = get_settings()
    gbif_client = GbifClient(settings.WIKIPEDIA_USER_AGENT)
    selected_sources = set(
        args.source
        or (
            "inat",
            "commons",
            "inat-observations",
            "openverse",
            "eol",
            "gbif",
            "bhl",
        )
    )
    image_clients = []
    clients_to_close = [gbif_client]
    if "inat" in selected_sources:
        inat_client = InaturalistClient(settings.WIKIPEDIA_USER_AGENT)
        image_clients.append(inat_client)
        clients_to_close.append(inat_client)
    if "commons" in selected_sources:
        commons_client = WikimediaDepictsClient(settings.WIKIPEDIA_USER_AGENT)
        image_clients.append(commons_client)
        clients_to_close.append(commons_client)
    if "inat-observations" in selected_sources:
        inat_observation_client = InaturalistObservationClient(
            settings.WIKIPEDIA_USER_AGENT
        )
        image_clients.append(inat_observation_client)
        clients_to_close.append(inat_observation_client)
    if "openverse" in selected_sources:
        openverse_client = OpenverseClient(settings.WIKIPEDIA_USER_AGENT)
        image_clients.append(openverse_client)
        clients_to_close.append(openverse_client)
    if "eol" in selected_sources:
        eol_client = EolClient(settings.WIKIPEDIA_USER_AGENT)
        image_clients.append(eol_client)
        clients_to_close.append(eol_client)
    if "gbif" in selected_sources:
        image_clients.append(gbif_client)
    bhl_api_key = str(getattr(settings, "BHL_API_KEY", "") or "").strip()
    if "bhl" in selected_sources and bhl_api_key:
        bhl_client = BhlClient(bhl_api_key, settings.WIKIPEDIA_USER_AGENT)
        image_clients.append(bhl_client)
        clients_to_close.append(bhl_client)
    elif "bhl" in selected_sources:
        counters["sources_disabled"] += 1
        print(
            "image_source_disabled source=Biodiversity Heritage Library "
            "reason=BHL_API_KEY_not_configured",
            file=sys.stderr,
            flush=True,
        )
    counters["sources_enabled"] = len(image_clients)
    if counters["sources_disabled"]:
        print("summary " + " ".join(f"{key}={value}" for key, value in counters.items()))
        for image_client in clients_to_close:
            image_client.close()
        return 4
    db = SessionLocal()

    with engine.connect() as lock_connection:
        acquired = lock_connection.execute(
            text("SELECT GET_LOCK(:name, 0)"), {"name": LOCK_NAME}
        ).scalar()
        if acquired != 1:
            print("another species image download is already running", file=sys.stderr)
            for image_client in clients_to_close:
                image_client.close()
            db.close()
            return 3
        try:
            statement = select(Species).order_by(Species.scientific_name)
            if args.scientific_name:
                statement = statement.where(
                    Species.scientific_name.in_(args.scientific_name)
                )
            rows = list(db.scalars(statement))
            selected: list[Species] = []
            for species in rows:
                explicit = bool(args.scientific_name)
                existing_urls = (
                    list(species.image_urls)
                    if isinstance(species.image_urls, list)
                    else ([species.image_urls] if species.image_urls else [])
                )
                if (
                    len(existing_urls) >= args.images_per_species
                    and not args.include_existing
                    and not explicit
                ):
                    counters["skipped_existing"] += 1
                    continue
                selected.append(species)
                if len(selected) >= args.limit:
                    break
            db.close()

            def keep_lock_alive() -> None:
                lock_connection.execute(text("SELECT 1"))

            for index, species in enumerate(selected, start=1):
                counters["attempted"] += 1
                try:
                    taxon = gbif_client.match(species.scientific_name)
                    if (
                        taxon is None
                        or normalized_name(taxon.scientific_name)
                        != normalized_name(species.scientific_name)
                    ):
                        counters["unmatched"] += 1
                        print(
                            f"[{index}/{len(selected)}] unmatched "
                            f"{species.scientific_name}",
                            flush=True,
                        )
                        continue
                    counters["matched"] += 1
                    image_result = download_species_images(
                        image_clients,
                        taxon,
                        args.output_dir,
                        args.images_per_species,
                        progress_callback=keep_lock_alive,
                    )
                    counters["images_downloaded"] += image_result.downloaded
                    counters["image_errors"] += image_result.errors
                    counters["candidates_evaluated"] += image_result.evaluated
                    counters["images_rejected_quality"] += (
                        image_result.rejected_quality
                    )
                    counters["image_duplicates"] += image_result.duplicates
                    counters["images_not_selected"] += image_result.not_selected
                    counters["source_errors"] += image_result.source_errors
                    counters["primary_candidates"] += image_result.primary_candidates
                    counters["fallback_candidates"] += image_result.fallback_candidates
                    counters["primary_selected"] += image_result.primary_selected
                    counters["fallback_selected"] += image_result.fallback_selected
                    counters["fallback_species"] += int(image_result.fallback_used)
                    counters["gbif_candidates"] += image_result.source_candidates.get(
                        "GbifClient", 0
                    ) + image_result.source_candidates.get(
                        "GBIF occurrence media", 0
                    )
                    counters["eol_candidates"] += image_result.source_candidates.get(
                        "Encyclopedia of Life", 0
                    )
                    counters["inat_candidates"] += image_result.source_candidates.get(
                        "iNaturalist curated taxon photos", 0
                    )
                    counters["inat_observation_candidates"] += (
                        image_result.source_candidates.get(
                            "iNaturalist research-grade observations", 0
                        )
                    )
                    counters["commons_candidates"] += image_result.source_candidates.get(
                        "Wikimedia Commons exact depicts", 0
                    )
                    counters["openverse_candidates"] += (
                        image_result.source_candidates.get(
                            "Openverse exact scientific-name media", 0
                        )
                    )
                    counters["bhl_candidates"] += image_result.source_candidates.get(
                        "Biodiversity Heritage Library", 0
                    )
                    if not image_result.urls:
                        counters["images_missing"] += 1
                        counters["images_incomplete"] += 1
                        print(
                            f"[{index}/{len(selected)}] no_licensed_image "
                            f"{species.scientific_name} gbif_key={taxon.gbif_key}",
                            flush=True,
                        )
                        continue
                    if len(image_result.urls) < args.images_per_species:
                        counters["images_incomplete"] += 1
                        print(
                            f"[{index}/{len(selected)}] incomplete "
                            f"{species.scientific_name} gbif_key={taxon.gbif_key} "
                            f"accepted={len(image_result.urls)} "
                            f"required={args.images_per_species} db_updated=False",
                            flush=True,
                        )
                        continue
                    if not args.no_db_update:
                        with SessionLocal() as write_db:
                            current_species = write_db.get(Species, species.id)
                            if current_species is None:
                                raise RuntimeError(
                                    f"species disappeared during image collection: {species.id}"
                                )
                            existing = list(current_species.image_urls or [])
                            current_species.image_urls = list(
                                dict.fromkeys(existing + image_result.urls)
                            )
                            write_db.commit()
                        counters["updated"] += 1
                    print(
                        f"[{index}/{len(selected)}] downloaded "
                        f"{species.scientific_name} gbif_key={taxon.gbif_key} "
                        f"files={len(image_result.urls)} "
                        f"db_updated={not args.no_db_update}",
                        flush=True,
                    )
                except httpx.HTTPError as exc:
                    counters["errors"] += 1
                    print(
                        f"failed {species.scientific_name}: {exc}",
                        file=sys.stderr,
                        flush=True,
                    )
                    if counters["errors"] >= args.max_errors:
                        break
                except Exception as exc:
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
                print(
                    f"warning: could not release image download lock: {exc}",
                    file=sys.stderr,
                )
            for image_client in clients_to_close:
                image_client.close()
            db.close()

    print("summary " + " ".join(f"{key}={value}" for key, value in counters.items()))
    return 1 if any(
        counters[key]
        for key in ("errors", "images_incomplete", "source_errors", "sources_disabled")
    ) else 0


if __name__ == "__main__":
    raise SystemExit(main())
