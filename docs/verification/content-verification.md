# Susuyan content verification

Checked: 14 December 2026, by the student with help from an AI research assistant (Claude).
Status: **desk check against published sources only. No KadazanDusun expert has reviewed the content yet.** The plan for that review is at the end of this document.

## 1. Summary for the examiner

### What was checked

Every piece of cultural content that pupils see:

- `content/stories/huminodun.json`: 11 pages (English and Bahasa Melayu text) and 8 checkpoint questions
- `content/stories/kinabalu.json`: 10 pages and 6 checkpoint questions
- `content/terms.json`: 18 cultural words (spelling, meaning, explanation)
- `content/badges.json`: 8 badges
- the greeting "Kopivosian" on the landing page

### Method

1. We listed every factual or cultural claim, word and quiz answer, and where it appears (the IDs in the table below).
2. For each one we searched the web for published sources. We used government and state bodies (Sabah State Library, JKKN, UNESCO), national newspapers (The Star, New Straits Times), reference works (Wikipedia, Wiktionary, Omniglot) and, where nothing better turned up, cultural and tourism sites (MySabah, Amazing Borneo, Infokraf).
3. We opened each source and checked that it really says what we claim. A search result alone was not counted as support. Where a page refused to load, the table says so.
4. Each item got one of these results:
   - **Supported**: at least one opened source states it.
   - **Variant**: sources support the idea but give a different spelling, meaning or version. Both are recorded.
   - **Adapted**: a deliberate change for young children (for example, the sacrifice told gently). This is a design choice, not a sourced fact.
   - **Not found**: no opened source states it. These are mostly small story details added to make the retelling flow.
   - **n/a**: opinion questions or app wording with no cultural claim.

### Results

| Result | Count |
|---|---|
| Supported | 48 |
| Variant | 9 |
| Adapted (deliberate, for children) | 2 |
| Not found | 5 |
| n/a (opinion questions, badges) | 11 |
| **Total items** | **75** |

Short version: **the core of both legends, every quiz answer and all 18 cultural words trace to published sources.** The 5 "Not found" items are small storytelling details in the page text (for example, a nunuk tree on the mountain). They are kept as storytelling choices and listed openly.

These counts are **after** the fixes in section 4 (applied 14 December 2026, approved by the student). Before the fixes the counts were 42 supported, 12 variant, 2 adapted, 8 not found, 11 n/a.

### How variants are handled

Oral legends have no single "correct" version. KadazanDusun spelling also differs between dialects (for example Coastal Kadazan uses *z* where interior Dusun uses *r* or *y*: Bambazon / Bambarayon). Our rule:

- The app tells **one** version, chosen because it appears in at least one published source.
- Where a common variant exists, the term explanation names it ("also spelled ...") or the story says "Some say ..." (as on Kinabalu page 10).
- Every variant we found is listed in the table, so an expert can choose the preferred form for the target district.

### Honest limits

- Most sources are news, encyclopedia and cultural/tourism sites. We found several academic papers from Universiti Malaysia Sabah and Universiti Malaya (listed in section 3) but have **not yet read them in full**; they should be checked in the library.
- Some pages blocked automated reading (Borneo Post, Malay Mail, UNESCO's own page). Facts that rely only on those pages are marked as such.
- Pronunciation guides (for example "ki-no-i-ngan") are our own syllable splits. No source gives them. They need a native speaker.
- KadazanDusun story text is **missing** (every page's `kd` field says "translation needed"). This is a known gap. We have not invented translations.
- Bahasa Melayu text has not been proofread by a native speaker.

## 2. Full verification table

Source codes refer to the list in section 3.

### 2.1 The Legend of Huminodun: story pages

| ID | Where | Claim | Result | Sources and notes |
|---|---|---|---|---|
| H1 | p1 | Kinoingan is the creator | Supported | S1, S2, S4 ("Supreme Being Kinoingan"). Variant spelling Kinorohingan (S1). |
| H2 | p1 | His wife is Suminundu | Variant | "Suminundu" in S1 and S4; "Sumundu" in S2, S3, S6. |
| H3 | p1 | Their daughter is Huminodun, kind and loved | Supported | S1, S3, S6. S1 and S3 add that her birth name was Ponompuan. |
| H4 | p2 | Before this, people had no rice and ate roots, leaves and wild fruit | Not found | Retelling detail. Sources only say there was no food. |
| H5 | p2–3 | A long dry season caused famine | Supported | S2 "severe drought and famine"; S6 "a prolonged severe drought". Variant: S1 and S3 say the land became infertile. |
| H6 | p3 | Kinoingan was sad and wanted to help | Supported | Implied in S1 and S6 (the creator acts to save the people). |
| H7 | p4 | Huminodun offered to give everything for her people | Supported | S1 "offered herself willingly"; S3 "determined to save her people". |
| H8 | p5 | She closed her eyes "as if falling asleep" | Adapted | Sources describe a sacrifice. Told gently for children on purpose. |
| H9 | p6 | Kinoingan laid her gift in the earth | Adapted | S6 "her body parts were planted as seeds". Wording softened for children. |
| H10 | p6 | He watched over the field day and night | Not found | Retelling detail. Used in quiz H-Q4. |
| H11 | p7 | Rice (parai) grew, with maize, ginger and coconut | Supported | S1 and S3: flesh → rice, teeth → maize, toes → ginger, head → coconut (also bones → tapioca, knees → yams). The app lists four of the six. |
| H12 | p8 | Her spirit lives in the rice as Bambazon | Supported | S1 and S8 "Bambazon"; S4 "bambaazon (bambarayon in interior dialects)"; S6 "Bambarayon". |
| H13 | p8 | So people take care of every grain and never waste it | Variant | S4: Magavau recovers grains left in the field, carrying the rice spirit. The "never waste rice" custom itself is not stated in an opened source. |
| H14 | p9 | Kaamatan is the harvest festival, held after the harvest to give thanks | Supported | S2 "thanksgiving", "tomot" = harvest; S4; S6 ritual "as soon as harvesting is completed". |
| H15 | p10 | A Bobohizan (priestess) leads the Magavau ceremony to thank the rice spirit | Supported | S4 "magavau ceremony, led by the ritual specialists known as bobohizan"; S7; S6. |
| H16 | p10 | Families share food and tapai | Supported | S4 lists tapai among Kaamatan drinks; S13. |
| H17 | p10 | Everyone dances the sumazau to gongs | Supported | S9 (performed at Kaamatan, rhythm from hanging gongs); S1 mentions the sumazau. |
| H18 | p11 | Unduk Ngadau honours Huminodun's beauty and kind heart | Supported | S2 "beauty of the heart, mind and body ... all that Huminodun embodies"; S3; S1. |
| H19 | p11 | Every grain of rice reminds us of her love | n/a | Moral message. Consistent with S1, S2. |

### 2.2 The Legend of Huminodun: checkpoint questions

| ID | Question id | Answer | Result | Notes |
|---|---|---|---|---|
| H-Q1 | hum-cp3-q1 | Parents: Kinoingan and Suminundu | Variant | As H1–H2. |
| H-Q2 | hum-cp3-q2 | Hungry because a long dry season dried the plants | Supported | As H5. |
| H-Q3 | hum-cp6-q1 | Huminodun wanted to help her people | Supported | As H7. |
| H-Q4 | hum-cp6-q2 | Kinoingan laid the gift into the earth | Supported | S6 "her body parts were planted as seeds". **Fixed:** this question used to test H10 (watching the field), which is not in any source. |
| H-Q5 | hum-cp6-q3 | Parents felt sad but proud | n/a | Opinion and empathy question. |
| H-Q6 | hum-cp9-q1 | Parai is the rice plant | Supported | T3. |
| H-Q7 | hum-cp9-q2 | The rice spirit is Bambazon | Supported | As H12. |
| H-Q8 | hum-cp9-q3 | Kaamatan is after the harvest | Supported | As H14. |

### 2.3 The Legend of Mount Kinabalu: story pages

| ID | Where | Claim | Result | Sources and notes |
|---|---|---|---|---|
| K1 | p1 | A young woman in a village at the foot of the mountain carries a wakid | Supported | S11: the Dusun/Kadazan "living at the foot of Mount Kinabalu" make the wakid. The woman is unnamed because sources differ. |
| K2 | p2 | Villagers believe ancestors' spirits rest on the mountain; they call it Aki Nabalu | Supported | S10 "Aki Nabalu" = "the revered place of the dead"; "where their spirits go after death". S12 (summary only) "Grandfather Nabalu". |
| K3 | p3 | A Chinese prince comes for a pearl guarded by a dragon | Supported | S10: he "killed the dragon and seized the pearl". |
| K4 | p4 | She shows him the forest; he learns the language and ways | Not found | Retelling detail. |
| K5 | p4 | He hears the villagers play the sompoton | Not found | Retelling detail. The sompoton itself is supported (T13). |
| K6 | p5 | They fall in love and marry | Supported | S10 "He later married a local Kadazan woman." |
| K7 | p5 | She wears a sinuangga, he wears a siga | Variant | Both costumes are real (T14, T15). The sinuangga is the **Penampang** Kadazan costume; the legend is usually set among Dusun near Kinabalu (Ranau, Kundasang), where dress differs. |
| K8 | p6 | He sails home and **promises to return** | Variant | Sailing home: S10 "abandon her to return to China". The promise is not in any opened source. |
| K9 | p7 | She climbs the mountain every day to watch the sea | Variant | Search results describe her facing the South China Sea to wait; S10 says she went to the mountain to mourn. No opened source says "every day". |
| K10 | p7 | She rests under a great nunuk tree | Not found | Retelling detail. Nunuk is a lowland tree; there is no source linking it to this legend. |
| K11 | p8 | Seasons pass; she keeps waiting | Variant | As K9. |
| K12 | p9 | She becomes still like stone, facing the sea | Supported | S10 "turned to stone by the spirit of the mountain". |
| K13 | p9 | The spirit of the mountain turned her to stone; today people may ask for a sogit if someone disrespects the mountain | Supported | S10 "turned to stone by the spirit of the mountain"; S16 (sogit sought after the 2015 disrespect on the mountain). **Fixed:** the page used to say the villagers made a sogit in the legend, which no version says. |
| K14 | p10 | Some say "Kinabalu" comes from "Cina Balu" (Chinese widow) | Supported | S10 "Kina = China, Balu = Widow"; S12 calls it a disputed folk etymology. Presented as "Some say" on purpose. |
| K15 | p10 | Climbers still treat the mountain with respect | Supported | S16: a ritual was held in 2015 after tourists stripped on the mountain; sogit was sought. |

### 2.4 The Legend of Mount Kinabalu: checkpoint questions

| ID | Question id | Answer | Result | Notes |
|---|---|---|---|---|
| K-Q1 | kin-cp3-q1 | She carried a wakid | Supported | As K1. |
| K-Q2 | kin-cp3-q2 | Villagers respected the mountain because ancestors' spirits rest there | Supported | As K2. |
| K-Q3 | kin-cp6-q1 | Sompoton is made of bamboo and a gourd | Supported | T13. |
| K-Q4 | kin-cp6-q2 | The prince went home to China | Supported | S10 "abandon her to return to China". **Fixed:** this question used to test the promise (K8), which is not in any source. |
| K-Q5 | kin-cp8-q1 | She climbed to watch for his ship | Variant | As K9. |
| K-Q6 | kin-cp8-q2 | She was "faithful" | n/a | Character interpretation. Fits every version (the "widow who waited"). |

### 2.5 Cultural words (`terms.json`)

Pronunciation is our own syllable split for every word and is not sourced (see section 1).

| ID | Word | What the app says | Result | Sources and notes |
|---|---|---|---|---|
| T1 | Kinoingan | Creator; also spelled Kinorohingan; Huminodun's father | Supported | S1, S4, S5. |
| T2 | Suminundu | Kinoingan's wife; "also called Sumundu" | Supported | "Suminundu" (S1, S5) and "Sumundu" (S2, S3, S6). **Fixed:** the variant used to read "Umunsumundu", which no opened source uses. |
| T3 | parai | Rice, the plant and its grain | Supported | S17 (Central Dusun): parai = "rice (plant)". Grain sense and Coastal Kadazan usage need a speaker. |
| T4 | Bambazon | Rice spirit; also Bambaazon / Bambarayon; spirit of Huminodun | Supported | S1, S4, S6, S8. All three spellings found. |
| T5 | Kaamatan | Harvest festival; main days 30–31 May; music, dance, Unduk Ngadau | Supported | S2 "30th – 31st of May"; S4; S3 (festival runs all May). |
| T6 | Bobohizan | Priestess who leads ceremonies; also Bobolian | Supported | S8 "high priestess, a ritual specialist and a spirit medium"; Bobolian is the Bundu Liwan Dusun term (S8, S7). |
| T7 | Magavau | Ceremony to thank and call back the rice spirit after harvest | Supported | S4 (recovers grains carrying the Bambaazon); S7 (honours the padi spirit); S6 (after harvest). |
| T8 | tapai | Fermented rice drink in jars, served at celebrations; adult drink | Supported | S13 "Sabahans store Tapai in jars"; S4. It is rice wine, so "adult drink" is correct. |
| T9 | sumazau | Dance, arms spread like birds, to gongs at Kaamatan and weddings | Supported | S9: "imitates the departure of a bird, specifically an eagle"; Kaamatan and weddings. Variants: sumayau, sazau. |
| T10 | Unduk Ngadau | Pageant honouring Huminodun; from "Runduk Tadau", "the girl crowned by sunlight"; winner chosen for the beauty of heart, mind and body | Supported | S2, word for word. Another explanation: S3, unduk = shoot of a plant (youth), ngadau = sun. **Fixed:** used to say "the crown of the sun". |
| T11 | wakid | Tall back basket of bamboo or rattan with shoulder straps | Supported | S11: split bamboo body, rattan, "a pair of shoulder straps"; carries fruit, firewood, paddy stalks. (Blog source, weaker; check with a museum catalogue.) |
| T12 | Aki Nabalu | Sacred name of the mountain; home of ancestors' spirits; aki = grandfather/ancestor | Supported | S10; S12 (summary only) "Grandfather Nabalu". |
| T13 | sompoton | Mouth organ of bamboo pipes and a dried gourd; played at celebrations | Supported | S14 (JKKN): "made of bamboo and gourd"; played "during traditional ceremonies and celebrations", especially Kaamatan. |
| T14 | sinuangga | Penampang Kadazan women's black costume, gold lace and buttons, silver-coin belt | Supported | S15: gold trimmings, "20 or more gold plated Betawi buttons", silver-dollar belt (himpogot); black fabric, "silk or velvet for ceremonial occasions". |
| T15 | siga | Hand-woven head cloth for men, folded and tied for celebrations | Supported | S16b (The Star 2024): "worn by males during special occasions"; S15: woven square, folded like the peak of Mount Kinabalu. Variants: sigal, sigar. |
| T16 | nunuk | Banyan tree; Nunuk Ragang (red banyan) is where the ancestors first lived | Variant | S18: nunuk = banyan; Nunuk Ragang is the traditional home of the ancestors. "Ragang" may mean "red" (from aragang) **or** "newborn baby". Not all Dusun groups accept this origin story. |
| T17 | sogit | A customary fine or offering given after someone breaks the customs, linked to "cooling down", to make things right and keep the peace | Supported | S16: "a traditional form of penalty as well as fine", for "calming tensions" and "keeping peace"; the 2015 Kinabalu case shows it also covers the spirits. "To cool down" is from news coverage seen in search results (Malay Mail, not opened). **Fixed:** used to say only "offering". |
| T18 | Kinabalu | Highest mountain in Malaysia, about 4,095 m, in Kinabalu Park (UNESCO World Heritage Site) | Supported | S12: "4,095 metres", highest in Malaysia, World Heritage Site. UNESCO listing (S19, page blocked; year 2000 seen in the search listing only). |

### 2.6 Badges and landing page

| ID | Item | Result | Notes |
|---|---|---|---|
| B1–B8 | 8 badge names and descriptions | n/a | They describe app actions ("Finish both stories") and make no cultural claims. |
| L1 | Landing greeting "Kopivosian!" = hello | Supported | S20 (Omniglot, Coastal Kadazan, contributed by Lesley Housten C Kibat and Dr Francis Paul): "Kopivosian" = Hello. |

### 2.7 Known gaps (not counted above)

| Gap | Status |
|---|---|
| KadazanDusun page text (21 pages) | Missing: "translation needed". Needs a fluent speaker or a published KD version. |
| KadazanDusun narration audio | Needs recording by a speaker. |
| Bahasa Melayu text | Written by us; not yet proofread by a native speaker. |
| Pronunciation guides (18 words) | Our own syllable splits; need a speaker. |
| Bobohizan red head-cloth in the pictures | A drawing choice, not from a source (already noted in SOURCES.md). |

## 3. Sources

Each source was opened and read, unless the note says otherwise. Access date for all: 14 December 2026.

| Code | Source | Type |
|---|---|---|
| S1 | Wikipedia, "Huminodun". https://en.wikipedia.org/wiki/Huminodun | Encyclopedia |
| S2 | Sabah State Library, "Kaamatan Festival" (featured article). https://www.library.sabah.gov.my/index.php/en/our-links/featured-articles/kaamatan-festival | State government |
| S3 | Melissa Leong, "Not just a beauty contest", New Straits Times, 1 June 2016. https://nst.com.my/amp/news/2016/06/148966/not-just-beauty-contest | National newspaper |
| S4 | Wikipedia, "Kaamatan". https://en.wikipedia.org/wiki/Kaamatan | Encyclopedia |
| S5 | Wikipedia, "Traditional Sabahan religions". https://en.wikipedia.org/wiki/Traditional_Sabahan_religions | Encyclopedia (partly read) |
| S6 | Stephanie Lee, "Celebrating a princess' loving sacrifice", The Star, 8 May 2023. https://www.thestar.com.my/news/nation/2023/05/08/celebrating-a-princess-loving-sacrifice | National newspaper |
| S7 | Stephanie Lee, "Age-old ritual celebrated virtually", The Star, 2 May 2021. https://www.thestar.com.my/news/nation/2021/05/02/age-old-ritual-celebrated-virtually | National newspaper |
| S8 | Wikipedia, "Bobohizan". https://en.wikipedia.org/wiki/Bobohizan | Encyclopedia |
| S9 | Wikipedia, "Sumazau". https://en.wikipedia.org/wiki/Sumazau | Encyclopedia |
| S10 | Amazing Borneo Tours, "Myths & Legends of Mount Kinabalu", 5 October 2016. https://amazingborneo.com/travel/myths-legends-of-mount-kinabalu | Tourism (weaker) |
| S11 | Info Kraf (Kraftangan-related blog), "Sabah Baskets", 22 October 2017. https://infokraf.blogspot.com/2017/10/sabah-baskets.html | Craft blog (weaker) |
| S12 | Wikipedia, "Mount Kinabalu". https://en.wikipedia.org/wiki/Mount_Kinabalu | Encyclopedia (partly read) |
| S13 | MySabah.com, "Tapai and Lihing, the Rice Wines of Sabah", 2021 (updated 2023). https://www.mysabah.com/wordpress/sabah-wine-tapai-lihing/ | Cultural site |
| S14 | JKKN (National Department for Culture and Arts), Pemetaan Budaya, "Alat Muzik Sompoton". https://pemetaanbudaya.jkkn.gov.my/en/senibudaya/detail/1125 | Federal government |
| S15 | MySabah.com, "10 Most Beautiful Traditional Costumes of Sabah", 26 May 2020. https://www.mysabah.com/wordpress/10-most-beautiful-traditional-costumes-of-sabah/ | Cultural site |
| S16 | Stephanie Lee, "Sabah's decade-old 'sogit' practice transcends race, religion, says Native Court chief", The Star, 24 January 2024. https://www.thestar.com.my/news/nation/2024/01/24/sabah039s-decade-old-039sogit039-practice-transcends-race-religion-says-native-court-chief | National newspaper |
| S16b | A. Geraldine, "Preserving the art of the 'siga'", The Star, 15 January 2024. https://thestar.com.my/news/nation/2024/01/15/preserving-the-art-of-the-siga | National newspaper |
| S17 | Wiktionary, "parai" (Central Dusun entry, citing the Dusun Dictionary). https://en.wiktionary.org/wiki/parai | Dictionary (community) |
| S18 | Wikipedia, "Nunuk Ragang". https://en.wikipedia.org/wiki/Nunuk_Ragang | Encyclopedia |
| S19 | UNESCO World Heritage Centre, "Kinabalu Park" (list entry 1012). https://whc.unesco.org/en/list/1012 | **Not opened** (blocked); inscription year from the search listing only |
| S20 | Omniglot, "Useful phrases in Coastal Kadazan". https://www.omniglot.com/language/phrases/coastalkadazan.htm | Language reference |

Found in searches but **not yet read** (should be checked in the library; they would make the strongest citations):

- J. Pugh-Kitingan, "Enriching the Soundscape and Dancescape of Sabah through Sumazau", *Jurnal Jati* (Universiti Malaya). https://jati.um.edu.my/article/view/15318
- "The Sompoton Mouthorgan of Sabah: Embodying Traditional Knowledge, Reflecting Indigenous Soundscapes", UMS eprints 30371. https://eprints.ums.edu.my/id/eprint/30371/
- "Belief in Bambarayon", UMS eprints 19047. https://eprints.ums.edu.my/id/eprint/19047/
- "Amalan sogit dalam masyarakat Kadazandusun di Kampung Tuarid Liawan, Keningau, Sabah", UMS eprints 32705. https://eprints.ums.edu.my/id/eprint/32705/
- Borneo Post, "Story of Huminodun and meaning of Kaamatan", 1 June 2025 (page blocked automated reading).
- Malay Mail, "The heartbeat of Kaamatan: inside the Kadazandusun's sacred Magavau ceremony", 31 May 2025 (page blocked automated reading).

## 4. Fixes

The student approved these on 14 December 2026. The first six were applied to `content/` (same question ids, so pupils' earlier answers stay linked). The rest are kept on purpose and listed here so the examiner can see them.

| Item | Problem | Fix (status) |
|---|---|---|
| T2 Suminundu | "Umunsumundu" not found in any source | **Applied:** "(also called Sumundu in some tellings)". |
| T10 Unduk Ngadau | "crown of the sun" is close but not the published wording | **Applied:** "The name comes from 'Runduk Tadau', which means 'the girl crowned by sunlight'." (S2) |
| T17 sogit | "offering" is softer than the published meaning | **Applied:** meaning "A customary fine or offering given to make things right and restore peace", explanation mentions "cooling down". English and BM. |
| K13 sogit on Kinabalu page 9 | The villagers' sogit is not in any version of the legend | **Applied:** "The villagers say the spirit of the mountain turned her to stone. Even today, if someone shows disrespect to the mountain, the people may ask for a sogit to make things right." (S10, S16). English and BM. |
| K-Q4 promise quiz | Tested an unsourced detail | **Applied:** "Where did the prince go when the message arrived?" → "Home to China, across the sea" (S10). |
| H-Q4 watching-the-field quiz | Tested an unsourced detail | **Applied:** "Where did Kinoingan lay his daughter's gift?" → "Into the earth" (S6). |
| K8 the prince's promise (page 6 text) | Not in the sources | Kept as a retelling detail; no quiz depends on it now. |
| H10 watching the field (page 6 text) | Not in the sources | Kept as a retelling detail; no quiz depends on it now. |
| K10 nunuk tree on the mountain | Not in the legend | Kept as an illustration detail (the word itself is sourced). |
| K7 sinuangga at the wedding | Penampang costume in a story set near Kinabalu | Kept; the explanation already says groups have their own costumes. Ask the expert. |
| K4, K5, H4 | Small retelling details | Kept as storytelling choices. |

## 5. Next: expert verification

This desk check shows that the content is **based on** published sources. It does not prove that a KadazanDusun community member would accept it. That needs people.

### Who (2–3 reviewers)

1. **A KadazanDusun language teacher.** Primary or secondary schools in Sabah teach Bahasa Kadazandusun, and so do teacher-training institutes such as IPG Kampus Keningau. Checks: spellings, meanings, pronunciation guides, and later the KD translation.
2. **A member of the Kadazandusun Cultural Association (KDCA) Sabah**, for example from its language or culture bureau. Checks: the two legends, Kaamatan, Magavau, Bobohizan, costumes.
3. **A heritage officer from the Sabah Museum** (Jabatan Muzium Sabah), or a researcher at Universiti Malaysia Sabah's Faculty of Social Sciences and Humanities. Checks: the cultural explanations and the sources in section 3.

Optional: a **short survey of 5–10 native speakers** (parents, community members) using the form below, to see whether ordinary speakers recognise the words and story versions.

### How

1. Send each reviewer this document, the review form and a link to the app (or printed story pages).
2. Give them one to two weeks.
3. Record every answer in a new column of the table ("Expert check") with the reviewer's role (not their name unless they agree).
4. Fix anything marked "Wrong". Discuss anything marked "Depends on district" and record which version the app uses.
5. Report the outcome in the FYP report's evaluation chapter.

### Review form

> **Susuyan content review**
>
> Your role (e.g. KD teacher, cultural association member): ______
> District / dialect you know best: ______
> May we name you in the report? Yes / No
>
> For each item, tick one box and add a comment if needed.
>
> | No. | Item (as shown in the app) | Correct | Small change needed | Wrong | Depends on district | Comment |
> |---|---|---|---|---|---|---|
> | 1 | Kinoingan: the creator in KadazanDusun belief | ☐ | ☐ | ☐ | ☐ | |
> | 2 | Suminundu: wife of Kinoingan, mother of Huminodun | ☐ | ☐ | ☐ | ☐ | |
> | 3 | parai: rice (the plant and its grain) | ☐ | ☐ | ☐ | ☐ | |
> | ... | (one row per word: 18 words) | | | | | |
> | 19 | Huminodun story, pages 1–11 (read the printed pages) | ☐ | ☐ | ☐ | ☐ | |
> | 20 | Kinabalu story, pages 1–10 | ☐ | ☐ | ☐ | ☐ | |
> | 21 | Quiz questions and answers (printed list) | ☐ | ☐ | ☐ | ☐ | |
> | 22 | Pronunciation guides (e.g. ki-no-i-ngan) | ☐ | ☐ | ☐ | ☐ | |
>
> Is the story told respectfully and suitably for primary pupils? Yes / Partly / No. Comment: ______
>
> Anything important that is missing? ______
>
> Signature (optional) and date: ______
