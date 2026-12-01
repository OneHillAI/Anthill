# Spec: four regional chat models from the Ollama library are added to the catalogue

Status: implemented. Lane: `pillar:model`. Issue: #390. Builds on `docs/specs/model-picker-regions.md` (#386) and
`docs/specs/catalogue-need-up-to-10gb.md` (#336).

## Problem

The picker sorts models by ten regions, but the catalogue held only US and Chinese labs and one French lab, so three region
buttons showed. Of the 27 first-batch rows from the catalogue research (19 Nov 2026), 18 exist only on Hugging Face and need the
Hugging Face source (#292). Of the nine on the Ollama library, five are translation, embedding or tiny specialist models, which
the chat catalogue does not take. Four are chat models the app can pull today.

## Requirements

1. `anthill/hosting/model_catalog.json` gains four rows, each with the exact quantised tag (never a plain tag), the licence as
   stated on the maker's page, `need_gb` from the rule `round(1.3 x file GB + 1.2, 1)` (file of 10 GB or less, #336), and no
   `intelligence` (unscored rows rank last and are never a default):

   | Row | Tag | File | Licence | Origin text |
   |---|---|---|---|---|
   | Ministral 3 8B | `ministral-3:8b-instruct-2512-q4_K_M` | 6.0 GB | Apache-2.0 | Mistral AI, France (EU) |
   | Bielik 11B v3.1 | `SpeakLeash/bielik-11b-v3.1-instruct:Q4_K_M` | 6.7 GB | Apache-2.0 | SpeakLeash |
   | Sailor2 8B | `sailor2:8b-chat-q4_K_M` | 5.2 GB | Apache-2.0 | Sea AI Lab |
   | Gemma-SEA-LION v4.5 E2B | `aisingapore/Gemma-SEA-LION-v4.5-E2B-IT:q4_k_m` | 4.4 GB | MIT | AI Singapore, Singapore |

2. The origin text carries a country only where the lab's own pages state one (Mistral AI: its legal notice; AI Singapore: its
   contact page). SpeakLeash and the Sailor team state none outright, so their rows carry none and appear under Other in the
   region filter. Nothing is guessed.
3. Each row was pulled and chat-tested on a private Ollama 0.40.16 (the bundled engine) on 2026-11-30: the engine reports the
   llama.cpp runner for all four, and the process memory stayed flat over 48 turns (8 conversations of 6 turns, the embedder
   called every turn, 8,192 window) on a 16 GB Mac. The digests match the Ollama pages.
4. The local picker's "recommended" label is given to a tight model only when no model on the machine runs comfortably. Before,
   a family whose only fitting model was tight was labelled recommended even on a machine with plenty of comfortable models
   (#416). Bielik is tight at 16 GB and exposed this. The overall default and the first-run suggestion are unchanged at every
   memory size from 8 to 128 GB.

## Not changed

- The engine pin, the picker's other logic, any existing row, the Hugging Face source, translation and embedding models.
- Scores: none of the four has one; no figure for speed or language quality is claimed.

## Acceptance

- `tests/test_catalogue_need_up_to_10gb_336.py` and `tests/test_catalogue_precomputed_need.py`: the four rows carry the rule's
  need and nothing above 10 GB does.
- `tests/test_model_regions_386.py`: every shipped row gets a region, and exactly the two labs without a stated country go to Other.
- `tests/test_settings_model_picker.py`: the picker shows the Southeast Asia and Other buttons as well.
- `tests/test_model_picker_tiers.py`: nothing tight is labelled recommended on a 16 GB machine.
