# Spec: the core page has its own screen

Status: implemented. Lane: `pillar:knowledge`. Issue: #374. Builds on `core-page.md` (#359), `remember-this.md` (#361) and
`memory-archive.md` (#370); build plan step 2.3, the screens. Part of the knowledge update, epic #270.

## Problem

The core page is the small private page of a person's profile and standing preferences that replaces memory. The only ways
to see or change it were the plain page editor (raw Markdown with two fixed headings) and "Make it yours" (the profile only).
A person could not see in one place what Anthill always knows about them, how much room is left, or that it is private. It
also appeared as an ordinary wiki page: listed in the Library like any page and counted as a wiki entry on the dashboard,
which it is not (it is guidance, never retrieved as knowledge).

## Fix

1. A "Your core page" screen at `/core-page`, in the Knowledge bar as a "Core page" tab next to Memory (Memory stays until
   automatic memory is switched off). It says what the page is: what your AI always knows about you; private (only you read it,
   and only in your own chats and agent mode); kept short so it can go into every answer.
2. It shows the two parts, Profile and Preferences, as editable text (one preference per line), and the room left under the
   cap, which counts down as the person types and turns red, saying how much to cut, when it is over.
3. Saving writes the page as the person's own edit through the one write function (`write_page`, by a person, with the base
   hash of the copy they opened), keeps the earlier version (the screen links to its History) and says "Saved."
4. A save over the cap writes nothing, keeps the text and says "please cut about N characters". A save from an out-of-date copy
   (a line was just added with "Remember this" in another window) writes nothing, keeps the text, says the page changed after
   it was opened, links to the page as it is now and to its history in a new tab, and the button becomes "Save anyway", which
   carries the current hash.
5. The Library shows the core page as "Core page" with a "Private" chip, opening this screen for its title and for Edit, and
   offers no Remove. The page view and the item page also edit it on this screen and offer no Remove. The Library's own count
   is the rows it shows, so it still counts the core page.
6. The core page is not counted as a wiki entry on the dashboard (the Living wiki count and its recent list) or in the
   workspace summary.
7. Each person sees and saves only their own core page.

## Acceptance

- The screen shows both parts, the privacy line and the room left; an empty page shows empty parts.
- Saving, over the cap, a stale save and "Save anyway" behave as above, and nothing is written on a refusal.
- Another person's core page is never shown or changed.
- The tab, the Library row (chip, link, no Remove), the page view and item page links, and the dashboard counts are as above.
- Looked at on a running copy at desktop widths, light and dark.

## Not here

"Remember this" on an answer, the memory import screen and the "Wants to remember" row in Needs review (the next slices);
removing the Memory tab or switching off automatic memory (build plan step 2.4).
