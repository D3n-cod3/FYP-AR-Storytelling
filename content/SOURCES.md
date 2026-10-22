# Content sources and verification checklist

The story texts, quiz questions and term explanations in this folder were written as **first drafts** by an AI assistant (Claude), based on widely told versions of the two legends. **Check them against published sources and/or a KadazanDusun cultural expert before submitting or testing with pupils.** Record your sources here so you can cite them in the report.

## The Legend of Huminodun (`stories/huminodun.json`)

What the draft is based on: the commonly told origin story of rice and the Kaamatan festival. In this version, Kinoingan (Kinorohingan) and Suminundu (Umunsumundu) give up their daughter Huminodun during a famine. Rice, and other plants in some versions, grow from her body, and her spirit lives on in the rice as Bambazon. Kaamatan, the Magavau ceremony and the Unduk Ngadau pageant all honour her.

- **Gentle retelling:** the sacrifice is told gently (pages 4–6) as love and giving, without describing harm, so it suits primary pupils. Check that your supervisor is happy with this wording.
- **Plants that grow:** the list differs between versions. Page 7 uses rice, maize, ginger and coconut.

Suggested sources to check:
- [ ] Kadazandusun Cultural Association (KDCA) Sabah: material on Kaamatan and Huminodun
- [ ] Sabah Museum / Sabah State Library publications on KadazanDusun oral literature
- [ ] Your own source: ______________________

## The Legend of Mount Kinabalu (`stories/kinabalu.json`)

What the draft is based on: the widely told "Cina Balu" legend. A Chinese prince comes looking for a dragon's pearl on the mountain, marries a local woman, returns to China and does not come back. She waits on the mountain until she turns to stone. It is combined with the belief that Aki Nabalu is the resting place of the ancestors' spirits.

- **Name of the mountain:** the name's origin is disputed. Many KadazanDusun scholars prefer *Aki Nabalu* ("revered place of the dead") over "Cina Balu". Page 10 says "Some say..." on purpose.
- **The young woman's name:** she is not given a name, because tellings differ.

Suggested sources to check:
- [ ] Sabah Parks: information on Kinabalu Park and the legends
- [ ] Your own source: ______________________

## Needs verification

Each of these needs a spelling and meaning check by a fluent speaker or a published dictionary.

| Term | What to check |
|---|---|
| Kinoingan | Spelling varies (Kinorohingan / Kinoingan) between districts |
| Suminundu | Spelling varies (Suminundu / Umunsumundu) |
| parai | Check this is the right word for the rice plant in your target dialect |
| Bambazon | Spelling varies (Bambazon / Bambaazon / Bambarayon) |
| Magavau | Check the description of the ceremony |
| Bobohizan | Called Bobolian in some areas |
| Unduk Ngadau | The draft translates it as "crown of the sun"; confirm this |
| sinuangga | Confirm the term and that it is a Penampang Kadazan women's costume |
| siga | Confirm the description of the head cloth |
| nunuk | Confirm it means banyan tree; Nunuk Ragang link |
| sogit | Confirm the meaning (customary offering / compensation to restore harmony) |
| tapai | Labelled as an adult drink, which is appropriate for pupils |
| Kopivosian | Greeting used on the landing page; confirm spelling and usage |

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
