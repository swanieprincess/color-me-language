# Series plan

All books share the same page layout and the same four-script word tags.
Each book is themed so a child meets one family of animals at a time.

## 1. Animals, Volume 1 — published

Land animals, birds and freshwater animals. **No animals that live in the
sea.** 32 pages: cat, penguin, koala, deer, panda, lion, monkey, elephant,
zebra, giraffe, rabbit, chick, turtle (garden tortoise), bear, fox, owl, cow,
dog, duck, flamingo, goat, hedgehog, hippo, horse, sheep, mouse, pig, raccoon,
sloth, squirrel, tiger, swan.

Explicitly excluded from this book because they are sea animals: dolphin,
crab, octopus, shark, whale, seal, sea turtle, fish, jellyfish, starfish.
Published on Amazon (2026-10).

## 2. Marine Life — word list approved

One book of 52 animal pages (Swan, 2026-10-25: at least 50 pages, ocean and
shore only), replacing the two planned Under the Sea volumes. Renamed because
seals, sea lions, walruses, sea otters, polar bears, sea turtles, hermit crabs
and seagulls are not strictly underwater. Word list:
books/marine-life/pages.csv. Lineup, unused names and overlap check:
docs/marine-life-lineup.md.

## Dropped as too narrow (Swan, 2026-10-25)

Rivers & Ponds, a crustaceans book and a separate amphibians book are too
granular. Books should be broad, with 50+ pages. Freshwater favourites (river
snail 다슬기, frog and tadpole, carp, catfish, crayfish, soft-shell turtle 자라,
river otter, crane, mandarin duck, lotus) are kept as candidates for a later
broad book.

## Alphabet pages inside Marine Life (Swan, 2026-12-13)

**Replaces the plan for three separate alphabet books.** Marine Life gets one
page per alphabet instead: **English** (A–Z, big and little letters),
**Korean** (14 consonants + 10 vowels, with sounds) and **Japanese** (the 46
hiragana in the traditional right-to-left table, with romaji). Each page ends
with one big example letter showing stroke order (numbered strokes, arrows, an
outlined letter to color) and a row to trace: **A**, **가** (ㄱ + ㅏ) and **あ**.
Generator: `tools/alphabet_pages.py` (writes SVGs to paste into the book).
The back cover does not mention them (Swan removed the block, 2026-12-13).
Two more pages go with them (Swan, 2026-12-14): **"Which way do I write?"**
(the compass directions of East Asian stroke order, five stroke rules shown with
三 川 十 日 小, and why the order is used) and **Chinese characters** (no alphabet;
characters began as pictures: 日 山 魚 木 人 川, picture-words combined into 林 森 明,
and one line on sound hints, 鯖 = 魚 + 青). Generators: `tools/directions_page.py`,
`tools/chinese_page.py`. Where the pages sit in the book is not decided yet.

Chinese has no alphabet and thousands of characters, so a full book would be far
too big (Swan, 2026-12-13). Idea under consideration: a fourth book of about
**100 first characters** (numbers, sun, moon, water, fire, people, animals...).
Not on the cover. The Chinese characters page above covers Chinese for now.

## 3. Insects — planned

Candidates: ladybug, butterfly, bee, dragonfly, ant, grasshopper, beetle,
firefly, caterpillar, moth, praying mantis, cricket, stick insect, cicada,
mosquito (maybe not), stag beetle, rhinoceros beetle, honeybee, bumblebee,
dung beetle, water strider, diving beetle. Spiders and snails are not insects;
decide whether to allow a "bugs" catch-all or keep it strict.

## Not decided

- Reptiles: too few familiar candidates for a 50-page book on their own. Idea:
  a broad Animals, Volume 2 with more land animals, the freshwater favourites
  above and a few reptiles (gecko, chameleon, iguana, snake, crocodile).
- Insects: check there are 50+ familiar insects with real names in all four
  languages, or widen it (for example, bugs and garden creatures).

## Decided

- Audience: **children ages 3–12** (Swan, 2026-10-27). All words, facts and
  intro text stay simple, friendly and easy to read aloud.

- Series title: **The Learning Dojo**. Each book is "The Learning Dojo:
  <subject>", e.g. *The Learning Dojo: Animals, Volume 1*.
- Author: **Swan Moon**, on every cover, title page and
  copyright page.

## Open decisions

- Cover art and back-cover copy.
- Whether to add a copyright page and a "how to say it" pronunciation page.
- Whether to print simplified Chinese alongside traditional for mainland readers.
