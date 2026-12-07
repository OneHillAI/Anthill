# The model picker sorts by ten regions, not four country buckets

Full spec: `docs/specs/model-picker-regions.md`. Issue: #386. Lane: `pillar:model`.

## Why

The origin filter had five fixed buttons (All, US, EU, China, Other); every other country fell into "Other". The catalogue
decisions chose ten regions and a table of fixed answers, and that was never built.

## What changes

One module with the ten regions and a country table, one function used by the picker, and filter buttons built from the regions
that have a model.

## Guardrails (do NOT touch)

The catalogue file and its signed refresh, `sizing._region_of` (council diversity), what is installed or recommended, any model
row. Nothing is hidden by region.
