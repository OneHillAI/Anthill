# Four regional chat models from the Ollama library

Full spec: `docs/specs/catalogue-regional-rows-ollama.md`. Issue: #390. Lane: `pillar:model`.

## Why

Only three region buttons showed in the picker. Four regional chat models can be pulled from the Ollama library today and were
tested on the bundled engine.

## What changes

Four rows (Ministral 3 8B, Bielik 11B v3.1, Sailor2 8B, Gemma-SEA-LION v4.5 E2B) with exact tags and no scores, and one fix to the
picker so a tight model is not labelled recommended while others run comfortably.

## Guardrails (do NOT touch)

The engine pin, existing rows, scores, the Hugging Face source. No country is guessed for a lab that does not state one.
