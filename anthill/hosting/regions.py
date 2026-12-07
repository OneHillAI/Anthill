"""The ten model regions and the country-to-region table behind the model picker's region filter.

A model's region is the region of the lab that trained the weights, read from the country at the end of its
catalogue ``origin`` text ("Meta, US", "Mistral AI, France (EU)"). The table follows the UN geoscheme sub-regions
mapped to our ten regions, with the fixed answers for cases people argue about (Russia, Ukraine and Belarus are
Europe; Turkey and Iran are the Middle East and North Africa; Mexico is North America; Mongolia is East Asia; a US
territory takes the region where it is). It is a default for sorting, not a view on any border. An origin it cannot
place is "other", and the model is still shown.
"""

from __future__ import annotations

import re

# (key, label), in the order the picker shows them.
REGIONS: tuple[tuple[str, str], ...] = (
    ("europe", "Europe"),
    ("north_america", "North America"),
    ("south_america", "South America"),
    ("africa", "Africa south of the Sahara"),
    ("mena", "Middle East and North Africa"),
    ("southeast_asia", "Southeast Asia"),
    ("south_asia", "South Asia"),
    ("east_asia", "East Asia"),
    ("central_asia", "Central Asia"),
    ("oceania", "Oceania"),
)
OTHER = "other"
REGION_LABELS: dict[str, str] = {**dict(REGIONS), OTHER: "Other"}

_COUNTRIES: dict[str, str] = {
    "europe": (
        "europe, eu, european union, united kingdom, uk, great britain, england, scotland, wales, northern ireland, "
        "ireland, france, germany, italy, spain, portugal, netherlands, belgium, luxembourg, switzerland, austria, "
        "liechtenstein, monaco, andorra, san marino, malta, iceland, norway, sweden, finland, denmark, estonia, "
        "latvia, lithuania, poland, czechia, czech republic, slovakia, hungary, romania, bulgaria, greece, croatia, "
        "slovenia, serbia, bosnia and herzegovina, montenegro, north macedonia, albania, kosovo, moldova, "
        "russia, ukraine, belarus, cyprus, georgia, armenia"
    ),
    "north_america": (
        "us, usa, u.s., u.s.a., united states, united states of america, america, canada, mexico, guatemala, belize, "
        "honduras, el salvador, nicaragua, costa rica, panama, cuba, jamaica, haiti, dominican republic, bahamas, "
        "barbados, trinidad and tobago, puerto rico, bermuda, cayman islands, greenland"
    ),
    "south_america": (
        "brazil, argentina, chile, colombia, peru, venezuela, ecuador, bolivia, paraguay, uruguay, guyana, suriname, "
        "french guiana"
    ),
    "africa": (
        "nigeria, ghana, kenya, south africa, ethiopia, tanzania, uganda, rwanda, burundi, senegal, cameroon, "
        "ivory coast, cote d'ivoire, zimbabwe, zambia, malawi, mozambique, angola, namibia, botswana, madagascar, "
        "mauritius, mali, niger, chad, mauritania, burkina faso, benin, togo, guinea, sierra leone, liberia, gambia, "
        "gabon, congo, democratic republic of the congo, drc, somalia, eritrea, djibouti, south sudan, lesotho, "
        "eswatini, cape verde, africa"
    ),
    "mena": (
        "turkey, turkiye, iran, israel, palestine, saudi arabia, united arab emirates, uae, qatar, kuwait, bahrain, "
        "oman, yemen, iraq, syria, lebanon, jordan, egypt, sudan, libya, tunisia, algeria, morocco, azerbaijan, "
        "western sahara"
    ),
    "southeast_asia": (
        "singapore, indonesia, malaysia, thailand, vietnam, viet nam, philippines, myanmar, cambodia, laos, brunei, "
        "timor-leste, east timor"
    ),
    "south_asia": "india, pakistan, bangladesh, sri lanka, nepal, bhutan, maldives, afghanistan",
    "east_asia": (
        "china, people's republic of china, prc, hong kong, macau, taiwan, japan, south korea, korea, republic of korea, "
        "north korea, mongolia"
    ),
    "central_asia": "kazakhstan, uzbekistan, kyrgyzstan, tajikistan, turkmenistan",
    "oceania": (
        "australia, new zealand, fiji, papua new guinea, samoa, tonga, vanuatu, solomon islands, kiribati, palau, "
        "micronesia, marshall islands, tuvalu, nauru, new caledonia, french polynesia, guam, oceania"
    ),
}

_REGION_OF_COUNTRY: dict[str, str] = {
    name.strip(): key
    for key, names in _COUNTRIES.items()
    for name in names.split(",")
    if name.strip()
}
_PARENTHESES = re.compile(r"\([^)]*\)")


def region_for_origin(origin: str) -> str:
    """The region key for an origin text such as "Meta, US", "Alibaba, China" or "Mistral AI, France (EU)", or
    ``"other"`` when the country is missing or not in the table. Reads the part after the last comma, so the
    result does not depend on the lab's name."""
    text = (origin or "").strip()
    country = text.rsplit(",", 1)[-1] if "," in text else text
    country = _PARENTHESES.sub("", country).strip().lower()
    if country in _REGION_OF_COUNTRY:
        return _REGION_OF_COUNTRY[country]
    # "Mistral AI, France (EU)" with the bracket first, or a bare "(EU)" tail, falls back to what was in the brackets.
    inner = _PARENTHESES.findall(text.rsplit(",", 1)[-1])
    for piece in inner:
        key = _REGION_OF_COUNTRY.get(piece.strip("() ").lower())
        if key:
            return key
    return OTHER
