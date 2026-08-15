import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from app.models.species import Species
from scripts.enrich_species_from_wikipedia import (
    HABITAT_TERMS,
    RANGE_TERMS,
    MIN_REQUEST_DELAY_SECONDS,
    BhlClient,
    EolClient,
    GbifClient,
    InaturalistClient,
    InaturalistObservationClient,
    OpenverseClient,
    SupplementalSpeciesMetadata,
    TaxonCandidate,
    SpeciesImageCandidate,
    WikimediaDepictsClient,
    WikipediaClient,
    WikidataMetadataClient,
    WikipediaPage,
    build_new_species,
    allowed_image_license,
    assess_image_quality,
    can_partially_import,
    category_for_taxon,
    compact_text,
    conservation_status_from_label,
    enrich_species_metadata,
    extract_diet,
    extract_intro_range,
    extract_lifespan,
    habitat_sections,
    download_species_images,
    image_extension,
    inaturalist_image_license,
    merge_supplemental_metadata,
    normalized_image_license,
    occurrence_matches_taxon,
    relevant_sections,
    split_sections,
    taxon_from_gbif_payload,
    validate_page,
)


SAMPLE = """Lead paragraph about the species.

== Description ==
Physical description.

== Distribution and habitat ==
It occurs around saline lagoons and shallow coastal wetlands.

=== Range ===
It is distributed across Africa, southern Europe, and Asia.

== Diet ==
It filters small organisms from water.
"""


class WikipediaExtractionTests(unittest.TestCase):
    def test_extracts_richer_wikipedia_ecology_fields(self) -> None:
        extract = """Example species introduction.

== Diet and feeding ==
It is an omnivorous species that feeds on fruit and insects.

== Behaviour and ecology ==
It is active at night and lives in small family groups.

== Longevity ==
Adults can live up to 18 years in the wild.
"""
        _, sections = split_sections(extract)

        self.assertEqual(extract_diet(sections), "omnivore")
        self.assertEqual(extract_lifespan(extract), "18 years")

    def test_merges_only_verified_missing_supplemental_fields(self) -> None:
        species = Species(
            scientific_name="Panthera leo",
            common_name="Panthera leo",
            conservation_status="DD",
            habitat_details={"source": "Wikipedia"},
        )
        metadata = SupplementalSpeciesMetadata(
            common_name="lion",
            common_name_zh="狮",
            conservation_status="VU",
            diet="carnivore",
            latitude=-2.3,
            longitude=34.8,
            sources={"wikidata": {"entity_id": "Q140"}},
        )

        merge_supplemental_metadata(species, metadata)

        self.assertEqual(species.common_name, "lion")
        self.assertEqual(species.common_name_zh, "狮")
        self.assertEqual(species.conservation_status, "VU")
        self.assertEqual(species.diet, "carnivore")
        self.assertEqual(species.latitude, -2.3)
        self.assertEqual(
            species.habitat_details["supplemental_sources"]["wikidata"]["entity_id"],
            "Q140",
        )

    def test_maps_wikidata_iucn_labels_without_model_inference(self) -> None:
        self.assertEqual(conservation_status_from_label("least concern"), "LC")
        self.assertEqual(
            conservation_status_from_label("critically endangered species"), "CR"
        )
        self.assertEqual(conservation_status_from_label("extinct in the wild"), "EW")
        self.assertIsNone(conservation_status_from_label("not evaluated"))

    def test_reads_wikidata_only_for_exact_taxon_linked_to_page(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=5219404,
            scientific_name="Panthera leo",
            kingdom="Animalia",
        )
        page = WikipediaPage(
            page_id=1,
            title="Lion",
            url="https://en.wikipedia.org/wiki/Lion",
            revision_id=2,
            revision_timestamp=None,
            extract="Panthera leo is the lion.",
            zh_title="狮",
        )
        client = WikidataMetadataClient("EarthAtlas tests")

        def entity_claim(entity_id):
            return {
                "mainsnak": {
                    "datavalue": {
                        "value": {"id": entity_id, "entity-type": "item"}
                    }
                }
            }

        def fake_get(params):
            if params.get("titles") == "Lion":
                return {
                    "entities": {
                        "Q140": {
                            "labels": {
                                "en": {"value": "lion"},
                                "zh-hans": {"value": "狮"},
                            },
                            "claims": {
                                "P225": [
                                    {"mainsnak": {"datavalue": {"value": "Panthera leo"}}}
                                ],
                                "P141": [entity_claim("Q5001")],
                                "P1034": [entity_claim("Q5002")],
                                "P2974": [entity_claim("Q5003")],
                                "P183": [entity_claim("Q5004")],
                                "P2250": [
                                    {
                                        "mainsnak": {
                                            "datavalue": {
                                                "value": {
                                                    "amount": "+14",
                                                    "unit": "http://www.wikidata.org/entity/Q577",
                                                }
                                            }
                                        }
                                    }
                                ],
                            },
                        }
                    }
                }
            return {
                "entities": {
                    "Q5001": {"labels": {"en": {"value": "vulnerable species"}}},
                    "Q5002": {"labels": {"en": {"value": "ungulates"}}},
                    "Q5003": {"labels": {"en": {"value": "savanna"}}},
                    "Q5004": {"labels": {"en": {"value": "Africa"}}},
                }
            }

        client._get = fake_get
        try:
            metadata = client.metadata_for_page(taxon, page)
        finally:
            client.close()

        self.assertEqual(metadata.common_name, "lion")
        self.assertEqual(metadata.common_name_zh, "狮")
        self.assertEqual(metadata.conservation_status, "VU")
        self.assertEqual(metadata.diet, "ungulates")
        self.assertIn("savanna", metadata.habitat)
        self.assertIn("Africa", metadata.geographic_range)
        self.assertEqual(metadata.lifespan, "14 years")

    def test_gbif_species_facet_uses_effective_paging_parameters(self) -> None:
        client = GbifClient("EarthAtlas tests")
        captured = {}

        def fake_get(path, params):
            captured["path"] = path
            captured["params"] = params
            return {"facets": [{"counts": [{"name": "123"}, {"name": "456"}]}]}

        client._get = fake_get
        try:
            keys = client.popular_species_keys(1, 40, 120)
        finally:
            client.close()

        self.assertEqual(keys, [123, 456])
        self.assertEqual(captured["path"], "/occurrence/search")
        self.assertEqual(captured["params"]["facetLimit"], "120")
        self.assertEqual(captured["params"]["facetOffset"], "40")
        self.assertEqual(captured["params"]["taxonKey"], "1")
        self.assertEqual(captured["params"]["occurrenceStatus"], "PRESENT")
        self.assertNotIn("facet_limit", captured["params"])

    def test_downloads_exact_gbif_image_with_sidecar_metadata(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=9761484,
            scientific_name="Anas platyrhynchos",
            kingdom="Animalia",
        )
        candidate = SpeciesImageCandidate(
            occurrence_key=12345,
            identifier="https://images.example.test/mallard.png",
            source_url="https://example.test/occurrence/12345",
            license="CC BY 4.0",
            license_url="https://creativecommons.org/licenses/by/4.0/",
            creator="Example observer",
            title="Mallard",
        )

        class FakeGbifClient:
            def image_candidates(self, target, limit=40):
                self.assert_taxon = target
                return [candidate]

            def download_image(self, url):
                self.assert_url = url
                image = Image.effect_noise((1200, 900), 100).convert("RGB")
                output = BytesIO()
                image.save(output, format="JPEG", quality=90)
                return output.getvalue(), "image/jpeg"

        client = FakeGbifClient()
        with TemporaryDirectory() as temporary:
            result = download_species_images(
                client, taxon, Path(temporary), 1
            )
            folder = Path(temporary) / "anas_platyrhynchos_9761484"
            metadata = folder / "metadata.json"

            self.assertEqual(result.downloaded, 1)
            self.assertEqual(result.errors, 0)
            self.assertEqual(len(result.urls), 1)
            self.assertTrue(result.urls[0].startswith("/resource_pic/"))
            self.assertTrue(metadata.is_file())
            self.assertEqual(client.assert_taxon, taxon)
            self.assertEqual(client.assert_url, candidate.identifier)

    def test_rejects_low_resolution_species_image(self) -> None:
        output = BytesIO()
        Image.effect_noise((320, 240), 100).save(output, format="PNG")

        quality = assess_image_quality(output.getvalue())

        self.assertFalse(quality.accepted)
        self.assertEqual(quality.reason, "low_resolution")

    def test_filters_perceptually_duplicate_species_images(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=9761484,
            scientific_name="Anas platyrhynchos",
            kingdom="Animalia",
        )
        candidates = [
            SpeciesImageCandidate(
                occurrence_key=key,
                identifier=f"https://images.example.test/{key}.jpg",
                source_url=None,
                license="CC0 1.0",
                license_url="https://creativecommons.org/publicdomain/zero/1.0/",
                creator="Observer",
                title="Mallard",
            )
            for key in (1, 2)
        ]
        image = Image.effect_noise((1200, 900), 100).convert("RGB")
        output = BytesIO()
        image.save(output, format="JPEG", quality=90)
        data = output.getvalue()

        class FakeGbifClient:
            def image_candidates(self, target, limit=40):
                return candidates

            def download_image(self, url):
                return data, "image/jpeg"

        with TemporaryDirectory() as temporary:
            result = download_species_images(
                FakeGbifClient(), taxon, Path(temporary), 2
            )

        self.assertEqual(result.downloaded, 1)
        self.assertEqual(result.duplicates, 1)
        self.assertEqual(len(result.urls), 1)

    def test_gbif_image_requires_exact_taxon_and_supported_license(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=9761484,
            scientific_name="Anas platyrhynchos",
            kingdom="Animalia",
        )
        occurrence = {
            "speciesKey": 9761484,
            "species": "Anas platyrhynchos",
            "issues": [],
        }

        self.assertTrue(occurrence_matches_taxon(occurrence, taxon))
        self.assertFalse(
            occurrence_matches_taxon({**occurrence, "speciesKey": 123}, taxon)
        )
        self.assertFalse(
            occurrence_matches_taxon(
                {**occurrence, "issues": ["TAXON_MATCH_FUZZY"]}, taxon
            )
        )
        self.assertEqual(
            normalized_image_license(
                "http://creativecommons.org/licenses/by/4.0/legalcode"
            ),
            ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"),
        )
        self.assertIsNone(
            normalized_image_license(
                "https://creativecommons.org/licenses/by-nc/4.0/"
            )
        )
        self.assertEqual(image_extension(b"\xff\xd8\xffdata", "image/jpeg"), ".jpg")
        self.assertIsNone(
            allowed_image_license("https://creativecommons.org/licenses/by-sa/4.0/")
        )

    def test_eol_images_require_exact_page_and_open_license(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=5219404,
            scientific_name="Panthera leo",
            kingdom="Animalia",
        )
        client = EolClient("EarthAtlas tests")

        def fake_get(path, params):
            if "search" in path:
                return {
                    "results": [
                        {"id": 1, "title": "Panthera leo persica"},
                        {"id": 2, "title": "Panthera leo"},
                    ]
                }
            return {
                "taxonConcept": {
                    "scientificName": "Panthera leo (Linnaeus, 1758)",
                    "dataObjects": [
                        {
                            "identifier": "eol-open",
                            "dataType": "http://purl.org/dc/dcmitype/StillImage",
                            "mediaURL": "https://provider.example.test/lion-original.jpg",
                            "eolMediaURL": "https://content.eol.org/lion.jpg",
                            "source": "https://eol.org/media/eol-open",
                            "license": "http://creativecommons.org/licenses/by/3.0/",
                            "rightsHolder": "Photographer",
                            "title": "Lion",
                        },
                        {
                            "identifier": "eol-nc",
                            "dataType": "http://purl.org/dc/dcmitype/StillImage",
                            "eolMediaURL": "https://content.eol.org/lion-nc.jpg",
                            "license": "http://creativecommons.org/licenses/by-nc/4.0/",
                        },
                    ],
                }
            }

        client._get = fake_get
        try:
            candidates = client.image_candidates(taxon, limit=5)
        finally:
            client.close()

        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].source, "Encyclopedia of Life")
        self.assertEqual(candidates[0].license, "CC BY 3.0")
        self.assertEqual(
            candidates[0].identifier,
            "https://provider.example.test/lion-original.jpg",
        )

    def test_inaturalist_uses_only_exact_curated_open_license_photos(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=5219404,
            scientific_name="Panthera leo",
            kingdom="Animalia",
        )
        client = InaturalistClient("EarthAtlas tests")

        def fake_get(path, params=None):
            if path == "/taxa":
                return {
                    "results": [
                        {"id": 1, "name": "Panthera leo persica"},
                        {"id": 2, "name": "Panthera leo"},
                    ]
                }
            return {
                "results": [
                    {
                        "id": 2,
                        "name": "Panthera leo",
                        "taxon_photos": [
                            {
                                "photo": {
                                    "id": 20,
                                    "license_code": "cc-by",
                                    "large_url": "https://images.example.test/lion.jpg",
                                    "native_page_url": "https://www.inaturalist.org/photos/20",
                                    "attribution_name": "Photographer",
                                    "original_dimensions": {
                                        "width": 1600,
                                        "height": 1200,
                                    },
                                }
                            },
                            {
                                "photo": {
                                    "id": 21,
                                    "license_code": "cc-by-nc",
                                    "large_url": "https://images.example.test/lion-nc.jpg",
                                    "original_dimensions": {
                                        "width": 1600,
                                        "height": 1200,
                                    },
                                }
                            },
                        ],
                    }
                ]
            }

        client._get = fake_get
        try:
            candidates = client.image_candidates(taxon, limit=10)
        finally:
            client.close()

        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].source, "iNaturalist curated taxon photos")
        self.assertEqual(candidates[0].license, "CC BY 4.0")
        self.assertIsNone(inaturalist_image_license("cc-by-nc"))

    def test_inaturalist_observations_require_research_grade_exact_taxon_and_open_license(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=2433399,
            scientific_name="Ailuropoda melanoleuca",
            kingdom="Animalia",
        )
        client = InaturalistObservationClient("EarthAtlas tests")

        def fake_get(path, params=None):
            if path == "/taxa":
                return {"results": [{"id": 41659, "name": taxon.scientific_name}]}
            self.assertEqual(params["quality_grade"], "research")
            self.assertEqual(params["photo_license"], "cc0,cc-by")
            return {
                "results": [
                    {
                        "id": 88,
                        "uri": "https://www.inaturalist.org/observations/88",
                        "taxon": {"name": "Ailuropoda melanoleuca qinlingensis"},
                        "user": {"name": "Observer"},
                        "photos": [
                            {
                                "id": 9,
                                "license_code": "cc0",
                                "url": "https://images.example.test/square.jpg",
                                "original_dimensions": {"width": 1800, "height": 1200},
                            },
                            {
                                "id": 10,
                                "license_code": "cc-by-nc",
                                "large_url": "https://images.example.test/panda-nc.jpg",
                            },
                        ],
                    }
                ]
            }

        client._get = fake_get
        try:
            candidates = client.image_candidates(taxon, limit=20)
        finally:
            client.close()

        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].source, client.source_name)
        self.assertEqual(candidates[0].license, "CC0 1.0")
        self.assertEqual(
            candidates[0].identifier, "https://images.example.test/large.jpg"
        )

    def test_openverse_requires_scientific_name_and_supported_license(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=2433399,
            scientific_name="Ailuropoda melanoleuca",
            kingdom="Animalia",
        )
        client = OpenverseClient("EarthAtlas tests")

        def fake_get(params):
            self.assertEqual(params["license"], "cc0,by,pdm")
            return {
                "page_count": 1,
                "results": [
                    {
                        "id": "open",
                        "title": "Ailuropoda melanoleuca qinlingensis",
                        "url": "https://images.example.test/panda.jpg",
                        "foreign_landing_url": "https://example.test/panda",
                        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
                        "creator": "Photographer",
                        "provider": "inaturalist",
                        "width": 2048,
                        "height": 1365,
                        "mature": False,
                    },
                    {
                        "id": "wrong-name",
                        "title": "Ursus arctos",
                        "url": "https://images.example.test/bear.jpg",
                        "license_url": "https://creativecommons.org/licenses/by/4.0/",
                        "width": 2048,
                        "height": 1365,
                    },
                ],
            }

        client._get = fake_get
        try:
            candidates = client.image_candidates(taxon, limit=20)
        finally:
            client.close()

        self.assertEqual(len(candidates), 1)
        self.assertIn("inaturalist", candidates[0].source)
        self.assertEqual(candidates[0].license, "CC0 1.0")

    def test_commons_requires_exact_wikidata_taxon_depicts_statement(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=5219404,
            scientific_name="Panthera leo",
            kingdom="Animalia",
        )
        client = WikimediaDepictsClient("EarthAtlas tests")
        observed_search = None

        def fake_get(url, params):
            nonlocal observed_search
            if params["action"] == "wbsearchentities":
                return {"search": [{"id": "Q140"}, {"id": "Q999"}]}
            if params["action"] == "wbgetentities":
                return {
                    "entities": {
                        "Q140": {
                            "claims": {
                                "P225": [
                                    {
                                        "mainsnak": {
                                            "datavalue": {"value": "Panthera leo"}
                                        }
                                    }
                                ]
                            }
                        },
                        "Q999": {"claims": {}},
                    }
                }
            observed_search = params["gsrsearch"]
            return {
                "query": {
                    "pages": [
                        {
                            "pageid": 12,
                            "title": "File:Lion portrait.jpg",
                            "canonicalurl": "https://commons.wikimedia.org/wiki/File:Lion_portrait.jpg",
                            "imageinfo": [
                                {
                                    "mime": "image/jpeg",
                                    "width": 2000,
                                    "height": 1600,
                                    "thumburl": "https://upload.wikimedia.org/lion.jpg",
                                    "extmetadata": {
                                        "LicenseUrl": {
                                            "value": "https://creativecommons.org/licenses/by/4.0/"
                                        },
                                        "Artist": {"value": "Example artist"},
                                    },
                                }
                            ],
                        }
                    ]
                }
            }

        client._get = fake_get
        try:
            candidates = client.image_candidates(taxon, limit=10)
        finally:
            client.close()

        self.assertEqual(observed_search, "haswbstatement:P180=Q140")
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].source, "Wikimedia Commons exact depicts")

    def test_fallback_sources_are_skipped_when_primary_reaches_target(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=5219404,
            scientific_name="Panthera leo",
            kingdom="Animalia",
        )
        candidate = SpeciesImageCandidate(
            occurrence_key="primary-1",
            identifier="https://images.example.test/lion.jpg",
            source_url=None,
            license="CC BY 4.0",
            license_url="https://creativecommons.org/licenses/by/4.0/",
            creator="Photographer",
            title="Lion",
            source="Curated test source",
        )
        image = Image.effect_noise((1200, 900), 100).convert("RGB")
        output = BytesIO()
        image.save(output, format="JPEG", quality=90)

        class PrimaryClient:
            source_name = "Curated test source"
            source_tier = "primary"

            def image_candidates(self, target, limit=40):
                return [candidate]

            def download_image(self, url):
                return output.getvalue(), "image/jpeg"

        class FallbackClient:
            source_name = "Fallback test source"
            source_tier = "fallback"
            called = False

            def image_candidates(self, target, limit=40):
                self.called = True
                return []

        fallback = FallbackClient()
        with TemporaryDirectory() as temporary:
            result = download_species_images(
                [PrimaryClient(), fallback], taxon, Path(temporary), 1
            )

        self.assertEqual(result.primary_selected, 1)
        self.assertFalse(result.fallback_used)
        self.assertFalse(fallback.called)

    def test_fallback_sources_run_only_after_primary_is_insufficient(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=5219404,
            scientific_name="Panthera leo",
            kingdom="Animalia",
        )
        fallback_candidate = SpeciesImageCandidate(
            occurrence_key="fallback-1",
            identifier="https://images.example.test/lion-fallback.jpg",
            source_url=None,
            license="CC0 1.0",
            license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            creator="Observer",
            title="Lion",
            source="Fallback test source",
        )
        image = Image.effect_noise((1200, 900), 100).convert("RGB")
        output = BytesIO()
        image.save(output, format="JPEG", quality=90)

        class EmptyPrimaryClient:
            source_name = "Empty primary"
            source_tier = "primary"

            def image_candidates(self, target, limit=40):
                return []

        class FallbackClient:
            source_name = "Fallback test source"
            source_tier = "fallback"
            called = False

            def image_candidates(self, target, limit=40):
                self.called = True
                return [fallback_candidate]

            def download_image(self, url):
                return output.getvalue(), "image/jpeg"

        fallback = FallbackClient()
        with TemporaryDirectory() as temporary:
            result = download_species_images(
                [EmptyPrimaryClient(), fallback], taxon, Path(temporary), 1
            )

        self.assertTrue(result.fallback_used)
        self.assertTrue(fallback.called)
        self.assertEqual(result.fallback_selected, 1)

    def test_bhl_uses_only_public_domain_illustration_pages(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=9206251,
            scientific_name="Helianthus annuus",
            kingdom="Plantae",
        )
        client = BhlClient("test-key", "EarthAtlas tests")

        def fake_get(params):
            if params["op"] == "GetItemMetadata":
                return {
                    "Status": "ok",
                    "Result": [
                        {
                            "CopyrightStatus": "Public domain",
                            "HoldingInstitution": "Example Library",
                        }
                    ],
                }
            return {
                "Status": "ok",
                "Result": [
                    {
                        "NameCanonical": "Helianthus annuus",
                        "Titles": [
                            {
                                "ShortTitle": "Flora",
                                "Items": [
                                    {
                                        "ItemID": 10,
                                        "Pages": [
                                            {
                                                "PageID": 20,
                                                "FullSizeImageUrl": "https://www.biodiversitylibrary.org/pageimage/20",
                                                "PageUrl": "https://www.biodiversitylibrary.org/page/20",
                                                "PageTypes": [
                                                    {"PageTypeName": "Illustration"}
                                                ],
                                            },
                                            {
                                                "PageID": 21,
                                                "FullSizeImageUrl": "https://www.biodiversitylibrary.org/pageimage/21",
                                                "PageTypes": [
                                                    {"PageTypeName": "Text"}
                                                ],
                                            },
                                        ],
                                    }
                                ],
                            }
                        ],
                    }
                ],
            }

        client._get = fake_get
        try:
            candidates = client.image_candidates(taxon, limit=5)
        finally:
            client.close()

        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0].occurrence_key, "20")
        self.assertEqual(candidates[0].license, "Public Domain")
        self.assertEqual(candidates[0].source, "Biodiversity Heritage Library")

    def test_builds_new_species_from_validated_taxonomy_and_page(self) -> None:
        taxon = TaxonCandidate(
            gbif_key=9761484,
            scientific_name="Anas platyrhynchos",
            kingdom="Animalia",
            phylum="Chordata",
            class_name="Aves",
            order_name="Anseriformes",
            family="Anatidae",
            genus="Anas",
        )
        page = WikipediaPage(
            page_id=123,
            title="Mallard",
            url="https://en.wikipedia.org/wiki/Mallard",
            revision_id=456,
            revision_timestamp=None,
            extract=(
                "The mallard (Anas platyrhynchos) is a dabbling duck found "
                "throughout temperate and subtropical regions.\n\n"
                "== Distribution and habitat ==\n"
                "It inhabits wetlands, lakes, rivers, and coastal habitats."
            ),
            zh_title="\u7eff\u5934\u9e2d",
        )

        species = build_new_species(taxon, page, "\u7eff\u5934\u9e2d\u662f\u4e00\u79cd\u5e38\u89c1\u7684\u9e2d\u7c7b\u3002")

        self.assertEqual(species.scientific_name, "Anas platyrhynchos")
        self.assertEqual(species.common_name, "Mallard")
        self.assertEqual(species.common_name_zh, "\u7eff\u5934\u9e2d")
        self.assertEqual(species.kingdom, "Animalia")
        self.assertEqual(species.category, "\u52a8\u7269")
        self.assertEqual(species.conservation_status, "DD")
        self.assertEqual(species.wikipedia_revision_id, 456)
        self.assertIn("wetlands", species.geographic_range)
        self.assertEqual(
            species.habitat_details["taxonomy_source"]["usage_key"], 9761484
        )

    def test_accepts_only_supported_accepted_gbif_species(self) -> None:
        payload = {
            "key": 9761484,
            "canonicalName": "Anas platyrhynchos",
            "rank": "SPECIES",
            "taxonomicStatus": "ACCEPTED",
            "kingdom": "Animalia",
            "phylum": "Chordata",
            "class": "Aves",
            "order": "Anseriformes",
            "family": "Anatidae",
            "genus": "Anas",
        }

        taxon = taxon_from_gbif_payload(payload)

        self.assertIsNotNone(taxon)
        self.assertEqual(taxon.scientific_name, "Anas platyrhynchos")
        self.assertIsNone(
            taxon_from_gbif_payload({**payload, "taxonomicStatus": "SYNONYM"})
        )
        self.assertIsNone(
            taxon_from_gbif_payload({**payload, "kingdom": "Bacteria"})
        )

    def test_maps_supported_taxa_to_ui_categories(self) -> None:
        self.assertEqual(category_for_taxon("Animalia", "Insecta"), "\u6606\u866b")
        self.assertEqual(
            category_for_taxon("Animalia", "Actinopterygii"), "\u9c7c\u7c7b"
        )
        self.assertEqual(category_for_taxon("Plantae", None), "\u690d\u7269")
        self.assertEqual(category_for_taxon("Fungi", None), "\u83cc\u7c7b")

    def test_partial_import_requires_only_nonfatal_missing_content(self) -> None:
        summary = "A" * 120
        self.assertTrue(
            can_partially_import(
                80,
                ["habitat_section_missing", "chinese_summary_missing"],
                summary,
            )
        )
        self.assertFalse(
            can_partially_import(
                85,
                ["habitat_section_missing", "taxon_scope_ambiguous"],
                summary,
            )
        )
        self.assertFalse(
            can_partially_import(85, ["habitat_section_missing"], "Too short")
        )

    def test_partial_metadata_import_preserves_habitat_fields(self) -> None:
        habitat_details = {
            "source": "existing_database",
            "sections": [{"title": "Habitat", "text": "Open ocean"}],
        }
        species = Species(
            scientific_name="Balaenoptera musculus",
            common_name="Blue whale",
            habitat="Open ocean",
            habitat_details=habitat_details,
            geographic_range="All major oceans",
        )
        page = WikipediaPage(
            page_id=123,
            title="Blue whale",
            url="https://en.wikipedia.org/wiki/Blue_whale",
            revision_id=456,
            revision_timestamp=None,
            extract="The blue whale (Balaenoptera musculus) is a baleen whale.",
            zh_title=None,
        )
        enrich_species_metadata(species, page, "蓝鲸是须鲸。")

        self.assertEqual(species.habitat, "Open ocean")
        self.assertEqual(species.habitat_details, habitat_details)
        self.assertEqual(species.geographic_range, "All major oceans")
        self.assertEqual(species.wikipedia_revision_id, 456)

    def test_extracts_explicit_intro_range(self) -> None:
        summary = (
            "The species is native to Europe and western Asia. "
            "It is commonly kept in collections."
        )
        self.assertEqual(
            extract_intro_range(summary),
            "The species is native to Europe and western Asia.",
        )

    def test_does_not_treat_local_abundance_as_full_range(self) -> None:
        self.assertIsNone(
            extract_intro_range("Currently, the greatest populations occur in Canada.")
        )

    def test_does_not_treat_measurement_range_as_distribution(self) -> None:
        self.assertIsNone(
            extract_intro_range("Males range from 19 to 23 mm in body length.")
        )

    def test_extracts_habitat_and_range_sections(self) -> None:
        intro, sections = split_sections(SAMPLE)
        habitat = relevant_sections(sections, HABITAT_TERMS)
        distribution = relevant_sections(sections, RANGE_TERMS)

        self.assertEqual(intro, "Lead paragraph about the species.")
        self.assertEqual([section["title"] for section in habitat], ["Distribution and habitat", "Range"])
        self.assertEqual([section["title"] for section in distribution], ["Distribution and habitat", "Range"])
        self.assertIn("saline lagoons", compact_text(habitat))

    def test_approves_matching_species_with_habitat(self) -> None:
        page = WikipediaPage(
            page_id=123,
            title="Greater flamingo",
            url="https://en.wikipedia.org/wiki/Greater_flamingo",
            revision_id=456,
            revision_timestamp=None,
            extract="The greater flamingo (Phoenicopterus roseus) is a widespread bird species found across the Old World.\n\n== Distribution and habitat ==\nIt inhabits shallow saline lagoons, coastal mudflats, and salt lakes.",
            zh_title="大红鹳",
        )
        result = validate_page(
            "Phoenicopterus roseus",
            page,
            "大火烈鸟是一种广泛分布的鸟类。",
        )
        self.assertTrue(result.approved)
        self.assertGreaterEqual(result.score, 80)

    def test_rejects_page_without_scientific_name(self) -> None:
        page = WikipediaPage(
            page_id=123,
            title="Unrelated animal",
            url="https://en.wikipedia.org/wiki/Unrelated_animal",
            revision_id=456,
            revision_timestamp=None,
            extract="An unrelated animal with a sufficiently long introductory paragraph for validation.\n\n== Habitat ==\nIt lives in forests.",
            zh_title=None,
        )
        result = validate_page("Phoenicopterus roseus", page, None)
        self.assertFalse(result.approved)
        self.assertIn("scientific_name_not_found", result.issues)

    def test_rejects_name_only_found_outside_intro(self) -> None:
        page = WikipediaPage(
            page_id=123,
            title="Related animal",
            url="https://en.wikipedia.org/wiki/Related_animal",
            revision_id=456,
            revision_timestamp=None,
            extract=(
                "A related animal with a sufficiently long introductory paragraph "
                "that does not identify the requested taxon.\n\n"
                "== Distribution and habitat ==\n"
                "Phoenicopterus roseus is a different species living nearby."
            ),
            zh_title=None,
        )
        result = validate_page("Phoenicopterus roseus", page, None)
        self.assertFalse(result.approved)
        self.assertIn("scientific_name_not_found", result.issues)

    def test_holds_species_complex_for_review(self) -> None:
        page = WikipediaPage(
            page_id=123,
            title="Anopheles gambiae",
            url="https://en.wikipedia.org/wiki/Anopheles_gambiae",
            revision_id=456,
            revision_timestamp=None,
            extract=(
                "The Anopheles gambiae complex consists of several morphologically "
                "indistinguishable mosquito species.\n\n"
                "== Distribution and habitat ==\n"
                "Members occur in sub-Saharan Africa."
            ),
            zh_title=None,
        )
        result = validate_page("Anopheles gambiae", page, None)
        self.assertFalse(result.approved)
        self.assertIn("taxon_scope_ambiguous", result.issues)

    def test_client_enforces_conservative_minimum_delay(self) -> None:
        client = WikipediaClient("EarthAtlasTests/1.0", delay=0, jitter=0)
        try:
            self.assertEqual(client.delay, MIN_REQUEST_DELAY_SECONDS)
        finally:
            client.close()

    def test_rejects_non_binomial_scientific_name(self) -> None:
        page = WikipediaPage(
            page_id=123,
            title="Koi",
            url="https://en.wikipedia.org/wiki/Koi",
            revision_id=456,
            revision_timestamp=None,
            extract=(
                "Koi are ornamental varieties of a domesticated carp species and "
                "are commonly kept in outdoor ponds.\n\n"
                "== Distribution and habitat ==\n"
                "They are kept worldwide."
            ),
            zh_title=None,
        )
        result = validate_page("Koi", page, None)
        self.assertFalse(result.approved)
        self.assertIn("invalid_scientific_name", result.issues)

    def test_holds_short_summary_for_review(self) -> None:
        page = WikipediaPage(
            page_id=123,
            title="Testudo hermanni",
            url="https://en.wikipedia.org/wiki/Testudo_hermanni",
            revision_id=456,
            revision_timestamp=None,
            extract=(
                "Testudo hermanni is a tortoise.\n\n"
                "== Distribution and habitat ==\n"
                "It inhabits Mediterranean scrubland and open woodland."
            ),
            zh_title=None,
        )
        result = validate_page("Testudo hermanni", page, "赫尔曼陆龟。")
        self.assertFalse(result.approved)
        self.assertIn("summary_too_short", result.issues)

    def test_environmental_impact_is_not_habitat(self) -> None:
        _, sections = split_sections(
            "Cattle introduction.\n\n"
            "== On the environment ==\n"
            "Cattle farming produces greenhouse gas emissions."
        )
        self.assertEqual(habitat_sections(sections), [])

    def test_ecology_requires_habitat_evidence(self) -> None:
        _, sections = split_sections(
            "Turtle introduction.\n\n"
            "== Ecology and life history ==\n"
            "Common habitats are shallow ponds and streams."
        )
        self.assertEqual(
            [section["title"] for section in habitat_sections(sections)],
            ["Ecology and life history"],
        )

    def test_behaviour_only_ecology_is_not_habitat(self) -> None:
        _, sections = split_sections(
            "Whale introduction.\n\n"
            "== Behavior and ecology ==\n"
            "The whale is usually solitary, can be found in pairs, and travels "
            "on long migrations."
        )
        self.assertEqual(habitat_sections(sections), [])


if __name__ == "__main__":
    unittest.main()
