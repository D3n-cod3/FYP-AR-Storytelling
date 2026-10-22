# System design update: old (VR) design vs. new modules

This compares the old diagrams in `docs/old-design/Diagrams` with the 9 new modules and the website that has now been built.

Legend:
- ✅ **Keep:** still correct, small wording changes only.
- ✏️ **Change:** same idea, but the steps, names or data differ.
- ➕ **New:** nothing in the old design covers it.
- ❌ **Remove:** not part of the new system.

## Actors

| Old | New | Status |
|---|---|---|
| Pupil | Pupil | ✅ |
| Teacher | Teacher | ✏️ Also takes over the admin jobs that still exist: managing class pupils and reviewing feedback |
| Admin | No separate Admin in the built website | ❓ Your decision (see the question at the end) |

## Use case diagram

| Old use case | New system | Status |
|---|---|---|
| Registration, login and profile management | The same, plus pupils join a class with a code and agree to the consent statement | ✏️ |
| Browse stories / Launch stories | Browse storybooks / Read storybook page by page | ✏️ |
| Explore VR scenes | Explore AR scene: scan a book cover, view the 3D scene, move the character and select items | ✏️ VR→AR (Module 7) |
| Browse cultural encyclopedia / Read cultural content and glossary | Browse the encyclopedia; unlock and collect terms while reading | ✏️ |
| Learn vocabulary (with audio pronunciation) | Becomes "Listen to pronunciation" inside the encyclopedia | ✏️ |
| Submit quiz answers / View own quiz scores | Answer checkpoint quizzes (inside the story) and teacher-assigned quizzes, with instant feedback | ✏️ |
| View own badges, points and leaderboard ranking | View stars, badges and progress ("My Journey"). **No leaderboard.** | ✏️ |
| Assign stories | **Assign quizzes** to a class | ✏️ |
| Review students' quiz results / View student learning reports | Teacher analytics dashboard: charts, individual pupil report, quiz report, CSV export | ✏️ |
| Submit feedback & ratings | Submit feedback / report a problem with a page | ✅ |
| View all submitted feedback / Remove inappropriate feedback | Teacher reviews feedback and sets its status (new / reviewed / resolved) | ✏️ |
| View system dashboard / Monitor user activity | Covered by the teacher dashboard | ✏️ (or ❌ if no Admin) |
| Enable / Disable stories | Not in the built website | ❌ (unless an Admin is kept) |
| — | **Manage class**: create a class, confirm parental consent, reset a pupil's password, delete a pupil or class | ➕ |
| — | **Create and edit quizzes** | ➕ |
| — | **Choose narration language / play narration** (EN / BM / KD) | ➕ Module 8 |
| — | **Upload narration recordings** (teacher) | ➕ Module 8 |
| — | **Answer the SUS questionnaire** / **View SUS results** | ➕ Module 9 / Objective 3 |

## Activity diagrams

| Old diagram | New version | Status |
|---|---|---|
| User Login | Login and registration with a class code, the consent statement and role redirect | ✏️ |
| Pupil Browses, Launches, and Explores VR Story | **Pupil reads storybook**: page by page, term unlock, checkpoint gate | ✏️ |
| *(part of the above)* | **Pupil explores AR scene** (Module 7) | ➕ |
| Pupil Reads Cultural Content and Learns Vocabulary | Pupil explores the encyclopedia: locked and unlocked terms, listen | ✏️ |
| Pupil Submits Quiz Answers and Views Quiz Score | Pupil answers a quiz: checkpoint or teacher quiz, stars, retake rule | ✏️ |
| Teacher Assigns Stories to Pupils | **Teacher creates and assigns a quiz** | ✏️ |
| Teacher Reviews Quiz Results and Student Learning Reports | Teacher views the analytics dashboard and exports reports | ✏️ |
| Feedback Submission and Moderation | Feedback submission and teacher review | ✏️ |
| Admin Manages User Accounts | **Teacher manages class**: consent, reset password, delete | ✏️ |
| Admin Enables or Disables Stories | — | ❌ (unless an Admin is kept) |
| — | **Pupil listens to narration** (choose language, recording or computer voice) | ➕ |
| — | **Pupil earns stars and badges** | ➕ |
| — | **User completes the SUS questionnaire** | ➕ |

## Sequence diagrams

| Old diagram | New version | Status |
|---|---|---|
| User Profile & Authentication | Adds join code and consent | ✏️ |
| Story Library | Library and resume; "teacher assigns story" is replaced by the reader | ✏️ |
| VR Story Explorer | **Storybook Reader** (checkpoints, term unlock) **+ AR Scene Explorer** | ✏️ + ➕ |
| Cultural Encyclopedia | Adds locked/unlocked terms and collecting | ✏️ |
| Language Learning | **Multilingual Narration**: recording, then computer voice, then "not available" | ✏️ |
| Quiz & Assessment | Checkpoint and teacher quizzes, best attempt, stars | ✏️ |
| Progress & Gamification | Stars and badges; no points or leaderboard | ✏️ |
| Admin Dashboard | **Teacher Analytics Dashboard** | ✏️ |
| Feedback & Reporting | Feedback, teacher review and SUS | ✏️ |
| — | **Teacher Quiz Management** (create, assign) | ➕ |
| — | **Class & Consent Management** | ➕ |

## Class diagram and ERD: what changes

| Old | New (matches `susuyan/models.py`) | Status |
|---|---|---|
| ADMIN / TEACHER / PUPIL (3 tables) | One **USER** table with `role` (pupil/teacher), `consent_status` and `class_id` | ✏️ |
| — | **CLASS** (name, join_code, teacher) | ➕ |
| STORY (+ vr_scene_path, story_status) | STORY (titles in EN/BM/KD, cover, page_count) | ✏️ |
| VR_SCENE | **PAGE** (text in 3 languages, image, `ar_scene`) | ✏️ |
| CULTURAL_CONTENT + VOCABULARY | **TERM** (word, pronunciation, meanings, explanation, category, audio) + **PAGE_TERM** | ✏️ merged |
| — | **COLLECTED_TERM** (pupil's unlocked terms) | ➕ |
| QUIZ | QUIZ (kind: checkpoint / teacher, after_page, allow_retake) | ✏️ |
| — | **QUESTION**, **CHOICE** | ➕ |
| STORY_ASSIGNMENT | **QUIZ_ASSIGNMENT** (quiz → class, due date) | ✏️ |
| QUIZ_SUBMISSION | **QUIZ_ATTEMPT** + **ATTEMPT_ANSWER** | ✏️ |
| PROGRESS_RECORD (points, badge_name, leaderboard_rank) | **READING_PROGRESS** (furthest page, checkpoints passed, completed) | ✏️ |
| — | **BADGE**, **USER_BADGE** | ➕ |
| LEARNING_REPORT | Calculated live from the other tables, not stored | ❌ as a table |
| FEEDBACK | FEEDBACK (type, rating, story/page, status, response) | ✅ |
| — | **AUDIO_TRACK** (narration per page and language) | ➕ |
| — | **SUS_RESPONSE** | ➕ |
| — | **AR_SCENE** (planned for Module 7: marker image, 3D model, interactive items) | ➕ planned |
