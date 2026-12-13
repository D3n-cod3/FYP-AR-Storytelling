# Content sources and verification checklist

The story texts, quiz questions and term explanations in this folder were written as **first drafts** by an AI assistant (Claude), based on widely told versions of the two legends. **Check them against published sources and/or a KadazanDusun cultural expert before submitting or testing with pupils.** Record your sources here so you can cite them in the report.

**Desk check done (14 December 2026):** every story page, quiz answer and cultural word was checked against published sources. The full table, source list and expert-review plan are in [`docs/verification/content-verification.md`](../docs/verification/content-verification.md). Result after the approved fixes: 48 supported, 9 variants, 2 adapted for children, 5 small retelling details not found in sources, 11 not applicable. **No KadazanDusun expert has reviewed the content yet.**

## The Legend of Huminodun (`stories/huminodun.json`)

What the draft is based on: the commonly told origin story of rice and the Kaamatan festival. In this version, Kinoingan (Kinorohingan) and Suminundu (Sumundu) give up their daughter Huminodun during a famine. Rice, and other plants in some versions, grow from her body, and her spirit lives on in the rice as Bambazon. Kaamatan, the Magavau ceremony and the Unduk Ngadau pageant all honour her.

- **Gentle retelling:** the sacrifice is told gently (pages 4–6) as love and giving, without describing harm, so it suits primary pupils. Check that your supervisor is happy with this wording.
- **Plants that grow:** the list differs between versions. Page 7 uses rice, maize, ginger and coconut.

Sources checked:
- [x] Sabah State Library, "Kaamatan Festival": https://www.library.sabah.gov.my/index.php/en/our-links/featured-articles/kaamatan-festival (creator couple, drought and famine, 30–31 May, Unduk Ngadau from "Runduk Tadau")
- [x] Melissa Leong, "Not just a beauty contest", New Straits Times, 1 June 2016: https://nst.com.my/amp/news/2016/06/148966/not-just-beauty-contest (plants from her body; unduk = plant shoot, ngadau = sun)
- [x] Stephanie Lee, "Celebrating a princess' loving sacrifice", The Star, 8 May 2023: https://www.thestar.com.my/news/nation/2023/05/08/celebrating-a-princess-loving-sacrifice (drought, Bambarayon, Magavau after harvest)
- [x] Wikipedia, "Huminodun" and "Kaamatan" (body parts → rice, coconut, maize, ginger, tapioca, yams; Bambazon / Bambaazon / Bambarayon; Magavau led by bobohizan)
- [ ] Kadazandusun Cultural Association (KDCA) Sabah: material on Kaamatan and Huminodun (not yet found online)
- [ ] Sabah Museum publications on KadazanDusun oral literature (library visit)

## The Legend of Mount Kinabalu (`stories/kinabalu.json`)

What the draft is based on: the widely told "Cina Balu" legend. A Chinese prince comes looking for a dragon's pearl on the mountain, marries a local woman, returns to China and does not come back. She waits on the mountain until she turns to stone. It is combined with the belief that Aki Nabalu is the resting place of the ancestors' spirits.

- **Name of the mountain:** the name's origin is disputed. Many KadazanDusun scholars prefer *Aki Nabalu* ("revered place of the dead") over "Cina Balu". Page 10 says "Some say..." on purpose.
- **The young woman's name:** she is not given a name, because tellings differ.

Sources checked:
- [x] Amazing Borneo, "Myths & Legends of Mount Kinabalu", 2016: https://amazingborneo.com/travel/myths-legends-of-mount-kinabalu (prince, dragon and pearl, Kadazan wife, turned to stone, "Kina Balu"; Aki Nabalu = "revered place of the dead")
- [x] Wikipedia, "Mount Kinabalu" (4,095 m, highest in Malaysia, World Heritage Site; Cina Balu is a disputed folk etymology)
- [ ] Sabah Parks: information on Kinabalu Park and the legends (not yet found online)

Not found in any source (kept as our retelling details): the prince's promise to return, learning the language, the sompoton evenings and the nunuk tree on the mountain. No quiz depends on them. Page 9 no longer says the villagers made a sogit in the legend; it now follows the sources (the mountain spirit turned her to stone; sogit is asked for when the mountain is disrespected).

## Needs verification

Each of these needs a spelling and meaning check by a fluent speaker or a published dictionary. The desk check (last column) found published sources, but a speaker should still confirm them.

| Term | What to check | Desk check result |
|---|---|---|
| Kinoingan | Spelling varies (Kinorohingan / Kinoingan) between districts | Supported: Wikipedia "Huminodun", "Kaamatan" |
| Suminundu | Spelling varies (Suminundu / Sumundu) | Supported: Wikipedia uses Suminundu; Sabah State Library, NST and The Star use Sumundu. Fixed: "Umunsumundu" (not found) removed |
| parai | Check this is the right word for the rice plant in your target dialect | Supported for Central Dusun: Wiktionary "parai" = rice (plant) |
| Bambazon | Spelling varies (Bambazon / Bambaazon / Bambarayon) | Supported: all three spellings found (Wikipedia, The Star 2023) |
| Magavau | Check the description of the ceremony | Supported: Wikipedia "Kaamatan"; The Star, 2 May 2021 |
| Bobohizan | Called Bobolian in some areas | Supported: Wikipedia "Bobohizan"; The Star 2021 |
| Unduk Ngadau | Meaning of the name | Supported: Sabah State Library says "Runduk Tadau" = "the girl crowned by sunlight" (explanation now uses this) |
| sinuangga | Confirm the term and that it is a Penampang Kadazan women's costume | Supported: MySabah.com costumes article |
| siga | Confirm the description of the head cloth | Supported: The Star, 15 Jan 2024; MySabah.com |
| nunuk | Confirm it means banyan tree; Nunuk Ragang link | Supported: Wikipedia "Nunuk Ragang" (ragang = red, or newborn baby) |
| sogit | Meaning (customary fine / offering to restore peace) | Supported: The Star, 24 Jan 2024: customary penalty or fine that keeps the peace (meaning now updated to match) |
| tapai | Labelled as an adult drink, which is appropriate for pupils | Supported: MySabah.com "Tapai and Lihing"; Wikipedia "Kaamatan" |
| Kopivosian | Greeting used on the landing page; confirm spelling and usage | Supported: Omniglot, Coastal Kadazan phrases (Kopivosian = Hello) |

## Still missing (needs a human)

- [ ] **KadazanDusun story text.** Every page's `kd` field says `translation needed`. Ask a fluent speaker or find a published KD version.
- [ ] **KadazanDusun narration recordings.** Upload them on the teacher's Narration page.
- [ ] **Bahasa Melayu proofreading** of the story texts and quiz questions.
- [ ] **Real illustrations.** The pictures in `images/` are placeholders made by `tools/make_placeholder_art.py`. Replace a file with real artwork of the same name, or point the JSON at a new file.

## Illustrations: costume references

The character art (`tools/make_placeholder_art.py`) follows these published descriptions of KadazanDusun dress:

- **Kadazan Penampang women (sinuangga):**
  - Black velvet or cotton blouse with gold trim at the neck, arms and seams, and a row of gold-plated buttons.
  - Black wrap skirt (tapi).
  - Silver-dollar belt (himpogot) and brass-ring belt (tangkong).
  - Sources: [MySabah.com, "10 Most Beautiful Traditional Costumes of Sabah"](https://www.mysabah.com/wordpress/10-most-beautiful-traditional-costumes-of-sabah/); [Sabah Guide, "Sinuangga & Kadazan Costume"](https://sabahguide.com/kaamatan/traditional-costume/), citing Borneo Post (2016) and Bernama (2025).
- **Men:**
  - Black jacket and trousers.
  - **Siga:** a woven square head-cloth folded into the shape of the peak of Mount Kinabalu (MySabah.com).
- **Unduk Ngadau:**
  - A crown with feather and paddy-inspired ornaments (Visit Borneo, Kaamatan crowns).
- **Bobohizan:**
  - Drawn with a red head-cloth and bead strings. This is **a simplified design choice, not from a source**. Please check it with a cultural expert.

The drawings are simplified cartoons for children. Costumes differ between districts (Penampang, Papar, Tambunan, Kota Belud and others).
