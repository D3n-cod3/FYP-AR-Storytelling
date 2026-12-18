# Susuyan user testing: 26 December 2026

The testing happens at a family gathering, with relatives as testers. Use this guide alongside the Google Form that `create-susuyan-test-form.gs` builds.

## 1. The Google Form (already made on 18 Dec 2026)

The form and results sheet are already in your Google Drive. They were tested with two practice responses, which were then deleted.

- **Form for testers:** https://docs.google.com/forms/d/e/1FAIpQLSdDSsFEjLwIrh2fx4MQIhUCLvNxZpUAJZQq1RpMLa1e1hKVfA/viewform
- **Results sheet:** in Drive, "Susuyan user testing results (26 Dec 2026)"
- **Form editor:** in Drive, "Susuyan user testing (26 Dec 2026)"

Don't run the script again; it would make a second form. The steps below are kept only as a record of how the form was made.

### How the form was made

1. Open https://script.google.com and click **New project**.
2. Delete the code that's already there. Paste in everything from `create-susuyan-test-form.gs`, then click **Save**.
3. In the function box at the top, choose `createSusuyanTestForm` and click **Run**.
4. Google will ask for permission. Click **Review permissions**, choose your account, then **Advanced → Go to project → Allow**. The script only creates the new form and spreadsheet in your own Drive.
5. Open **Execution log**. It shows three links:
   - **Form to fill in:** the one testers use. Open it on the testing phone or laptop.
   - **Form editor:** use this to change any wording.
   - **Results sheet:** the Google Sheet where every answer lands.

Run the script **only once**. Each run makes another form and sheet.

### What's in the results sheet

| Tab | What it has |
|---|---|
| Form Responses 1 | Every answer, one row per tester, filled in automatically |
| Analysis | For each tester: SUS score (adults), child score (1–5), quiz score before and after, and the change. On the right, a summary with the averages. |
| Answer key | The correct quiz answers the Analysis tab marks against |
| Observation (print) | A paper sheet for ticking tasks as you watch, rows P01–P15 |

To get the data for the thesis, use **File → Download → Microsoft Excel (.xlsx)**.

## 2. How the form flows

1. **Start:** participant code (P01, P02…), then "child or adult?"
2. **Consent:**
   - Under 18: a parent or guardian ticks the consent box and types their name.
   - Adults: they tick the box themselves.
   - Nobody can continue without ticking.
3. **About you:** how well they know KadazanDusun, whether they knew the stories, and which device they used.
4. **Quiz before:** 5 questions from the Huminodun and Kinabalu checkpoint quizzes.
5. **Use Susuyan:** they use the website. Afterwards **you** record how each task went, and pick the child or adult questionnaire.
6. **Questionnaire:**
   - Children: 9 simple 1–5 statements. You read each one aloud.
   - Adults: the standard 10-item SUS, plus 5 questions about the content and AR.
7. **Quiz after:** the same 5 questions as before.
8. **Comments:** what they liked, what confused them, anything wrong in the cultural content, and your own notes.

Keep the form open on the phone while they use Susuyan in another tab, then go back to it. The form keeps their earlier answers.

## 3. Before the day (by 25 Dec)

- [x] Form made and checked with practice responses (done 18 Dec).
- [ ] Log in at https://susuyan.vercel.app as cikgu. Create a class called **Family test 26 Dec** and write down the class code. Testers join with it.
- [ ] Testers' accounts: use the participant code as the display name (P01, P02…), **not real names**.
- [ ] Print 2–3 **AR cards** (https://susuyan.vercel.app/ar/card). Matte paper scans better than glossy.
- [ ] Print the **Observation (print)** tab (File → Print, landscape).
- [ ] Charge every phone. Bring a power bank and make sure you have mobile data in case the house Wi-Fi is slow.
- [ ] Open the AR page on every phone you'll use, and allow the camera once.
- [ ] Tell your supervisor that testing is with relatives instead of SK St John pupils, and why.

## 4. On the day, with each tester (about 25 minutes)

1. **Explain:** "This is a storybook website I made for my final year project. I'm testing the website, not you. There are no wrong answers and you can stop any time."
2. **Form, sections 1–4:** code, consent, about you, quiz before.
3. **Tasks.** Read each one out and let them try first. Help only if they're stuck, and note on the paper sheet that you helped.
   - T1. Sign up or log in as a pupil (class code from step 3)
   - T2. Open a storybook and read 3 pages
   - T3. Change the story language (EN / BM / KD)
   - T4. Listen to the narration
   - T5. Tap a highlighted word to open its word card
   - T6. Answer the checkpoint quiz
   - T7. Find your stars, badges and progress
   - T8. Press AR mode and point the camera at the card
   - T9. Turn a page in the AR book
   - T10. Adults only: log in as cikgu and open the class progress report
4. **Form, sections 5–8:** task results (you), questionnaire (them), quiz after, comments.
5. Thank them.

Tips:
- With young children, let them tap and you read. Note in your notes that you read for them.
- Don't explain the stories while they read. It would push up the "after" quiz score unfairly.
- Even 8–12 testers is enough for a usability test. Aim for a mix of children and adults.

## 5. Privacy

- Children's names are never collected. Only the parent or guardian's name goes in the consent answer.
- Keep the results sheet private (Share → Restricted).
- In the thesis, report only codes and group averages. Don't include photos of children's faces unless the parent agrees.
- After the test, you can delete the "Family test" pupil accounts from the class.

## 6. Reporting it in the thesis

Write this up as it really happened:
- **Participants:** a convenience sample of family members (N children, N adults), tested on 26 December 2026. Testing at SK St John was not possible, so the sample is small and not drawn from the target school. List this as a limitation.
- **Instruments:**
  - The System Usability Scale (Brooke, 1996) for adults.
  - A simplified 5-point smiley-style questionnaire for children.
  - A 5-question knowledge quiz before and after use.
  - Task completion recorded by observation.
- **Results:**
  - Average SUS score, compared with the benchmark of 68 (Sauro & Lewis).
  - Average child score.
  - Quiz scores before and after.
  - The task completion rate for each task (count "Done alone" ÷ testers who tried it).
- **Be careful with the quiz.** A better "after" score shows short-term recall after one session with the stories. It doesn't prove long-term learning, and there was no control group.
- **Content comments:** quote anything testers said about the cultural content. It supports your content-verification section.

The website also has its own built-in SUS page (Module 9). Use the Google Form as the main record on the day so you don't ask the same questions twice. You can mention that the in-app SUS exists.
