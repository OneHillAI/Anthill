"""The ten model regions and the country table behind the picker's region filter (issue #386)."""

from anthill.hosting import regions
from anthill.hosting.regions import REGION_LABELS, REGIONS, region_for_origin
from anthill.hosting.sizing import load_catalog


def test_there_are_ten_regions_in_a_fixed_order_with_plain_labels():
    keys = [k for k, _ in REGIONS]
    assert keys == [
        "europe",
        "north_america",
        "south_america",
        "africa",
        "mena",
        "southeast_asia",
        "south_asia",
        "east_asia",
        "central_asia",
        "oceania",
    ]
    assert REGION_LABELS["mena"] == "Middle East and North Africa"
    assert REGION_LABELS["africa"] == "Africa south of the Sahara"
    assert REGION_LABELS["other"] == "Other"


def test_no_country_is_claimed_by_two_regions():
    seen: dict[str, str] = {}
    for key, names in regions._COUNTRIES.items():
        for name in (n.strip() for n in names.split(",") if n.strip()):
            assert name not in seen, f"{name} is in {seen[name]} and {key}"
            seen[name] = key


def test_the_fixed_answers_from_the_catalogue_decisions():
    fixed = {
        "Lab, Russia": "europe",
        "Lab, Ukraine": "europe",
        "Lab, Belarus": "europe",
        "Lab, Cyprus": "europe",
        "Lab, Georgia": "europe",
        "Lab, Armenia": "europe",
        "Lab, Turkey": "mena",
        "Lab, Iran": "mena",
        "Lab, Israel": "mena",
        "Lab, Saudi Arabia": "mena",
        "Lab, United Arab Emirates": "mena",
        "Lab, Egypt": "mena",
        "Lab, Sudan": "mena",
        "Lab, Azerbaijan": "mena",
        "Lab, Kazakhstan": "central_asia",
        "Lab, Uzbekistan": "central_asia",
        "Lab, Mongolia": "east_asia",
        "Lab, India": "south_asia",
        "Lab, Pakistan": "south_asia",
        "Lab, Bangladesh": "south_asia",
        "Lab, Sri Lanka": "south_asia",
        "Lab, Nepal": "south_asia",
        "Lab, Afghanistan": "south_asia",
        "Lab, Myanmar": "southeast_asia",
        "Lab, Philippines": "southeast_asia",
        "Lab, Indonesia": "southeast_asia",
        "Lab, Singapore": "southeast_asia",
        "Lab, Mexico": "north_america",
        "Lab, Jamaica": "north_america",
        "Lab, Guyana": "south_america",
        "Lab, Suriname": "south_america",
        "Lab, Mauritania": "africa",
        "Lab, Mali": "africa",
        "Lab, Niger": "africa",
        "Lab, Chad": "africa",
        "Lab, Nigeria": "africa",
        "Lab, Australia": "oceania",
        "Lab, New Zealand": "oceania",
        "Lab, Japan": "east_asia",
        "Lab, South Korea": "east_asia",
        "Lab, Brazil": "south_america",
        "Lab, Puerto Rico": "north_america",
    }
    for origin, region in fixed.items():
        assert region_for_origin(origin) == region, origin


def test_origin_text_shapes_the_catalogue_uses():
    assert region_for_origin("Meta, US") == "north_america"
    assert region_for_origin("Zhipu / Z.ai, China") == "east_asia"
    assert region_for_origin("Mistral AI, France (EU)") == "europe"
    assert region_for_origin("  Meta ,  usa ") == "north_america"
    assert region_for_origin("Some Lab, UK") == "europe"


def test_a_missing_or_unknown_origin_is_other_not_an_error():
    assert region_for_origin("") == "other"
    assert region_for_origin(None) == "other"  # type: ignore[arg-type]
    assert region_for_origin("Lab, Atlantis") == "other"


def test_a_country_that_merely_contains_us_is_not_north_america():
    assert region_for_origin("Foo, Belarus") == "europe"
    assert region_for_origin("Foo, Cyprus") == "europe"


def test_every_shipped_row_gets_a_real_region():
    # The picker hides nothing, so an unplaced origin would still show; but the shipped catalogue's labs are
    # all in the table, and a new row that is not should be noticed here rather than by a user. These two labs
    # state no country on their own pages (#390), so their origin text carries none and they appear under Other.
    no_country_stated = {"SpeakLeash", "Sea AI Lab"}
    for m in load_catalog():
        if m.origin in no_country_stated:
            assert region_for_origin(m.origin) == "other", m.origin
        else:
            assert region_for_origin(m.origin) != "other", m.origin
