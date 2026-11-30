# Spec: the model picker sorts models by ten regions, not by four country buckets

Status: implemented. Lane: `pillar:model`. Issue: #386.

## Problem

The picker's origin filter had five fixed buttons (All, US, EU, China, Other) fed by `_origin_region`, which read the country
at the end of a model's origin text and returned `us`, `eu`, `china` or `other`. Every other country, such as Canada, India,
the UAE, Brazil or Japan, fell into "Other", and a country is not a region. The catalogue decisions of 19 Nov 2026 chose ten
regions and a table of fixed answers; neither reached the app.

## Requirements

1. `anthill/hosting/regions.py` holds the ten regions in a fixed order (Europe, North America, South America, Africa south of
   the Sahara, Middle East and North Africa, Southeast Asia, South Asia, East Asia, Central Asia, Oceania) and one table from
   country to region. No country is in two regions (a test checks it).
2. `region_for_origin(origin)` reads the part after the last comma ("Meta, US", "Mistral AI, France (EU)"), drops any bracket,
   lowercases it and looks it up. An empty origin or a country not in the table returns `other`; the model is still shown.
3. The fixed answers hold: Russia, Ukraine, Belarus, Cyprus, Georgia and Armenia are Europe; Turkey, Iran, Israel, the Gulf
   states, Egypt, Sudan and Azerbaijan are the Middle East and North Africa; the five Central Asian republics are Central Asia;
   Mongolia is East Asia; India, Pakistan, Bangladesh, Sri Lanka, Nepal and Afghanistan are South Asia; Myanmar, Timor-Leste,
   the Philippines and Indonesia are Southeast Asia; Mexico, Central America and the Caribbean are North America; Guyana,
   Suriname and French Guiana are South America; Mauritania, Chad, Mali and Niger are Africa south of the Sahara; Australia,
   New Zealand and the Pacific states are Oceania; a US territory takes the region where it is.
4. `_origin_region` in `anthill/web/app.py` returns `region_for_origin`, so local, too-big, cloud and frontier rows all carry
   the new keys in `data-region`.
5. In `_council_builder.html` the filter shows All, then one button per region that has a model in the local or cloud lists,
   in the fixed order, and Other only when a model needs it. A region with no model has no button.
6. Nothing is hidden by region. The filter only narrows what the user is looking at, and each row still shows its own origin
   text.

## Not changed

- The catalogue file and the signed refresh: the region is worked out in the app from the origin text.
- `sizing._region_of` (US, EU, China), which only decides whether a diverse council exists.
- Suggesting the region closest to the user from language and time zone settings.
- Which models are in the catalogue. Today it holds US, Chinese and one French lab, so three buttons show.

## Acceptance

- `tests/test_model_regions_386.py`: ten regions in order, no country claimed twice, every fixed answer, the origin shapes the
  catalogue uses, a missing or unknown origin, "Belarus" and "Cyprus" not read as North America, and every shipped row placed.
- `tests/test_settings_model_picker.py` and `tests/test_setup_model_council.py`: the picker shows North America, East Asia and
  Europe buttons for the shipped catalogue and no button for a region with no model.
