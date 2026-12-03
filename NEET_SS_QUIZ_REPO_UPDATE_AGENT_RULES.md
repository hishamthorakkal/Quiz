# NEET-SS Paediatrics Interactive Quiz — Repository Update Instructions

## Purpose

This repository hosts an interactive NEET-SS + ICP Paediatrics quiz application.

New study-day source files will be provided regularly. Each source file contains MCQ questions, answer keys, and detailed explanations similar to the existing Day 4 source material.

Whenever a new daily source file is provided, update the repository by adding that day as a separate quiz module without modifying or breaking previously completed days.

The expected workflow is:

**Source file → extract questions/answers/explanations → create day folder → divide into quiz sets → update day selector → test → commit → push**

---

# 1. Repository Structure

Keep each study day in a completely separate folder.

Expected structure:

```text
/
├── index.html
├── README.md
├── Day4/
│   ├── index.html
│   ├── quiz1.html
│   ├── quiz2.html
│   ├── quiz3.html
│   ├── quiz4.html
│   └── quiz5.html
├── Day5/
│   ├── index.html
│   ├── quiz1.html
│   ├── quiz2.html
│   ├── quiz3.html
│   ├── quiz4.html
│   └── quiz5.html
├── Day6/
│   └── ...
└── ...
```

Do not mix files from multiple days inside the same folder.

The root `index.html` is only the **Day Selection** page.

Each `DayN/index.html` is only the **Quiz Set Selection** page for that day.

Each `quizN.html` contains one independent interactive quiz.

---

# 2. Source File Handling

A new file will normally be provided for a specific study day.

Examples:

```text
Day_5_xxxxx.docx
Day_6_xxxxx.docx
Day_7_xxxxx.docx
```

The source file may contain:

- Study notes
- Definitions
- Clinical cases
- Exam pearls
- Exam traps
- MCQs
- Answer key
- Detailed explanations

For quiz generation, use the questions, answer key, and explanations from the supplied source file.

Do not silently replace source questions with newly generated questions.

Do not change the intended correct answer unless the source itself is internally inconsistent.

If the source contains an obvious inconsistency between a question, answer key, and explanation:

1. Do not guess silently.
2. Record the conflict.
3. Prefer the detailed explanation only when it clearly resolves the conflict.
4. Add the conflict to the update summary.

---

# 3. Question Extraction

Identify the MCQ section in the source document.

For every question extract:

```json
{
  "num": 1,
  "level": "Basic",
  "question": "Question text",
  "options": [
    "Option A",
    "Option B",
    "Option C",
    "Option D"
  ],
  "answer": 0,
  "explanation": "Detailed explanation",
  "pearl": "Exam pearl if available"
}
```

Answer index convention:

```text
A = 0
B = 1
C = 2
D = 3
```

Preserve:

- Clinical values
- Gestational ages
- Drug doses
- Units
- Symbols
- Percentages
- Correct medical terminology
- Question difficulty labels

Clean only formatting artifacts such as:

- broken line wrapping
- duplicated headers/footers
- page numbers
- malformed spacing
- stray document conversion characters

Do not simplify medical wording merely for convenience.

---

# 4. Number of Questions Per Quiz Set

Applies to every learning-mode test: daily study portals and cumulative mocks.
(Grand Mocks use the official exam sections instead — see §34–36.)

## 4.1 Rule

```text
Default            : 5 sets × 15 questions (75 questions)
More questions     : keep 5 sets and grow each set, up to 20 questions per set (100 questions)
Even more questions: add more sets so that no set exceeds 20 questions
Fewer questions    : sets of at most 15 questions
Balance            : all sets as equal as possible — sizes may differ by at most 1
Order              : contiguous source order (Set 1 = first questions); larger sets come first
```

Number of sets for N questions:

| Total questions (N) | Number of sets | Questions per set |
|---|---|---|
| 1 – 75 | ⌈N ÷ 15⌉ | ≤ 15 |
| 76 – 100 | 5 | 16 – 20 |
| 101 and above | ⌈N ÷ 20⌉ | ≤ 20 |

Then divide N as evenly as possible across the sets (each set gets ⌊N ÷ sets⌋ or ⌊N ÷ sets⌋ + 1).

## 4.2 Examples

| Questions | Sets | Sizes |
|---|---|---|
| 50 | 4 | 13, 13, 12, 12 |
| 60 | 4 | 15, 15, 15, 15 |
| 75 | 5 | 15, 15, 15, 15, 15 |
| 80 | 5 | 16, 16, 16, 16, 16 |
| 90 | 5 | 18, 18, 18, 18, 18 |
| 100 | 5 | 20, 20, 20, 20, 20 |
| 101 | 6 | 17, 17, 17, 17, 17, 16 |
| 120 | 6 | 20 × 6 |
| 150 | 8 | 19, 19, 19, 19, 19, 19, 18, 18 |
| 200 | 10 | 20 × 10 |

Example ranges for 90 questions:

```text
Quiz Set 1 → Q1–18
Quiz Set 2 → Q19–36
Quiz Set 3 → Q37–54
Quiz Set 4 → Q55–72
Quiz Set 5 → Q73–90
```

## 4.3 Requirements

- Never drop or duplicate questions to make sets equal.
- Sets must be contiguous: each set starts immediately after the previous one ends.
- The build applies this automatically: `tools/docx_parse.py → set_sizes()` / `split_sets()`, used by `tools/build_day.py`.
- Show each set's real question range and count on the quiz-set page (e.g. "Questions 19–36 · 18 MCQs").

---

# 5. Root Day Selection Page

The repository root:

```text
/index.html
```

must display the available study days.

Example:

```text
Day 4
Prematurity + ELBW/VLBW + Thermoregulation + Apnea of Prematurity
[Open Day 4]

Day 5
Topic name from source document
[Open Day 5]
```

Day cards should be shown in ascending numerical order.

The link format must be:

```text
Day4/index.html
Day5/index.html
Day6/index.html
```

Do not place quiz-set links directly on the root page.

Navigation must always follow:

```text
Day Selection
      ↓
Quiz Set Selection
      ↓
Interactive Quiz
```

---

# 6. Day Quiz Selection Page

Each day must have:

```text
DayN/index.html
```

It should show:

- Day number
- Main topic/title
- Number of questions
- Number of quiz sets
- Each quiz set
- Question range for each set

Example:

```text
Day 5 — Quiz Sets

Quiz Set 1
Questions 1–15
[Start Quiz Set 1]

Quiz Set 2
Questions 16–30
[Start Quiz Set 2]
```

Include:

```text
← Back to Day List
```

which links to:

```text
../index.html
```

---

# 7. Quiz Behaviour

Each quiz must show one question at a time.

Required interaction:

1. Display question.
2. Display four options.
3. User selects one option.
4. User clicks **Submit Answer**.
5. Immediately evaluate the answer.

If correct:

- selected answer turns green
- show `Correct (+4)`
- show explanation
- show exam pearl if available

If incorrect:

- selected answer turns red
- correct answer turns green
- show `Incorrect (-1)`
- explicitly display the correct answer
- show explanation
- show exam pearl if available

Then show:

```text
Next Question
```

Do not automatically advance before the learner can read the explanation.

---

# 8. NEET-SS Marking

Use:

```text
Correct answer = +4
Wrong answer   = -1
Unanswered     = 0
```

Live display should include:

```text
Question X / 15
Score
Correct count
Wrong count
Progress bar
```

Do not use percentage-based scoring during the quiz.

---

# 9. Finish Quiz Early

Every quiz must contain:

```text
Finish Quiz
```

The user can end the current quiz set at any time.

Before ending, show a confirmation such as:

```text
You have attempted 8 questions.
Finish the quiz now?
```

The final report must calculate results using only attempted questions.

Do not mark unseen questions as wrong.

---

# 10. No Jump-to-Question Feature

Do not include:

- Start from Question N
- Jump to Question
- Question dropdown
- direct question navigation

The learner should proceed sequentially within each quiz set (set sizes per §4).

---

# 11. No Login or Email

Do not request:

- Email
- Username
- Password
- Candidate login

No backend is required.

The quiz should work as a lightweight static website.

It should preferably function when opened locally from disk and when hosted through:

- GitHub Pages
- Netlify
- Cloudflare Pages
- Vercel
- any standard static web server

Avoid unnecessary external JavaScript dependencies.

---

# 12. Final Result Page

At completion, display:

```text
Quiz Set
Attempted questions
Correct
Wrong
Score
Maximum possible score for attempted questions
Percentage
Time taken
```

Example:

```text
Quiz Set 2 Result

Attempted: 15
Correct: 11
Wrong: 4
Score: 40 / 60
Percentage: 66.67%
Time: 12m 41s
```

Calculation:

```text
score = correct × 4 - wrong
maximum = attempted × 4
percentage = score / maximum × 100
```

If attempted count is zero:

```text
percentage = 0
```

---

# 13. Wrong-Answer Review

At the end, show only incorrectly answered questions.

For every wrong question display:

```text
Question number
Question
User answer
Correct answer
Explanation
Exam pearl
```

Example:

```text
Q24. Previously stable preterm infant develops new apnea...

Your answer:
B. Increase caffeine

Correct answer:
A. Evaluate for NEC/sepsis

Explanation:
...

Exam pearl:
New or changing apnea in a preterm infant should trigger evaluation for secondary causes.
```

If there are no wrong answers:

```text
No wrong answers.
```

---

# 14. Downloadable Wrong-Answer Report

Provide:

```text
Download Word
Print / Save PDF
```

The Word report should contain only:

- quiz information
- final score
- wrong-answer questions
- user's answer
- correct answer
- explanation
- exam pearl

Use the browser print dialog for PDF generation where possible.

Avoid heavy client-side PDF libraries unless absolutely required.

---

# 15. Report File Naming

Downloaded reports must use:

```text
Day{N}_QuizSet{S}_Q{START}-{END}_{YYYYMMDD_HHMMSS}_Wrong_Answers
```

Examples:

```text
Day4_QuizSet1_Q1-15_20261002_194530_Wrong_Answers.doc
Day5_QuizSet3_Q31-45_20261004_083512_Wrong_Answers.doc
```

For printable PDF reports, set the document title to the same generated base name so the browser can suggest it when saving.

Timestamp must be generated at download/report time.

---

# 16. UI Requirements

Keep the UI simple, fast, and mobile-friendly.

Use a consistent visual style across every day.

Recommended visual behaviour:

### Correct
Green background/border.

### Wrong
Red background/border.

### Explanation
Neutral light background.

### Exam Pearl
Highlighted box.

### Navigation
Clear buttons:

```text
Quiz Sets
Finish Quiz
Submit Answer
Next Question
Back to Day List
```

Do not overload the interface.

---

# 17. Preserve Existing Days

When adding a new day:

DO NOT modify previously working quiz content unless explicitly requested.

For example, when adding Day 8:

Do not regenerate:

```text
Day4/
Day5/
Day6/
Day7/
```

Only:

1. create `Day8/`
2. update the root day selector
3. update documentation if needed

Changes to shared styling/navigation should be made carefully and tested against existing days.

---

# 18. Validation Before Commit

Before committing, verify all of the following.

## Question integrity

Check:

```text
Total source MCQ count == total generated MCQ count
```

Verify:

- no duplicated questions
- no missing questions
- options A–D preserved
- correct answer mapping preserved
- explanation mapped to the correct question
- question numbering preserved

## Quiz-set integrity

Verify:

```text
Set 1 ends immediately before Set 2 starts
```

There must be no gaps or overlaps.

Example:

```text
Q1–15
Q16–30
Q31–45
```

Correct.

Incorrect:

```text
Q1–15
Q15–30
```

because Q15 is duplicated.

## Functional validation

Test at minimum:

- first question of every quiz set
- last question of every quiz set
- one correct answer
- one wrong answer
- score calculation
- finish-early action
- final wrong-answer review
- Word report download
- Print / Save PDF
- Back to Quiz Sets
- Back to Day List

---

# 19. Lightweight Requirement

The quiz pages must load reliably.

Prefer:

```text
HTML
CSS
Vanilla JavaScript
```

Avoid adding frameworks unless there is a clear requirement.

Do not require:

```text
React
Angular
Vue
Node runtime
database
server backend
login service
email service
```

for the current application.

If the repository already uses a framework, follow the existing architecture rather than introducing a second architecture.

---

# 20. Git Workflow

Before making changes:

```bash
git status
git branch --show-current
git pull --rebase
```

Inspect the existing repository structure before creating files.

Do not overwrite unrelated local changes.

If the working tree contains user changes:

- preserve them
- do not reset them
- do not run destructive Git commands

Never use destructive commands such as:

```bash
git reset --hard
git clean -fd
```

unless explicitly instructed.

---

# 21. Branch Behaviour

If repository policy allows direct commits to the current branch, use the current branch.

If the repository normally uses feature branches, create:

```text
quiz/day-N
```

Example:

```bash
git checkout -b quiz/day-5
```

Follow existing repository contribution rules if they differ.

---

# 22. Commit Message

Use a clear commit message.

Examples:

```text
feat(quiz): add Day 5 interactive MCQ sets
```

```text
feat(quiz): add Day 6 NEET-SS paediatrics quizzes
```

If updating an existing day:

```text
fix(quiz): correct Day 5 answer explanations
```

---

# 23. Push Changes

After validation:

```bash
git status
git diff --check
git diff
```

Then:

```bash
git add <only relevant files>
git commit -m "feat(quiz): add Day N interactive MCQ sets"
git push
```

If working on a newly created branch:

```bash
git push -u origin quiz/day-N
```

Do not stage unrelated files.

---

# 24. Post-Push Verification

After pushing:

1. Confirm the remote push succeeded.
2. If GitHub Pages or another static deployment is configured, verify deployment status where possible.
3. Verify the root Day Selection page includes the newly added day.
4. Verify the new day page opens.
5. Verify all quiz-set links work.

---

# 25. Update Summary

After completing the repository update, return a concise summary in this format:

```text
Day added:
Day 5

Topic:
[topic]

Questions imported:
75

Quiz sets:
5

Ranges:
Set 1: Q1–15
Set 2: Q16–30
Set 3: Q31–45
Set 4: Q46–60
Set 5: Q61–75

Files added:
Day5/index.html
Day5/quiz1.html
Day5/quiz2.html
Day5/quiz3.html
Day5/quiz4.html
Day5/quiz5.html

Root navigation:
Updated

Validation:
Passed

Commit:
<commit hash>

Pushed:
Yes

Remote branch:
<branch>
```

If something fails, state exactly what failed.

Do not claim a successful push unless the Git command actually succeeded.

---

# 26. Handling Future Daily Updates

When a new source document is supplied, determine the day number and topic from the document itself.

Then perform:

```text
1. Read source document
2. Identify MCQ section
3. Identify answer key
4. Identify detailed explanations
5. Cross-check question-to-answer mapping
6. Extract all questions
7. Create DayN folder
8. Split questions into quiz sets per §4 (default 5 × 15, up to 20 per set, sizes within ±1)
9. Generate DayN/index.html
10. Generate quiz pages
11. Update root index.html
12. Validate question counts
13. Test quiz functionality
14. Review git diff
15. Commit
16. Push
17. Report results
```

Do not ask the user to manually repeat information already available in the supplied source file or repository.

---

# 27. Important Medical Content Rule

The source material is exam-preparation content.

Do not casually alter:

- medication dosages
- gestational-age thresholds
- diagnostic criteria
- temperature ranges
- laboratory values
- clinical sequencing
- guideline statements

If there appears to be a medical-content error, report it separately instead of silently rewriting it.

The primary task during repository update is faithful transformation of the supplied study material into the interactive quiz format.

---

# 28. Existing Application Behaviour Is the Reference

Before implementing a new day, inspect the most recently completed working day in the repository.

Use it as the UI/behaviour template.

For example:

```text
Day4/
```

should be treated as the initial reference implementation.

Future days must maintain the same:

- navigation
- scoring
- colors
- feedback behaviour
- report structure
- naming format
- mobile responsiveness

unless the user explicitly requests a UI or functional change.

---

# 29. Do Not Introduce These Features Unless Requested

Do not add:

- email collection
- automatic email reports
- Google Sheets submission
- authentication
- leaderboard
- central score storage
- start-from-question field
- question jumping
- backend server
- cloud database

The current design intentionally remains a lightweight static quiz application.

---

# 30. Final Objective

The repository should evolve into:

```text
NEET-SS + ICP Paediatrics
    ↓
Day Selection
    ↓
Day Quiz Set Selection
    ↓
Interactive Quiz Set (15–20 questions, §4)
    ↓
Immediate Learning Feedback
    ↓
Final Wrong-Answer Review
    ↓
Word / PDF Revision Report
```

Every new source study-day document should be transformed into this structure, committed, and pushed while preserving all previously completed days.


---

# Mock Tests — Repository Rules

## 31. Separate Mock Section

Add a separate **Mock Tests** area alongside the normal study-day navigation.

Preferred structure:

```text
/
├── index.html
├── Day4/
├── Day5/
├── Day6/
├── Mock/
│   ├── index.html
│   ├── Day1-5/
│   ├── Day1-11/
│   ├── GrandMockTest1/
│   └── GrandMockTest2/
└── ...
```

The main application must clearly separate:

```text
Study Days
Mock Tests
```

The user will provide the mock name together with the source question file.

Examples:

```text
Day1-5
Day1-11
GrandMockTest 1
GrandMockTest 2
```

Use the supplied mock name as the visible label.

Do not invent a different mock name.

---

## 32. Mock List Page

`Mock/index.html` must list mock tests separately from daily study material.

Prefer two groups:

```text
Cumulative Mocks

Day1-5
Day1-11
Day1-20
...

Grand Mocks

GrandMockTest 1
GrandMockTest 2
...
```

Each mock must have its own folder.

Example:

```text
Mock/
├── index.html
├── Day1-5/
│   ├── index.html
│   ├── quiz1.html
│   ├── quiz2.html
│   └── ...
├── Day1-11/
│   └── ...
└── GrandMockTest1/
    └── index.html
```

---

## 33. Regular/Cumulative Mock Behaviour

Mocks such as:

```text
Day1-5
Day1-11
Day1-20
RevisionMock1
```

should use the existing **quiz-set learning model** with set sizes per §4.

Example for 75 questions:

```text
Quiz Set 1 → Q1–15
Quiz Set 2 → Q16–30
Quiz Set 3 → Q31–45
Quiz Set 4 → Q46–60
Quiz Set 5 → Q61–75
```

Regular mocks must retain:

- one question at a time
- +4 correct
- -1 wrong
- 0 unattempted
- immediate answer validation
- correct option shown in green
- wrong selected option shown in red
- explanation immediately after submission
- exam pearl when available
- sequential question flow
- Finish Quiz option
- final score
- wrong-answer review
- Word wrong-answer report
- Print / Save PDF

Do not add:

- email
- login
- backend
- question jumping
- start-from-question controls

Regular mock report filename example:

```text
Mock_Day1-5_QuizSet2_Q16-30_20261003_091522_Wrong_Answers.doc
```

---

## 34. Grand Mock Detection

Treat the source as a Grand Mock when the supplied mock name clearly identifies it as one.

Examples:

```text
GrandMockTest 1
GrandMockTest 2
Grand Mock Test 3
```

Grand Mocks must use **exam simulation mode**, not the normal quiz-set learning-mode behavior.

Before implementing any Grand Mock, verify the latest available official NBEMS NEET-SS examination pattern.

Priority sources:

```text
1. Latest official NBEMS NEET-SS Information Bulletin
2. Latest official NBEMS NEET-SS notice
3. Official NBEMS examination page
```

Do not assume the pattern is unchanged from previous years.

At the time these rules were written, the latest officially verified pattern available was:

```text
Total questions: 150
Total duration: 150 minutes

Section A: 50 questions / 50 minutes
Section B: 50 questions / 50 minutes
Section C: 50 questions / 50 minutes

Correct: +4
Incorrect: -1
Unattempted: 0
```

This is a reference only.

If NBEMS changes the pattern later, use the latest official pattern.

Record the verified pattern and source year in the repository update summary.

---

## 35. Grand Mock Instructions Screen

Before the exam starts, show an exam instructions page.

Display at least:

```text
Grand Mock name
Total number of questions
Total duration
Number of sections
Questions per section
Time per section
Correct = +4
Incorrect = -1
Unattempted = 0
Section locking rule
Answer-editing rule
Final validation rule
```

The timer must NOT start until the candidate clicks:

```text
Start Grand Mock
```

---

## 36. Grand Mock Section Timer

Grand Mock sections must be strictly time-bound.

For the currently verified reference pattern:

```text
Section A
50 Questions
50 Minutes

Section B
50 Questions
50 Minutes

Section C
50 Questions
50 Minutes
```

Display the current section and remaining time prominently.

Example:

```text
GrandMockTest 1
Section A
Question 18 / 50
Time Remaining: 32:14
```

The section timer must count down continuously.

Do not provide a pause button.

---

## 37. Timer Persistence

Do not implement the timer as a simple in-memory decrementing counter.

Persist an absolute section deadline.

Concept:

```text
sectionEndTime = sectionStartTime + sectionDuration
```

On reload:

```text
remainingTime = sectionEndTime - currentTime
```

Store exam state using `localStorage` or an equivalent lightweight browser mechanism.

Persist at minimum:

```text
Grand Mock name
active section
section end timestamp
answers
review flags
locked sections
final-submission state
```

Refreshing the browser must not reset the timer or give extra time.

If the stored deadline has already passed:

- immediately lock the section
- proceed according to exam rules

---

## 38. Answer Editing During Active Section

While a section is active, the candidate must be able to:

- select an answer
- change an answer
- clear an answer
- navigate forward within the active section
- navigate backward within the active section
- revisit any question within the active section
- optionally mark a question for review

The candidate's final selection at section lock is the recorded answer.

Example:

```text
Q12:
First choice = B
Changed later = D
Section locks

Recorded response = D
```

Do not score intermediate selections.

---

## 39. Clear Response

Grand Mock questions must provide:

```text
Clear Response
```

While the section is active, this changes the question to:

```text
Unattempted
```

The candidate may select another answer afterward.

Clear Response must be disabled once the section is locked.

---

## 40. Grand Mock Navigation Palette

Provide a question palette for the currently active section.

Recommended statuses:

```text
Not Visited
Not Answered
Answered
Marked for Review
Answered & Marked for Review
```

The candidate may click question numbers only inside the current active section.

Do not allow access to:

- future sections
- previously locked sections

---

## 41. No Immediate Correctness Feedback in Grand Mock

Grand Mock is exam mode.

During the exam, DO NOT show:

- correct/incorrect status
- green correctness highlight
- red wrong-answer highlight
- correct answer
- explanation
- exam pearl
- running correct count
- running wrong count
- running marks obtained

The candidate should only see response status.

Complete answer validation happens only after final exam submission.

---

## 42. Section Submission and Locking

A section must lock when either:

```text
1. section time reaches 00:00
```

or, if practice-mode early submission is implemented:

```text
2. candidate explicitly submits the section
```

Before voluntary section submission, show a confirmation such as:

```text
Submit Section A?

You still have 18 minutes remaining.

Once submitted, answers in this section cannot be changed.

[Cancel] [Submit Section]
```

After lock:

- answers cannot be edited
- responses cannot be cleared
- the section cannot be reopened
- navigation back into that section is blocked
- its final answers remain stored

This is mandatory.

---

## 43. Section Transition

Follow the latest verified official NBEMS section-transition rules.

Under the currently verified reference pattern:

- each section is time-bound
- candidates cannot review or modify a section after its allotted time ends
- the next section starts after the previous section completes
- previous sections remain locked

Do not allow unrestricted movement across sections.

If official rules change, update this behavior accordingly.

---

## 44. Grand Mock Final Submission

After the final section is completed:

- lock the entire exam
- calculate the final result
- validate all answers
- show answer correctness
- show explanations
- allow post-exam review

No answers may be modified after final submission.

The final exam can complete by:

```text
final section timeout
```

or:

```text
explicit final section submission
```

---

## 45. Grand Mock Final Result

Display:

```text
Grand Mock name
Total questions
Attempted
Unattempted
Correct
Wrong
Score
Maximum score
Percentage
Total elapsed exam time
Section-wise performance
```

With a 150-question +4/-1 scheme:

```text
Maximum = 600
Score = correct × 4 - wrong
```

Unattempted questions score zero.

If the official marking scheme changes, use the verified current scheme instead.

---

## 46. Section-wise Performance

Show a separate result for each exam section.

Example:

```text
Section A
Correct: 34
Wrong: 10
Unattempted: 6
Score: 126 / 200

Section B
Correct: 37
Wrong: 8
Unattempted: 5
Score: 140 / 200

Section C
Correct: 32
Wrong: 12
Unattempted: 6
Score: 116 / 200

Overall
382 / 600
```

Use actual section counts and marks from the verified official pattern.

---

## 47. Grand Mock Final Review

Only after full exam completion should answer explanations become visible.

For every question show:

```text
Question
Candidate response
Correct response
Status: Correct / Wrong / Unattempted
Explanation
Exam pearl
```

Provide review filters:

```text
All
Wrong
Correct
Unattempted
Marked for Review
```

At minimum, the `Wrong` filter is mandatory.

---

## 48. Grand Mock Wrong-Answer Report

Provide:

```text
Download Wrong Answers
Print / Save PDF
```

Report must include:

```text
Grand Mock name
Overall score
Section-wise scores
Wrong questions
Candidate answer
Correct answer
Explanation
Exam pearl
```

Optionally include unattempted questions in a separate section.

Filename example:

```text
GrandMockTest1_20261003_114233_Wrong_Answers.doc
```

Preserve the supplied Grand Mock name in a filesystem-safe form.

---

## 49. Grand Mock UI

Grand Mock pages should look like an exam interface rather than a daily-study card.

Recommended layout:

```text
------------------------------------------------
GrandMockTest 1
Section A                       Time: 42:17
------------------------------------------------

Question 18 of 50

Question text...

A. ...
B. ...
C. ...
D. ...

[Clear Response]
[Mark for Review & Next]
[Save & Next]

Question Palette
01 02 03 04 05 ...
------------------------------------------------
```

Timer must remain visible.

During the exam, status colors should represent navigation state, not correctness.

Correctness colors are allowed only after final submission.

---

## 50. Grand Mock Question Source Integrity

Use the supplied Grand Mock source file as the source of truth.

Extract:

- questions
- four options
- answer key
- detailed explanations
- exam pearls when present
- question category/difficulty metadata when supplied

Do not reveal answer explanations before exam completion.

Validate:

```text
source MCQ count == generated Grand Mock MCQ count
```

If the current verified official pattern requires 150 questions but the supplied source contains fewer than 150 valid questions:

- do not invent the missing questions
- report the mismatch
- do not label an incomplete test as an exact NEET-SS Grand Mock

---

## 51. Mock Naming

Use the exact supplied mock name as the display name.

Examples:

```text
Day1-5
Day1-11
GrandMockTest 1
```

Safe folder names may remove spaces:

```text
GrandMockTest 1 → GrandMockTest1
Day1-5 → Day1-5
```

Do not replace a supplied name with generic names such as:

```text
Mock 1
Mock 2
```

unless explicitly requested.

---

## 52. Mock Repository Update Workflow

When a mock source file is supplied:

```text
1. Read the mock name provided by the user.
2. Read the source file.
3. Determine Regular Mock vs Grand Mock.
4. Extract MCQs, answer key and explanations.
5. Validate question count and mapping.
6. Create Mock/<MockName>/.
7. Generate the appropriate UI.
8. Update Mock/index.html.
9. Update root navigation if required.
10. Test navigation.
11. Test scoring.
12. If Grand Mock, verify the latest official NBEMS pattern.
13. If Grand Mock, test timers.
14. If Grand Mock, test answer editing before lock.
15. If Grand Mock, test section locking.
16. If Grand Mock, test reload/timer persistence.
17. Test final answer validation.
18. Test wrong-answer reports.
19. Review git diff.
20. Commit.
21. Push.
22. Return a concise update summary.
```

---

## 53. Additional Grand Mock Validation Checklist

Before committing a Grand Mock:

```text
[ ] Exam timer starts only after Start Grand Mock
[ ] Correct official pattern was verified
[ ] Section timer displays correctly
[ ] Active section questions can be revisited
[ ] Answers can be changed before lock
[ ] Clear Response works
[ ] Mark for Review works if implemented
[ ] Future section cannot be opened
[ ] Locked previous section cannot be reopened
[ ] Refresh does not reset time
[ ] Timeout locks section automatically
[ ] No correctness feedback appears during exam
[ ] Section submission permanently locks section
[ ] Final section completion locks the entire exam
[ ] Final scoring is correct
[ ] Section-wise scoring is correct
[ ] Explanations appear only after final submission
[ ] Wrong-answer filter works
[ ] Wrong-answer Word report works
[ ] Print / Save PDF works
```

Do not commit a Grand Mock with known timer, state-persistence, scoring, or section-lock defects.

---

## 54. Updated Application Objective

The application should evolve into:

```text
NEET-SS + ICP Paediatrics
│
├── Study Days
│   ├── Day 4
│   │   └── learning quiz sets (§4 sizes)
│   ├── Day 5
│   │   └── learning quiz sets (§4 sizes)
│   └── ...
│
└── Mock Tests
    │
    ├── Cumulative Mocks
    │   ├── Day1-5
    │   │   └── learning quiz sets (§4 sizes)
    │   ├── Day1-11
    │   │   └── learning quiz sets (§4 sizes)
    │   └── ...
    │
    └── Grand Mocks
        ├── GrandMockTest 1
        │   └── Full NEET-SS exam simulation
        ├── GrandMockTest 2
        │   └── Full NEET-SS exam simulation
        └── ...
```

Daily quizzes and cumulative mocks are **Learning Mode**.

Grand Mock Tests are **Exam Simulation Mode**.

Do not mix their answer-feedback behavior.


---

## 55. Grand Mock — Previous Question and Answer Change

Grand Mock Tests must explicitly support going back to earlier questions within the currently active section.

While the section timer is still running and the section has not been submitted, the candidate must be able to:

```text
Previous Question
Next Question
Click any question number in the active-section palette
```

The candidate may revisit any question in the current section and change the selected answer.

Example:

```text
Q8 → selected B

Candidate moves to Q9, Q10, Q11

Candidate returns to Q8

Candidate changes B → D

Section is still active

Final recorded answer for Q8 = D
```

There is no penalty for changing an answer before section lock.

Only the **last selected option at the moment the section locks** is used for scoring.

---

## 56. Grand Mock — Explicit Navigation Controls

Each question in Grand Mock exam mode should provide clear navigation controls such as:

```text
[Previous]
[Clear Response]
[Mark for Review & Next]
[Save & Next]
```

Rules:

- `Previous` moves to the preceding question in the current active section.
- `Save & Next` stores the current selection and moves forward.
- Selecting an option should also be auto-saved immediately so navigation does not lose the response.
- Returning to a previously answered question must display the candidate's current saved selection.
- The candidate can replace that selection with another option.
- `Clear Response` removes the saved selection and makes the question unattempted.
- The question palette may also be used to revisit any question in the current section.

Do not force the candidate to answer questions sequentially in Grand Mock mode.

---

## 57. Grand Mock — Editing Window

Answer editing remains available until the first of these events occurs:

```text
1. Section timer reaches 00:00
2. Candidate confirms Submit Section
```

Before either event:

```text
Previous questions = editable
Current question = editable
Unanswered questions = accessible
Marked questions = editable
Answered questions = editable
```

After section lock:

```text
Previous questions in that section = read-only / inaccessible during exam
Selections = permanently locked
Clear Response = disabled
Question palette for locked section = disabled
```

A locked section must never become editable again during the same Grand Mock attempt.

---

## 58. Grand Mock — Important Navigation Distinction

There are two different meanings of "go back":

### Allowed

Going back to an earlier question **inside the currently active section**.

Example:

```text
Section B is active.

Q73 → Q72 → change answer → Q80
```

This must be supported.

### Not Allowed After Lock

Going back to a question in an already completed/locked section.

Example:

```text
Section A time has ended.
Section B is active.

Candidate tries to return to Q20 in Section A.
```

This must be blocked if the verified official NEET-SS pattern uses time-bound locked sections.

Always follow the latest verified official NBEMS rules if section navigation policy changes in the future.

---

## 59. Grand Mock — Validation Test for Answer Changes

Before committing any Grand Mock, test this sequence:

```text
1. Open Q1.
2. Select A.
3. Click Save & Next.
4. Navigate forward several questions.
5. Click Previous or palette Q1.
6. Verify A is still selected.
7. Change Q1 to C.
8. Navigate away.
9. Return to Q1.
10. Verify C is selected.
11. Allow section to lock.
12. Confirm C is the final stored response.
13. Confirm Q1 can no longer be edited.
```

This test must pass before the Grand Mock is considered complete.


---

# 60. Canonical Repository Folder Structure — FINAL

Use the following structure as the canonical repository layout from now on.

The original source documents must be preserved inside a dedicated `source/` folder for each Day or Mock.

Generated quiz files must remain outside `source/`.

```text
/
├── index.html
├── README.md
│
├── Day4/
│   ├── source/
│   │   └── Day_4_Prematurity_ELBW_VLBW_Thermoregulation_Apnea.docx
│   ├── index.html
│   ├── quiz1.html
│   ├── quiz2.html
│   ├── quiz3.html
│   ├── quiz4.html
│   └── quiz5.html
│
├── Day5/
│   ├── source/
│   │   └── Day_5_<Topic>.docx
│   ├── index.html
│   ├── quiz1.html
│   ├── quiz2.html
│   └── ...
│
├── Day6/
│   ├── source/
│   │   └── Day_6_<Topic>.docx
│   └── ...
│
└── Mock/
    ├── index.html
    │
    ├── Day1-5/
    │   ├── source/
    │   │   └── Day1-5.docx
    │   ├── index.html
    │   ├── quiz1.html
    │   ├── quiz2.html
    │   ├── quiz3.html
    │   ├── quiz4.html
    │   └── quiz5.html
    │
    ├── Day1-11/
    │   ├── source/
    │   │   └── Day1-11.docx
    │   ├── index.html
    │   ├── quiz1.html
    │   ├── quiz2.html
    │   └── ...
    │
    ├── GrandMockTest1/
    │   ├── source/
    │   │   └── GrandMockTest1.docx
    │   ├── index.html
    │   ├── exam.html
    │   ├── questions.json
    │   └── README.md
    │
    ├── GrandMockTest2/
    │   ├── source/
    │   │   └── GrandMockTest2.docx
    │   ├── index.html
    │   ├── exam.html
    │   ├── questions.json
    │   └── README.md
    │
    └── ...
```

This structure overrides any earlier examples in this document that placed source files beside generated quiz files.

---

# 61. Source Folder Rules

Every Day and Mock folder must contain:

```text
source/
```

The purpose of this folder is to preserve the exact original material supplied by the user.

Examples:

```text
Day7/source/Day_7_Neonatal_Shock.docx

Mock/Day1-20/source/Day1-20.docx

Mock/GrandMockTest3/source/GrandMockTest3.docx
```

Do not modify the original source document unless explicitly asked.

Do not overwrite an existing source document silently.

If a revised version of the same source is supplied, preserve a clearly identifiable filename when practical.

Example:

```text
source/
├── Day_8_v1.docx
└── Day_8_v2.docx
```

or replace the source only when the user clearly intends the new file to supersede the old one.

---

# 62. Generated Files vs Source Files

Keep these responsibilities separate.

## Source material

```text
source/
```

contains only user-supplied study/test material such as:

- DOCX
- PDF
- Markdown
- other original question documents

## Generated application files

The parent Day/Mock folder contains:

- `index.html`
- `quiz*.html`
- `exam.html`
- `questions.json`
- test metadata
- README files

Example:

```text
Mock/GrandMockTest1/
├── source/
│   └── GrandMockTest1.docx
├── index.html
├── exam.html
├── questions.json
└── README.md
```

Never place generated HTML files inside `source/`.

---

# 63. Daily Update Workflow With Source Preservation

When a new Day source file is supplied:

```text
1. Determine the Day number from the supplied file/content.
2. Create DayN/ if it does not exist.
3. Create DayN/source/.
4. Copy/save the supplied original file into DayN/source/.
5. Read the source file from that location.
6. Extract MCQs, answer keys and explanations.
7. Validate the extracted question count.
8. Generate DayN/index.html.
9. Generate quiz-set HTML files (set sizes per §4).
10. Update the root Day list.
11. Test navigation and scoring.
12. Review git diff.
13. Commit the source file AND generated files.
14. Push.
```

The original source document should normally be committed together with the generated quiz update so the repository contains an auditable source-to-quiz history.

---

# 64. Regular Mock Update Workflow With Source Preservation

For a cumulative/regular mock such as:

```text
Day1-5
Day1-11
Day1-20
```

use:

```text
Mock/<MockName>/
├── source/
├── index.html
├── quiz1.html
├── quiz2.html
└── ...
```

Workflow:

```text
1. Read the exact mock name supplied by the user.
2. Create Mock/<MockName>/.
3. Create Mock/<MockName>/source/.
4. Preserve the supplied source file inside source/.
5. Extract questions/answers/explanations.
6. Split into quiz sets per §4.
7. Generate the mock index page.
8. Generate quiz-set pages.
9. Update Mock/index.html.
10. Validate.
11. Commit.
12. Push.
```

---

# 65. Grand Mock Update Workflow With Source Preservation

For:

```text
GrandMockTest N
```

use:

```text
Mock/GrandMockTestN/
├── source/
│   └── <supplied Grand Mock source>
├── index.html
├── exam.html
├── questions.json
└── README.md
```

`source/` preserves the user-supplied test document.

`questions.json` is the normalized machine-readable representation used by the exam UI.

The transformation is:

```text
source document
      ↓
questions.json
      ↓
exam.html
```

Before writing `questions.json`, validate:

```text
source MCQ count
answer-key count
explanation count
question-to-answer mapping
```

Do not regenerate `questions.json` from memory or from a previous Grand Mock.

Always rebuild it from the current Grand Mock source file.

---

# 66. Grand Mock Metadata README

Each Grand Mock folder should contain:

```text
README.md
```

Record at minimum:

```text
Grand Mock name
Source filename
Source question count
Generated question count
NEET-SS official pattern used
Official pattern year
Total exam duration
Section count
Questions per section
Time per section
Marking scheme
Generation/update date
```

Example:

```text
# GrandMockTest 1

Source:
source/GrandMockTest1.docx

Questions:
150

Exam pattern:
NEET-SS 2025 official pattern

Sections:
3 × 50 questions

Section duration:
50 minutes

Total duration:
150 minutes

Marking:
+4 / -1 / 0
```

This makes future maintenance easier when the official examination pattern changes.

---

# 67. Git Handling of Source Documents

When updating the repository:

```bash
git status
```

Confirm the expected source file appears as a new or modified file.

Stage both source and generated content.

Example:

```bash
git add Day8/source/
git add Day8/index.html
git add Day8/quiz*.html
git add index.html
```

For mocks:

```bash
git add Mock/Day1-11/
git add Mock/index.html
```

For Grand Mock:

```bash
git add Mock/GrandMockTest2/
git add Mock/index.html
```

Do not stage unrelated user documents.

---

# 68. Never Delete the Source After Generation

After the quiz is generated successfully:

DO NOT delete:

```text
source/
```

The source file is part of the repository record.

It is useful for:

- checking question fidelity
- fixing answer-key errors
- regenerating a quiz later
- auditing explanations
- comparing revised study material
- rebuilding the UI with a new template

The generated HTML/JSON should always be traceable back to the preserved source file.

---

# 69. Final Navigation and Folder Model

The final application architecture is:

```text
ROOT
│
├── index.html
│
├── Day4/
│   ├── source/
│   ├── index.html
│   └── quiz*.html
│
├── Day5/
│   ├── source/
│   ├── index.html
│   └── quiz*.html
│
└── Mock/
    ├── index.html
    │
    ├── Day1-5/
    │   ├── source/
    │   ├── index.html
    │   └── quiz*.html
    │
    ├── Day1-11/
    │   ├── source/
    │   ├── index.html
    │   └── quiz*.html
    │
    └── GrandMockTest1/
        ├── source/
        ├── index.html
        ├── exam.html
        ├── questions.json
        └── README.md
```

Navigation remains:

```text
Home
│
├── Study Days
│   └── Day
│       └── Quiz Set
│           └── Learning Quiz
│
└── Mock Tests
    │
    ├── Cumulative Mock
    │   └── Quiz Set
    │       └── Learning Quiz
    │
    └── Grand Mock
        └── Full Timed Exam Simulation
```

This folder structure is the final preferred structure for future repository updates.

---

# 70. Daily Study Portal (from Day 5 onward)

Each study day is a **study portal**, not only a quiz list. `DayN/index.html` is the portal; the quiz sets (sizes per §4) remain inside it.

Build every day with the shared tooling — never hand-write portal HTML:

```bash
python tools/build_day.py N "path/to/Day_N_source.docx"
```

The script:

1. copies the docx into `DayN/source/`
2. converts the whole document (headings, tables, callout boxes, WHAT/WHY/HOW grids, lists, bold/italic) into `DayN/content.js`
3. builds `DayN/quiz1..K.html` from `tools/templates/quiz.html` (Sections A–C)
4. stops with an error list if MCQ count, answer key, explanation answer, option text or level disagree
5. stops if any document block is not placed in the portal (block-integrity check)

Standard portal pages (same for every day, driven by the document's Heading 1 titles):

```text
Overview (objectives, study plan with tick boxes, progress)
Study Notes (one page per PART)
Must-Know Numbers · Tables & Algorithms
Clinical Cases (reasoning hidden until revealed) · Data Interpretation (answers hidden)
Pearls & Traps · Quizzes
Rapid Revision · Active Recall (self-rated cards) · Revision Plan
References
```

The UI lives only in `assets/portal.css` and `assets/portal.js`. Change the look there so every day stays identical.

Cache busting: the build appends `?v=<content hash>` to the shared assets (and `content.js`) so phones fetch the new copy after an update. After changing anything in `assets/`, rebuild every day (`tools/build_day.py`) so all pages get the new version tag; pages not built by the script (Day 1–5 mock, grand mock) must have their `notebook.js?v=` tag refreshed as well.

Recognised extra headings: "Rapid Revision" (same as "Last 15-minute revision") → Rapid Revision page; "Cross-Day Connections" → Quick Reference page. Clinical cases may be one paragraph with line breaks — everything from the first "Structured reasoning / Reasoning / Answer / Trap identified / Management / Next step" line onward is hidden until revealed.

Answer options are always shuffled once at build time (fixed seed per day, so rebuilds are identical): correct answers are spread evenly over A–D, never more than 3 identical letters in a row, never a repeating A-B-C-D cycle. "Why not the others" letters are relabelled to the shuffled positions and the build re-verifies every answer against an unshuffled parse of the docx. `srcAnswer` in the quiz data records the document's original letter. Exception: when the source document already carries a deliberately randomised key (e.g. a "…_RandomKey.docx", balanced and with no run >3 or cycle), build with `python tools/build_day.py N <docx> --keep-order` so the site's letters match the document. If a new doc lacks content the current day has (e.g. Active Recall answers) and the user asked only for a quiz update, keep the existing page and report it.

Accepted Section C formats: "Q12. Answer: B — <level>" (Days 5–6) and "12. Correct answer: B — <option text>" with a "Reasoning:" line and "Incorrect." / "CORRECT." option lines (Day 7+; the option text on the header is checked against the question). A separate "ACTIVE RECALL — ANSWERS" section is merged into the prompts as "prompt<br>Answer: …" (counts must match). "Weak-concept triage / R1-R2-R3" goes to the Revision Plan page.

Overview study plan (the "Time | Focus" table): portal.js links each row to the sections it covers from the row text (notes pages by unique title words/acronyms; "cases", "data", "MCQ", "rapid revision", "active recall", "pearls" to those pages). A row ticks itself (locked) when all linked sections are marked done and, for MCQ rows, every quiz set has been attempted; rows with no link stay manual. Overview shows as done in the sidebar when every row is ticked. When adding a day, check the linked-section chips under each plan row.

Images: pictures placed in the docx (e.g. EEG/aEEG/MRI visual stations) become image blocks and are copied to DayN/img/; media files in the docx package that the document never places (old drafts) are ignored. On the Data page, "Visual Station N" paragraphs become headings and the Interpretation / Closest distractor / Next management step / Exam trap lines are hidden behind "Show interpretation".

Day 8+ document format (all handled by tools/build_day.py):
- No Section A: questions are in "SECTION B — N QUESTIONS" as "Q1. stem"; the level and answer come from the Section C header "Q1. Answer D — Level". The answer is cross-checked against the option line marked "Correct"; every question must have one.
- Section C plain paragraphs: "Closest-distractor discriminator:" is appended to the explanation, "EXAM PEARL —" is the pearl, "WHY THIS QUESTION MATTERS:" is kept but not shown. Generic option filler ("would require a different clinical or data pattern", "This stage does not match…", "This numerical choice results from…") is dropped.
- Notebook retests ("Qn. EXTRA NOTEBOOK RETEST — NOT PART OF THE 75 MCQs" and "Score separately…") are treated as normal questions: the label and the score-separately line are removed, no level badge is shown, and they are numbered and scored with the rest (user instruction, 06 Oct 2026).
- CALCULATION DRILL: not an MCQ and not a study page. It becomes DayN/calc.html, listed under Quizzes: one problem at a time, numeric answer typed in the unit shown (within ~2% counts as correct), then the working and trap. The answer is the last "= number unit" in the source working. Reworded, complete questions can be supplied in DayN/source/extras.json "calc_questions" (numbers and answers stay from the source). Finishing sends an ntfy message with the wrong problems.
- Exam form: visual-station and clinical-case titles that name the answer ("Visual Station 1 — Pneumatosis intestinalis", "Case 3 — Volvulus trap") show only "Visual Station 1" / "Case 3"; the topic appears inside the reveal.
- Images that give the answer away (labelled schematics) stay behind the reveal; an unlabelled image is shown with the question instead. tools/gen_xray.py generates radiograph-style neonatal abdominal schematics (pneumatosis, portal venous gas, free air, fixed loop on serial films), captioned "Generated radiograph-style teaching schematic — not a patient image". Use extras.json "mcq_images" (question number -> image) and "station_images" (station title prefix -> generated image, or {"crop_top": px} to crop a title off the document's own chart).
- extras.json can also set "title"/"subtitle" (when the document has no title line) and "plan_links" (explicit page ids per study-plan row when the automatic matching is wrong).
- Day 9+: pictures placed with a question in Section B (and their "Question-linked …" caption) are read separately from the stem. Default: the document picture is shown with the question. extras.json "mcq_images" per question: "doc" (document picture), "<generated>.png", or "none" — use "none" when the picture depicts the correct option, and a generated unlabelled version when its title/labels state the answer. tools/gen_charts.py draws unlabelled saturation bars, ductal Doppler traces, a short-axis septum view and an OI trend.
- extras.json "station_images" may give a list, one entry per picture in the station, in order: "<generated>.png" or {"crop": [x0, y0, x1, y1]} (null = image edge) or {"crop_top": px} — shown with the question while the document picture moves behind the reveal; "hide" — document picture only behind the reveal; "drop" — a repeated picture removed.
- An option line without its letter (e.g. "C." missing between B and D) is taken as that option and reported in the build report (mcq.source_fixes). When Section C words an option differently from Section B, "explanation_option_text" {"Q": {"C": "<Section C wording>"}} lets the build match them after the wording has been checked; the question's wording is what students see.
- Generated images are deterministic (seeded), so rebuilding a day does not change them.

Notebook retests (user instruction, 08 Oct 2026). A question labelled "EXTRA NOTEBOOK RETEST — NOT PART OF THE BASE 75" (label on its own line or before the stem on the same line) is shown with no label and scored like the others, but is marked internally as a revision/retest question: quiz data carries "retest": {"stage": "R1", "from": "Day 7 Q34 — …"}. The stage and source come from Section C "Notebook trace-back: <source> • R1 today • …"; without that line the stage is R1 (first retest).
- Correct answer on a retest: the learner must choose "Understood" or "Guessed" before moving on. Wrong answer: the usual required K/C/R/G/S tag.
- The quiz-set ntfy message ends with a "Retests:" block, one line per retest in that set:
  Day 10 Q19 retest Day 7 Q34 → Correct + understood → R1 → Improving
  Day 10 Q19 retest Day 7 Q34 → Correct + guessed → R1 → Not secure (repeat R1)
  Day 10 Q19 retest Day 7 Q34 → Wrong + K → R1 → Repeat failure ×2
  Day 10 Q19 retest Day 7 Q34 → Not answered → R1 → Pending
  (format set by the user 08 Oct 2026; the original mistake comes from the trace-back line, or from 'Spaced repair of Day N …' in older docs, which gives only the day)
- Case-discriminator tables ("PART … — CASE DISCRIMINATORS", page kind cases): columns headed Decision/Answer/Trap/Management are blurred until tapped.
- Calculation Drill, Day 10 layout: question list plus a "CALCULATION DRILL — ANSWERS" list of "Data/question: … Formula: … Substitution: … Final answer: … Trap: …". A "±n" in the final answer becomes the accepted band (e.g. 29 ±2 mmHg). extras.json "calc_questions" entries may be {"title", "question"}.
- extras.json picture edits ("mcq_images" value or "station_images" entry as an object): {"mask": [[x0,y0,x1,y1], …]} white boxes over answer-giving labels, {"text": [[x, y, "Trace 1", size?], …]} neutral replacement labels, {"crop": …}. When a label overlaps data (cannot be masked cleanly), redraw the data unlabelled in tools/gen_charts.py and report any value read from the picture.

Page order (user request, 09 Oct 2026): Overview → study notes → Must-Know Numbers → Tables & Algorithms → Cross-Day Connections → Clinical Cases → Data Interpretation → Rapid Revision → Pearls & Traps → Quizzes → Active Recall → Error Notebook → Revision Plan → References. Rapid Revision sits in the Practice group so the last revision pass comes right before the quiz sets.

Update 14 Oct 2026: the System Revision Tests section was removed from the home page at the user's request; future revision-test days go in Daily Study Portals as normal day cards. Earlier note, superseded: System Revision Tests (user request, 10 Oct 2026). Integrated revision days (e.g. Day 12 "Neonatology System Revision Test 1 of 6") are built like any day (DayN/ folder, portal, quiz sets) but listed on the home page in their own collapsible section "System Revision Tests", below Daily Study Portals, not as a daily card. The daily placeholder skips the revision day number (after Day 11 comes Day 13).
- 100–150 questions split by the set rule (125 → 7 sets of 18/18/18/18/18/18/17).
- Retest label may sit on its own line before the question and may say "BASE 120"; in Section C the same label line marks the explanation as a retest. Trace-backs like "ERR-D10-Q8: CPS 72 h vs PES 48 h • R1 retest" give "Day 10 Q8".
- A separate "ANSWER KEY …" part written as text ("Q1 B   Q2 C …" and "EXTRA NOTEBOOK RETEST KEY: Q18 A …") is read as the answer key and cross-checked against every Section C header; it is never a study page.
- Section titles like "SECTION B — NEONATOLOGY SYSTEM REVISION TEST" count as MCQ parts ("test" in the title). "Source frameworks / guideline verification" parts go to References.
- Calculation Drill, Day 12 layout: "Drill N. <title> — Data/question: …" lines plus "Drill N. Data: … Formula: … Substitution: … Final answer: … Trap: …" paragraphs.

Partial edition updates (13 Oct 2026): when a new edition breaks some questions (e.g. the Day 14 distractor-rewrite working edition overwrote the correct option of 6 questions while the key still pointed at that letter), compare every question's keyed option text with the previous edition before building, report the broken ones, and — with the user's choice — use extras.json "keep_questions": {"from": "<earlier docx in DayN/source>", "nums": [...]} to take those questions whole from the earlier edition. Alternatively (user choice for Day 14), extras.json ""option_fixes"": {""40"": {""A"": ""36 mg elemental iron/day""}} restores only the keyed correct option (wording from the earlier edition) and keeps the new distractors; the build refuses to change any non-keyed option. Check the new distractors so that none is also correct. Placeholder reasons ("Distractor revised to be closer to the tested concept …") are dropped as boilerplate.

Day 18 format (16 Oct 2026, "Final Reviewed V6"): SECTION A = 75 base MCQs ("Q01 [Basic / Recall] — Topic", stem below) and SECTION B = notebook retests ("Q76 — Spaced revision"); both are read as one question list. SECTION F explanations: "Q01 — Topic | Correct: D" then "A × <option text>: reason" / "D ✓ <option text>: reason" (the option text must match). SECTION G station answers "V1. …" are inserted under the matching "Station V1 (Figure 1): question" paragraph. The drill (SECTION C questions + SECTION H solutions + "Extra targeted Day 14 calculation-error retests" with inline answers) is given whole in extras.json "calc_items"; those parts are not study pages. "(restart numbering)" is dropped from algorithm headings; "Fifteen close-distractor traps" → Pearls & Traps; the QA ledger / release-decision parts → References; "Notebook R1–R3 audit" and "Scoring and error log" → Revision Plan.

Days 30–34 formats (2 Nov 2026, nephrology and GI "V4 Examiner REVIEW EDITION" set, added together):
- Shared: extras.json "split_h2" (regex of Heading-2 titles) starts a new part at those sub-headings, so a combined part ("Rapid revision and examination traps", Day 34 "Clinical application") is split into its portal pages. Case titles "C01 | topic", "Case 01 — topic", "CASE 1 — topic" and station titles "D01 | topic", "STATION 1 — topic" are normalised (topic hidden). Portal hides cases from "Examiner reasoning:" / "Examiner response:" and stations from "Examiner resolution:". Retest names come from earlier days' records (Day 19 IDs use the Day 19 topic) via extras "retests". Before building, check each wrong-option reason sits under the option it describes; extras "reason_fixes" {"77": {"C": "D"}} moves the document's reason text from letter C to D (keyed option never moved). Keys: Days 30–32 balanced → --keep-order; Day 33 (A-B-C-D cycle) and Day 34 (run of 4) shuffled.
- Day 30: inline key — "Q01  [Basic]  stem", options, "ANSWER: B  |  …", "A — Incorrect: reason" / "B — Correct: reason", "Source: …". Retests "RT01  Original: ERR-D8-Q41 — Day 8 Q41 — name  |  R2 catch-up" (source/stage tracked), stem below, "ANSWER B: …", "A: Incorrect — reason". Seven retests printed reasons under the wrong letters (RT02–RT04, RT06–RT09) → reason_fixes. "(single best answer)" in the part title is not an answer key.
- Day 31: "Q01  [Clinical | STEC-HUS]" heading (topic after "|" dropped), retests "R01  [Retest | Error notebook]  •  ERR-D15-Q61"; explanations "Q01  |  Correct B  |  topic" / "R01  |  Correct A  |  …", "A. option — CORRECT: …" / "— Why not: …" ("Why not:" removed).
- Day 32: 75 "B001  |  Level  |  topic" + 50 reused "V001" + 10 retests "R001" → Q1–135 (7 sets); explanations (heading 3) "B001  |  Correct A  |  …" with "Stem:", "Exam pearl:" (duplicate of the keyed reason, dropped), "Why this matters:", "Clinical source map:" skipped. The non-numeric drill C2 (name the G category) is not in the numeric drill.
- Day 33: "D33-Q01  stem" / "D33-RT01  stem" + "Source identity: ERR-…" under the options; explanations "D33-Q01  |  Basic  |  Answer A  |  topic", "Stem:", unlabelled "A. option — reason" (header letter is the key), "Source tag(s):" skipped.
- Day 34: inline key — heading "Q001  [D34-Q01]  stem" (booklet ID "D34-R01" = retest, interspersed), "KEY C  |  …", "Option A: reason", caption "Source: CE  |  Domain: …  |  Difficulty: Basic" (level) or "… | Original error: ERR-D15-Q61 | Stage: …" (retest).

Day 52 format (19 Nov 2026, neonatology revision I "Examiner V7 NOTEBOOK UPDATED REVIEW EDITION"): 100 "D52-Q001 [Topic] stem" questions; keys in "Provisional key and question-specific teaching rationales" as "D52-Q001: C — <option text>. <reason>" (the option text is checked and stripped). Four optional notebook retests in "Four additional source-matched neonatology retests (outside the base 100)": heading-3 "RET-D52-01 | source ERR-D5-Q34 | topic", stem in the next paragraph, "KEY D. reason", "Prior notebook state: …" (skipped) → Q101–104 (all R3 retention probes; names in extras "retests"); 104 MCQs → 6 sets. No wrong-option reasons → 312 written in extras "added_why_not". Key skewed (A20/C30) → shuffled. Cases "C1 — topic: text" with answers in a "Case solutions" sub-section ("C1. answer"); stations "S1 — topic: data" with "S1 answer: …" lines — each answer is folded under its case/station and hidden. Drill CALC1–5 with "CALCn solution:" lines → extras "calc_items" (arithmetic rechecked; CALC3 writes GIR as % × mL/h ÷ (6 × kg)). The document's older "Day52_Examiner_REVIEW_EDITION.docx" also sat in Downloads — build from the V7 file the user names.

Days 53–56 formats (2 Dec 2026, "Examiner V13/V14 DISTRACTORS REBUILT" editions, added together; all read by parse_inline_v5()): questions "D53-Q001 [Topic] stem" / "D55R-Q001 [Topic] stem" (Day 55 IDs carry an "R"); options rewritten in the V14 rebuild, so every question has real wrong-option reasons in the document and no extras "added_why_not" is needed (except the Day 55 retest). Keys and reasons: Day 53 "Provisional key: A — <option>. Reason: core" + "Distractor audit (V14 rebuilt): A: KEY | B: reason | …" (or "Focused option-by-option critique (V14 rebuilt; …): …"); Day 54 "Provisional answer: A — <option>. Clinical rationale / option audit (V14 rebuilt): core Distractors — B: reason | C: …"; Day 55 "Provisional answer C. <option>: core Distractors (V14 rebuilt) — A: reason | …"; Day 56 keeps a key table ("D56-Q001 D  D56-Q002 B …", cross-checked) and an explanation list "D56-Q001 | Provisional key D: <option>. Clinical reasoning (V14 rebuilt): core" with "A not selected — <option>. reason" lines (line breaks inside one paragraph). The repeated option text is checked and stripped. Day 55 has one MCQ retest "D55R-R01 [ERR-D17-Q44] stem" + "Key D: … Current retest status PENDING learner attempt." → Q101 (stage R2, name from "Notebook reconciliation"; explanation and wrong-option reasons in extras). Cases "Case 1 [HIE]: text" (Day 53), "C1 [Growth] text" (Day 54), "C1. topic — text" + later "C1 examiner response: …" (Day 55); stations "S1. topic — data" + "S1 examiner response: …" (Day 55) and "Station 1 [Echo]: data" + "Station 1 interpretation: …" (Day 56) → each answer hidden under its own case/station. The Day 53, 54 and 56 notebook retests are open-answer prompts with no options → Revision Plan page, not scored. Ledgers, QA stages, release decisions and the V12–V14 correction records → References. Drills (5 per day, answers inline) → extras "calc_items", arithmetic rechecked (Day 53 GIR = 5.0 mg/kg/min; the document's × 0.167 shortcut gives 5.01). Keys skewed (Day 54 A28) or unbalanced → all four shuffled once. Source caveats: several days' traps and recall prompts are templated and some quote the pre-V14 keyed wording; kept as written.

Days 59–65 formats (3 Dec 2026, "Examiner V2 DISTRACTORS REBUILT" editions of the Days 59–65 review papers, added together). One document family: front matter "Release decision …" + "Five-hour delivery and exam mechanics" → Overview; "Part A — N four-option examiner questions" with "Q001 [D31-Q069]  [topic] stem" + "   A. …" lines; "Part B — provisional answer key" grid "001:C    002:D …" (cross-checked); "Part C — examiner reasoning …" with heading "Q001 • D31-Q069 • key D", "Best answer: D — <option>. core", "A — not best: <option>. reason", "D — correct: <option>.", "Exam pearl: …" (read by parse_inline_v5()). Days 59–61 are daily portals: "Part D — applied clinical review and numerical checks" is split by paragraph type ("Clinical oral-viva station N: stem Examiner target — answer. Source: …" → Clinical Cases "Case N", answer hidden; "Data interpretation prompt N: …; expected answer: X." → Data Interpretation, interpretation hidden; "Calculation N:" lines → extras "calc_items", the same five drills on all three days); "Part E — high-yield consolidation" likewise ("Active recall N: stem Answer: X." → recall cards with answers, "Rapid pearl N:" → Rapid Revision, "Exam trap N:" → Pearls & Traps, "Algorithm (review):" → Tables & Algorithms). Source register, Part F ledger, five-stage gates and the V2 rebuild record → References; error-notebook reconciliation → Revision Plan. Days 62–65 are cumulative tests built as timed mocks (Mock/Cumulative_Day62 … Day65, tools/build_mock.py → mock_parse.parse_v2): sections by question number (Q1–50, 51–100, 101–150), subject from the source day (mock_parse.SUBJECTS), all three wrong-option reasons required. Some questions repeat across papers (Day 64 reuses Day 59, Day 65 Day 60, Day 63 Day 61); they were rebuilt once and are identical wherever they appear.

Days 57–58 formats (2 Dec 2026, "Neurology Examiner V2 DISTRACTORS REBUILT" editions, added together; read by parse_inline_v5()): options rebuilt and keys rebalanced in V2, so every question has real wrong-option reasons in the document. Day 57: key table lines "Q001 A  Q002 C …"; explanations "D57-Q001: C — <option>" + "Decisive reasoning: core" + "B is inferior: “<option>” — reason" + "Exam pearl: …". Day 58: "[CP; High-difficulty]" level tags (split on | or ;); explanations "D58-Q001  |  Answer D: <option>" + "Correct reasoning: core" + "B — <option>: reason" + "Exam pearl: …" (why-not lines count only when the option text matches exactly). Explanation pearls → the question's pearl. Day 57 "Part IX — Rapid revision pearls (25)" → Rapid Revision, "Part X — Examination traps (15)" → Pearls & Traps; Day 58 has one part "25 Active recall / 25 pearls / 15 traps" holding "AR1." paragraphs, the pearls as one Word-numbered list and "T1." lines → split by content into Active Recall, Rapid Revision and Pearls & Traps. Recall prompts on both days have no written answers (prompt-only cards, as Day 41). Cases "C1. topic" (Day 58) → "Case N — topic", answer hidden; stations "S1. topic" (Day 58) and one-paragraph "data<br>Interpretation: …" (Day 57, split in two) → interpretation hidden. Locked scope/blueprint and study pathway → Overview; CNS infection matrix → Tables; ledgers, QA stages and the V2 rebuild record → References. "High-yield examiner notes" (Day 57) and "LP safety and treatment-delay audit" (Day 58) stay as notes pages. Drills (5 per day) → extras "calc_items", arithmetic rechecked; dose items are arithmetic only.

Question wording fixes (19 Nov 2026, user request "fix any issues"): extras.json "question_fixes" {"48": {"question": "…", "options": {"B": "…"}, "why": "…"}} (document letters) corrects a flagged stem or option before the shuffle and in the verification re-parse; the keyed answer never moves, options must stay distinct, and the explanation ends "(Question wording corrected for this site — the document version was ambiguous.)". Applied: Day 38 Q31–36 (diagnosis/interpretation stems over treatment options), Day 42 Q60 C, Day 44 Q48 (option B was IM adrenaline itself) and Q65, Day 46 Q6 and Q70 A, Day 47 Q14 and Q34, Day 48 Q2 C, Q44, Q45, Q58, Day 49 Q10, Q31, Q51. Added wrong-option reasons tied to changed options were rewritten to match.

Days 44–51 formats (19 Nov 2026, "Examiner REVIEW EDITION" set, added together; all read by parse_inline_v5()):
- Questions "Q01 [PID | High-difficulty] stem" (Day 44; a difficulty after "|" is kept as the level) and "D45-Q001 [KD | High-yield] stem" … "D51-Q075 [Topic] stem" (topic tags dropped). Key lines, all accepted: "PROVISIONAL KEY D — core. COMPETING OPTIONS …" (44, tail dropped), "Provisional key: A. core" (45, 47), "Answer: D — core" (46), "Provisional answer: A. core" (48, 51), "Provisional key D. core" (49, no colon), "Provisional answer C: core  Second-best alternatives: …" (50, tail dropped).
- No document has wrong-option reasons → 1,800 written in extras "added_why_not". Day 47's explanations are one stock sentence for all 75 ("<option> is the best answer for the stated clinical question; verify current local protocol") → replaced by extras "added_explanations" {"12": "text"}, shown as "(Added — not from source) …".
- Keys: Day 50 balanced (A19/B19/C19/D18, max run 3, no cycle) → --keep-order; the rest skewed or with runs of 4–5 → shuffled once.
- Cases and stations as plain paragraphs with a topic label that names the answer — "Case 1 — topic: text", "C1. topic: text", "C1 — topic: text", "Case 1: Topic. text", "Case 1 [PID] text"; "Station 1 — topic: data", "S1. topic: data", "S1 — topic: data", "Station 1 [HIV]: data" — become "Case N — topic" / "Visual Station N — topic" sections (topic hidden until the reveal) with the text visible. Hidden answer labels: "CASE-SPECIFIC EXAMINER RESPONSE:", "Teaching answer:", "Examiner approach:", "Examiner model:", "Examiner:", "Examiner reasoning:", "Interpretation:", "Answer:".
- Day 44 recall "□ prompt" lines become cards. Drills (5 per day, answers inline) are reworded in extras "calc_items"; arithmetic rechecked. Titles from the subtitle lines are set in extras "title".
- Source caveats: several days' traps and recall prompts are templated ("Do not confuse: X with Y", "Explain … of Q01"); kept as written.

Day 43 format (10 Nov 2026, adrenal/CAH/puberty/DSD "Examiner V5 REVIEW EDITION"): heading-3 "D43-Q01  [Basic]  stem" (the tag is a difficulty level here and is kept), "Provisional key: B. core  | Source: … PENDING." (the "| Source:" tail dropped). Key cycles B-A-D-C for all 75 → shuffled once. The appendix "Individual distractor critiques — selected high-risk questions" gives real wrong-option reasons for 20 questions as "D43-Q08 — A reason; B reason; D reason" (split at "; " / ". " before a letter; the keyed letter's remark, e.g. "…so D is correct", is skipped) — shown as source text; the other 55 questions' reasons were written in extras "added_why_not" (added — not from source). No notebook retests ("Error notebook integrity" → Revision Plan). Cases "Case N. task" + "Worked examiner response:" (hidden); stations "Station N: data/task" (long line → visible, heading "Station N") + "Worked interpretation:" (hidden). Drills C1–C5 ("Solution: …") → extras "calc_items". The V5 critical-review appendix parts (amendment, changes, source register, ledgers) → References; "Clinical safety: differential guidance and dose cautions" stays a notes page.

Day 42 format (9 Nov 2026, growth/GH/thyroid "Examiner V4 REVIEW EDITION"): same family as Days 40–41 — "D42-Q01 [Growth] stem" paragraphs (topic tag dropped; no difficulty levels), "Provisional answer: B. core. Four-option second-best audit and clinical-source clearance remain pending." (the status sentence is dropped). No wrong-option reasons in the document → 225 written in extras "added_why_not" (added — not from source). Key has an A-B-C-D cycle from Q37 on → shuffled once. No notebook retests. Cases "Case N. task" (no answers) and data stations (one paragraph each, no answers) are tasks only. Drills 1–5 state their answers inline → reworded in extras "calc_items". Parts "75 original MCQs" → MCQ, "Data interpretation — 5" → Data, "QA report and source transparency" → References.

Days 36–41 formats (9 Nov 2026, "Examiner REVIEW EDITION" set, added together). All six are read by tools/docx_parse.py → parse_inline_v5() (tried before the older parser; it only engages when a "Key: X" / "Provisional key: X" / "… | KEY X" line exists):
- Questions "Q001  [D33-Q57]  stem" (Day 36 booklet ID), "Q001 [Basic] stem" (Days 37–39), "D40-Q01 [Topic] stem" / "D41-P01 [Topic] stem". A bracket tag that is not a difficulty level ("[ALL]", "[Wilms]", "[Neuroblastoma]") names the topic — often the answer — and is dropped. Notebook retests "RT01  [ERR-D17-Q44]  stem" are numbered after the base questions (Day 36: Q101–110); names and stages in extras "retests" (from earlier days' records and the "Notebook status before this booklet" lines).
- Keys: "Key: A — core" (37), "Key: A | core" (38), "Provisional key: A. core | Other options: …" (39, the tail dropped), "Provisional key: B. core" + "A audit: reason" lines (40, real reasons; the keyed line starts "Correct:"), "Provisional key: A — core" (41). Day 36 keys sit in "Part G": "Q001  D33-Q57  |  Clinical  |  KEY A", "Stem: …" (checked against the question), "A (correct): …" / "B (not best): …" (real reasons); retest keys "RT01 [ERR-D17-Q44] — KEY B. core" in "Notebook retest answer and stage audit".
- Generic distractor lines ("Distractor audit:", "Option audit:", "Distractor review:") are dropped; question-specific reasons were written for the site in extras "added_why_not" (per question, source letters) for Days 37, 38, 39, 41 and the Day 36 retests — shown as "added — not from source".
- Every key was patterned or skewed (38/39/41 A-B-C-D cycles, 37 B/D-heavy with a run of 5, 40 only A/B with a run of 9, 36 a run of 4) → all six shuffled once (no --keep-order).
- Day 36: "Part A  |  title" parts; "Part F" holds four algorithms then drills C1–C8 — extras "split_h2" "^C1 — WHO Plan B$" separates the drills (given whole in "calc_items"; C2 has two answer boxes). "Clinical case examiner interpretations" ("Case N: …") is folded into each case as a hidden "Examiner interpretation"; "Data interpretation station keys" ("Station N: …") replace the stations' blank "Interpretation: ______" lines.
- Day 37: "Active recall / revision / traps" split with "split_h2" into recall / rapid revision / traps pages.
- Cases written as plain paragraphs "Case 1. task" (37, 40) or "Case ALL: task" (38) become one section each ("Case N"); a non-numeric label names the diagnosis and moves behind the reveal as "Answer:". Day 41 case sections titled only by topic become "Case N — topic" (topic hidden). Recall "AR01: prompt" paragraphs without answers become cards (this also turned Day 34's plain-paragraph prompts into cards).
- Drills given in extras "calc_items": Day 36 (8), 37 (5), 38 (5), 40 (5). Days 39 and 41 have none.
- Source caveats reported to the user: Day 38 tests 25 concepts in three reworded variants (75 items; the document says so); Day 38 Q31–36 stems read "Most likely diagnosis / interpretation / classification" while the options are treatments (template wording kept); Days 39 (40 of 75), 40 and 41 (30 of 75) are incomplete papers; Days 37, 38, 40, 41 say their syllabus mapping to the 68-day plan is provisional.

Day 35 format (9 Nov 2026, hepatology "V4 Examiner CRITICALLY REVIEWED REVIEW EDITION"): parts "N  •  title" (number + bullet, dropped from page titles; unknown ones become notes pages). Questions heading-2 "Q001  [Clinical]  stem" with the 10 notebook retests interspersed unlabelled (Q008, Q016 … Q080; booklet IDs "D35-R01…" only in the key table). Inline key under each question: "Answer: C. <option text>" (checked against the option), "Reason: …" (core; repeated on the keyed line), "Option A — not best: …" / "Option C — best: …", "Reference family: …" (skipped). Key table "Q001 || D35-Q01 || C || Basic || CHOL" in "10  •  Answer key and notebook linkage" is cross-checked. All 255 "not best" lines are one placeholder ("… full adversarial second-best review pending"), dropped; question-specific reasons are in extras.json "added_why_not" in the per-question form {"12": {"A": "…"}} (source letters; the build refuses a reason for the keyed option or any missing wrong option), shown as "Why not the others (added — not from source)". Retest sources are not named in the document (section 11 gives only historical status): matched by concept to earlier days' records in extras "retests" (Q064 adenosine = Day 21 drill C6). Key balanced (A22/B22/C21/D20, max run 3, no cycle) → --keep-order. Active Recall: "8  •  Active Recall" prompts are repeated with answers in "9A  •  Active Recall answer key" ("AR01. prompt?  ANSWER: …"); the answered list becomes the cards and the prompts-only section is dropped. Cases hidden from "Examiner focus:"; stations "Station 1: topic" show "Station 1", "Interpretation:" hidden. Drill C1/C3/C4/C5 → extras "calc_items" (C2 — which INR meets PALF — is not numeric). Ledger, QA gates, release decision and the critical-review register → References; "11  •  Error-notebook R1/R2/R3 evidence" → Revision Plan.

Day 29 format (27 Oct 2026, AKI/fluids/electrolytes "V4 Examiner ITERATIVE AUDIT"): Heading-2 "Q01  [Basic]" with the stem below; retests "RT01  [Retest]" in SECTION B (→ Q76…) with a caption "Original failed item: ERR-D19-Q6 — Day 19 Q6 — name" under the options (source, never shown); stages from the RED/AMBER notebook table go in extras.json "retests" ("R1 passed … R2 due" = R2). Key table "Q01 || C || Basic || …" in "EXAMINER KEY". Explanations "Q01  |  Correct: C  |  Basic" / "RT01  |  Correct: B  |  Retest", the stem repeated (skipped), "A — <option text>: reason" (no labels; the header letter is the key), "Exam pearl:" — dropped when it repeats the keyed reason word for word — and the generated "Why this question matters:", "Source anchor …" and "Original failed-question identity: …" lines (not shown). The key is already balanced, so the day is built with --keep-order. Cases "TASK:" visible, hidden from "EXAMINER DECISION:"; stations "Station 1 — topic" → "Visual Station 1", "OBSERVATION:" visible, "INTERPRETATION:" hidden; pictures whose titles state the answer (stations 1, 3, 5) are cropped with "station_images" {"crop_top": px}. Drill C1–C8 ("ANSWER: … | WORKING: …") → extras.json "calc_items". Active recall has prompts only.

Day 28 format (26 Oct 2026, neurology system revision): 100 base "Q001  stem" + 7 retests "RT01  stem" with a "Notebook: Day 19 Q6 - name | ID … | Stage … R1" line under the stem (source/name/stage, never shown) — 107 MCQs → 6 sets. Key table "Examiner key". Explanations "Q001 | S22 | Key C" / "RT01 | Day 19 Q6 - name | Key A", the stem repeated (skipped), "A. option  —  reason" (spacing normalised), "Status:" lines skipped. Recall "Part IX | Active recall with answer key" = numbered prompts + "Answer:" lines. Arithmetic drills → extras.json "calc_items". Station titles "Station A — …" → "Visual Station 1 — …"; portal hides cases from "Examiner resolution:" and stations from "Resolution:".

Day 27 format (25 Oct 2026, Examiner V4): questions heading "Q01  |  NF1  |  Clinical" (topic field ignored, difficulty kept), stem below; retests heading "RT01  |  NOTEBOOK  |  Retest" with the "Original identity: ERR-D10-Q8 | Stage …" line BEFORE each retest (names/stages given in extras.json "retests"). Keys "Q01 D" and "RT01 C". Explanations "Q01  •  D  •  Topic  •  Level" / "RT01  •  C  •  …", option lines may PARAPHRASE the option ("A. Monitoring without … — Incorrect: …"): accepted when labelled Incorrect or when the letter is the keyed one; the keyed line's reason is the explanation when there is no core paragraph. "Source mapping:" and the trailing "Original failed question: ERR-…" lines are skipped. Recall "AR01. prompt?Answer: …" paragraphs become cards. Case titles "Case 1. topic" / station titles "Station 1. topic" normalised so topics stay hidden; portal shows the case Task and hides from "Reasoned answer:".

Day 26 format (24 Oct 2026, CNS infections V4): "PART I | …" parts (pipe separator). Questions: heading "Q01  [Clinical]  <stem>?" (stem on the heading line); retests "RT01  stem" (→ Q76…). Key "01:D" in "PART V | ANSWER KEY AND … EXPLANATIONS"; explanations "Q01  Correct: D  |  Clinical  |  …", "A ×  <option> — reason", "Why this matters:" (used as the pearl when specific); retest headers "RT08  B  |  ERR-D18-Q33  |  R1 overdue  |  name" give letter, source, stage and name. The combined "ACTIVE RECALL, EXAM TRAPS AND RAPID REVISION" part is split: recall ("AR01. prompt" + "Answer: …") → Active Recall cards, rapid revision → Rapid Revision, traps stay on Pearls & Traps. Cases/stations written as one paragraph: first sentence visible, the rest hidden. QA/audit parts → References.

Mock tests (23 Oct 2026, "Cumulative Mock Day 25 Checkpoint"): built with `python tools/build_mock.py <MockId> <docx> --title "…"` into Mock/<MockId>/ (index.html instructions + exam.html timed engine from tools/templates/mock_exam.html — the former Grand Mock engine: 3 sections × 50 questions × 50 minutes, strict per-section lock, no feedback until the end, section- and topic-wise results, answer review, wrong-answer report, error notebook, ntfy result via Notify). tools/mock_parse.py reads "Q1. stem" + caption "Day 20 | Cardiology | level" + options, the "1: D …" key and "Q1 — D. <option>", "Rationale:", "Why not A? …", "EXAM PEARL:". Placeholder wrong-option reasons ("…requires independent source audit") are dropped and supplied in Mock/<MockId>/source/extras.json "why_not" ({"12": {"A": "…"}}), shown as "Why not the others (added — not from source)". Mock/index.html lists the mocks; the home page has a "Mock Tests" section. Saved attempts: localStorage gm:<MockId>:v2.
- "Cumulative Mock — Day 35 Checkpoint" (2 Nov 2026, Mock/Cumulative_Day35): "TIMED SECTION A  •  Q1–Q50" parts, key "PART II  •  COMPLETE ANSWER KEY" ("001 B   |   002 B …"), explanations "PART III  •  EXPLANATIONS AND DISCRIMINATORS" ("Q1  •  B. <option>", "Why best: …", "Exam pearl: …"). All 450 "Why X is less appropriate: … This is a plausible alternative in a related setting …" lines are one stock placeholder (dropped); question-specific reasons were written for the site in extras.json "why_not" and are shown as "added — not from source"; "review_concerns" records questions the review flagged. Built with --title "Cumulative Mock — Day 35 Checkpoint".

Day 25 format (23 Oct 2026, DMD/SMA/neuropathies/NMJ): "Q01 [DMD] stem" on one line (topic tag dropped), retests "Q76 stem" in "SECTION A2 | Separate notebook retests". The key cycles B-C-D-A, so the day is built WITHOUT --keep-order (options shuffled once). Explanations "Q1 — Topic | Best B", "Rationale: …" (core), "A × <option>: reason"; retest explanations in their own part: "Q76 | ERR-D16-Q41 — R1", "Original identity: Day16 Q41 — name", "Best A: …", "A ✓ <option>. reason". All wrong-option reasons are placeholders ("Does not best fit the required localization…", "Less appropriate in the specified vignette…") → extras.json "added_why_not". Cases "Case 1. stem Key discriminator: answer" and stations "Station 1: data. Interpretation: answer" are single paragraphs: split into one section each with the answer hidden. Recall "P1. prompt — answer" is split at the dash.

Day 24 format (22 Oct 2026, "ITERATIVE_QA_REVIEW_EDITION"): heading "Q1. Topic" (topic not shown) with the stem below; key "1 C  |  2 A  |  …"; explanations "Q1 — C — Topic", "C CORRECT: <option>. reason", "A Not best: <option>. EXPLANATION INCOMPLETE: …" (placeholder dropped). All 252 wrong-option reasons were placeholders, so extras.json "added_why_not" ({"<option text>": "reason"}) supplies them, shown as "Why not the others (added — not from source)"; the build fails if any wrong option is left without a reason. The stations have tasks only: "added_station_answers" ({"Station 1": "…"}) adds a hidden "Interpretation (added — not from source)". Note: Q26–Q50 and Q51–Q75 repeat Q1–Q25 (the document's own audit flags this).

Day 23 format (21 Oct 2026, ASM & status epilepticus): lettered parts "A. …" to "R. …" (unmatched ones become notes pages titled without the letter). Questions: heading "Q01  |  Basic  |  Topic" (level kept, topic not shown), stem below; retests "R01  |  ERR-D16-Q41 — Day 16 Q41 — name" (R01 → Q76; the label is tracked as the retest source and never shown). Key "Q01 C … R01 D". Explanations "Q01 — Correct: C  |  Topic" / "R01 — Correct: D  |  …", "A (Not best): <option>. reason" / "C (CORRECT): <option>. reason"; "Reference pointer …" lines dropped. Recall prompts N + "N2. Active Recall answer check" paired. Case titles "1. Case 1 — …" and station titles "1. Station 1 — …" normalised so the portal hides the topic. extras.json "reveal_images" {"image2.png": "Visual Station 1"} moves an answer-labelled picture into that station's hidden interpretation.

Day 22 format (20 Oct 2026, neurology review edition): "PART IV — BLIND MCQ PAPER (75 BASE + 10 EXTRA)" questions "Q01. stem" (retests Q76–Q85 unmarked). PART V key "Q01 B  •  Q02 A …", explanations "Q01 — Topic  |  Best answer: B  |  L  |  [tag]", "A × — <option text>: reason", "Exam Pearl:"; retests carry "Correction rule:" (used as the pearl) and "Original failed question (post-answer): Day 11 Q55 — name | ERR-… | R1 overdue | AMBER" (source, name, stage). Stations "Station 3 — EEG report: …": the title holds the station data, so it becomes the first visible line and the heading shows "Station 3". Active Recall "P1. prompt   Answer: …" inline; "ACTIVE RECALL (25) + ANSWERS" is the prompts part, not a separate answers part. Drill (C1–C8) in extras.json "calc_items".

Day 21 format (19 Oct 2026, cardiology system revision): SECTION C 120 base "Q001. [Recall] stem" + SECTION D retests "Q121. stem" (7 sets of 19–20). SECTION E "Q001 • A • Topic", "A. BEST — <option text>. reason" / "B. NOT BEST — …"; the generated "Competing-option check:" line is dropped. Retest names/stages from the SECTION F table go into extras.json "retests" ("repeat R1" = R1). Case titles "3 • Incessant long-RP" → "Case 3 — …" and station titles "S2 — P/QRS dissociation" → "Visual Station 2 — …" so the portal hides the topic until the reveal. SECTION G Active Recall has prompts only (no answers in the document); "[Secure / Revise]" is removed and its "Rapid revision" block moves to Rapid Revision. SECTION H repair calculations go in "calc_items".

Day 20 format (18 Oct 2026, "Enhanced_Review_Draft"): SECTION E questions "Q01  [Clinical]  Topic" with the 9 retests interleaved ("Q76  [Additional blind retest]" after Q08); questions are sorted by number, so the retests land in the last set. SECTION F explanations "Q01 — A | Topic", "A ✓ — reason" / "B × — reason", "Exam pearl:"; the retest line "ORIGINAL FAILED QUESTION / NOTIFICATION: Day 15 — Q61 — name | ERR-… | Retest R1 | …" gives source, name and stage. Stations are Heading-2 "Station 1: Figure 1"; answers "Station 1: Figure 1: …" in SECTION H — the title shows only "Station 1" (the figure prints the answer) and the figure link goes inside the hidden interpretation. Drill "C1 PVR" with "Problem: …" / "Solution …" is given reworded in extras.json "calc_items".

Day 19 format (17 Oct 2026, "Updated_V2"): questions "Q01  stem" (two spaces, no dot) in "75 BASE MCQs …" and notebook retests "R01  stem" in "Notebook retests — extra to the 75"; R01 → Q76, R02 → Q77. Key "Q01:C … R01:B". Explanations are split over "Full A/B/C/D rationale" ("Q01  |  Topic  |  Core  |  Best: C", "A: <option> — Not best — reason", "Exam Pearl:", "Why this matters:") and "Notebook retest answers …" ("R01 — R1 repeat repair — Best: B", "ORIGINAL FAILED QUESTION: Day 10 Q8 — name | …", "Pearl:"); the retest source and name are read from there (no extras needed). "Advanced addition — …" Heading-2 teaching placed before Q01 becomes an "Advanced Additions" notes page. "Module N — …" parts are notes pages with a "Module N" eyebrow. Stations "Station 1 — title | DATA: … | INTERPRETATION: …" are split so the interpretation is hidden. "Overdue notebook active recall — Day 13" prompts ("Day 13 P17: …") are paired with the "… post-answer key" part and added as extra recall cards. The numerical-repair drill (3 two-part problems) is given in extras.json "calc_items".

Day 18 five-hour edition (17 Oct 2026, "Five_Hour_Reviewed_Retest_Names_FIXED"): replaces V6. A Title-styled "SECTION N — FIVE-HOUR DEEP-DIVE …" paragraph starts its own part (notes page). Retest explanation headers carry the original question name: "Q76 — Spaced revision | Correct: C | Original failed question: Day 10 Q8 — Neonatal hypoglycemia — CPS versus PES transition windows". Release-review / QA-decision sections → References; "SECTION S — question-by-question second-solve" is QA only (not a page). A note after the Active Recall answer list stays on the Active Recall page.
- Retest notification lines now include that name after the source: "Day 18 Q76 retest Day 10 Q8 (Neonatal hypoglycemia — CPS versus PES transition windows) → Correct + understood → R1 → Improving". extras.json "retests" "from" = "Day N Qn — name".

Day 17 format (15 Oct 2026, "Day17_Revised"): numbered Heading-1 parts ("1. Mechanistic framework" … "18. Limitations"). Unrecognised numbered parts become notes pages titled without the number; "11. MCQs …" and "13. Detailed option-by-option explanations" are MCQ parts; "10. Exam traps" joins Pearls & Traps (each keeps its heading); "Source register" and "APPENDIX — … critique / quality-control" go to References; "4-hour learning plan" to the Overview.
- Questions: heading "Q01  [Basic/Recall]  Topic" with the stem in the next paragraph (the topic is not shown); "[Spaced retest]" marks a notebook retest. Explanations: "Q1 — Correct C | Topic" then "A (Incorrect): …" / "C (CORRECT): …" lines, "Why this question matters:" (its stock sentence "Distinguish the nearest plausible competing option …" is dropped) and "Exam Pearl:". Key "1:C 2:D …" in "12. Answer key" is cross-checked.
- Active Recall: prompts list + an "Active Recall answer key (separate)" sub-heading with an equal-length list are joined into cards. A part title "Active Recall — answer without viewing key" is the prompts part, not an answers part.
- Data stations "Station 1 — Figure 1 | question" + "Answer / interpretation: …": shown as "Station 1 — question"; the linked figure is labelled with the lesion, so the "(Linked: Figure 1 in the study notes.)" note sits inside the hidden interpretation.
- Retest sources come from the "Error-notebook reconciliation" table (Q76 → ERR-D11-Q25; R1 …) via extras.json "retests".

Consolidated packs (Day 16, 14 Oct 2026: "Consolidated Study Pack Days 13–16"): one document = a bundled revision part (Days 13–15 system-end revision) + the new day (Day 16 Cardiology). Built as the new day's portal; extras.json "part_pages": {"pattern": "^PART \\d+ —", "group": "Days 13–15 Revision"} turns the bundled part headings into notes pages in their own sidebar group. Paragraph styles "part" count as page headings and "h1x" as section headings.
- Questions may sit in "SECTION D — QUESTION BOOKLET" and explanations in "SECTION F — FULL OPTION-WISE EXPLANATIONS": the question part is found by title (question booklet / MCQs / questions / revision test) and the explanation part by "EXPLANATION". Answer key "1:D  2:C" (also in table cells) in an "ANSWER KEY" part is cross-checked.
- Explanation header "Q1 — D. <option text>" (checked against the option); "Exam Pearl:" / "Why this question matters:" in any case. When there is no core paragraph, the keyed option's "Correct: …" reason is used as the core.
- A separate "STATION ANSWERS" part ("Station N: …") is folded into each station's hidden interpretation.
- Active Recall written as prompt + "Answer: …" line beneath is joined into cards; a title like "ACTIVE RECALL (answers immediately beneath)" is not a separate answers part.
- Spaced reviews not labelled in the questions are named in extras.json "retests" from the error-notebook reconciliation table ({"13": "Day 11 Q25 — …"} or {"stage": "R2", "from": "…"}).
- A drill whose lines state the answer inline is given whole in extras.json "calc_items" (title, question, working, trap, parts).

Day 15 format (13 Oct 2026):
- Section B tags "[Base]" and "[EXTRA GAP-FILL]" are not difficulty levels (no badge shown); "[CARRY-OVER RETEST]" marks a tracked retest. Gap-fill extras are scored with the rest.
- Section C header "Q1  Answer A   Base", then a restatement "A. <answer text>" (checked against the option), core text, "Trap: …", "Option A — Correct: …" / "Option B — reason" lines, and for retests "Source: Day 8 carry-over (…)". A one-line "Quick key: 1A  2C …" is the answer key for the cross-check.
- ALWAYS read explanations that have no option-by-option lines against their keyed option: in Day 15, five gap-fill extras (Q30, Q40, Q50, Q70, Q79) were keyed to an option their own explanation rejects. extras.json "answer_fixes": {"50": {"answer": "C", "why": "…"}} sets the key to the option the explanation describes; report every such fix to the user.
- When a later edition corrects keys in the Section C headers but leaves the one-line quick key unchanged, list those questions in extras.json "stale_key" (the header answer is used, the quick-key mismatch is not an error) after confirming each header matches its explanation.
- Calculation Drill as a table (# | Problem | Working and answer | Trap): answers come from extras "calc_parts" when the bold answer text mixes numbers and notes.
- Active Recall as two-column tables (prompt | answer), possibly several: all rows become one card list; rows whose "prompt" repeats the answer word-for-word are listed under "FACTS TO RECALL" (no card), and the build warns.
- Quiz pages hide the "Exam pearl" box when a question has no pearl.

Day 14 format (12 Oct 2026):
- Separate key part may be titled "SECTION B — SEPARATE ANSWER KEY"; "Q11 D*" (star = retest) is read like "Q11 D" and cross-checked.
- Retest source line "Error-notebook source / tracking: ERR-D5-Q34; …" gives "Day 5 Q34".
- Recall items numbered "R1. …" are a numbered list like "P1. …".
- "ADDITIONAL DATA-INTERPRETATION PRACTICE" parts go to Data Interpretation; "Practice Station N — topic" titles are shown as "Practice Station N" with the topic behind the reveal, like Visual Stations. A clinical-case workbook inside that part ("… case workbook" heading + "Case N — …" sub-sections) is moved to Clinical Cases.
- Calculation Drill, Day 14 layout: "Drill N" headings with "Data & question:", "Formula, substitution, units & arithmetic:", "Final answer:", "Common trap:". When a problem asks for two quantities, extras.json "calc_parts" gives one answer box per quantity ([{"label", "answer", "unit"}, …]); the drill marks it correct only if every box is right and the ntfy message lists all parts.
- "PRIMARY SOURCE MAP …" and "COMPARATIVE EDITORIAL SUMMARY" go to References.

Day 13 format (11 Oct 2026):
- A retest label line that sits between a stem and its options belongs to that question (a label line between questions marks the next one).
- Section C option lines may be "A:  reason" (colon, option text not repeated); "Correct:" at the start marks the keyed option. Section C retest label lines may carry "Source: ERR-D10-Q8".
- Paragraphs numbered "P1. …" (Active Recall prompts/answers) are read as a numbered list, so prompts and answers pair up.
- "SECTION A2 — … TEACHING CASES" → Clinical Cases; "SOURCE NOTES …", "SOURCE COMPARISON & EDITORIAL AUDIT" → References.

Day 11 format (09 Oct 2026):
- Study parts may also be titled "SECTION A — …" (e.g. "SECTION A — CONCEPTUAL & CLINICAL NOTES", "SECTION A — VISUAL / DATA INTERPRETATION STATIONS"). Only a Section A/B/C whose title mentions MCQs, questions, answer key or explanations is an MCQ part; the questions are read from the first Section A/B part that actually contains numbered questions with A–D options.
- Section C option lines may carry no "Correct/Incorrect" wording ("C. Equipment failure — reason"). The "Qn. Answer X" header is then the key, the keyed option's line is not used as a why-not reason, and the build report says so (mcq.source_fixes). Check that each keyed option's line reads as supporting it. "Correct" must be the whole word ("Corrected age …" is not a marker).
- Stems ending "Refer to Visual A. Refer to Visual Station 1. Visual A — purpose-built …; not a patient image." have those references moved out of the question into the picture caption.
- Retest label may end with "." ("…BASE 75. A 26-week…"); trace-back may read "Notebook trace-back (after answering): ERR-D5-Q34 — DOPE; …; R1 overdue" (ERR-D5-Q34 is shown as Day 5 Q34).

Content rules still apply: show the document text faithfully; do not rewrite medical content. Generic boilerplate "why not" lines are dropped from quiz explanations; pearls labelled "Qn pearl" are matched to question n even if printed under another question. Report such source issues in the update summary.

Notifications (`assets/notify.js`, 14 Oct 2026): never call `fetch('https://ntfy.sh/…')` directly — use `Notify.send(title, tags, body)`. It sends with `keepalive` (survives leaving the page), caps the body below ntfy's 4096-byte limit (over it, ntfy delivers a file attachment instead of text), shows a "Notification sent" / "will retry" toast, and keeps failed sends in the `neetss:ntfy:outbox` localStorage queue, resent on the next page load or when the device comes back online ("(sent N min late)" added to the title). Every page that sends, plus the home page, loads `notify.js`; it is part of the `?v=` asset hash.

Error notebook (`assets/notebook.js`, shared by every quiz page, mock and grand mock): wrong answers are recorded automatically when a test finishes (repeat mistakes counted, retest date +48–72 h, later correct answers mark the entry fixed). The result screen shows a K/C/R/G/S tagging panel; "Save error notes & send" posts a second ntfy message:

Every error-note entry uses exactly this format, one mistake per line:

```text
Day → Question → Chosen answer → Correct answer → Error type → optional note
```

Learning-mode quizzes put the error notes inside the single result notification:

```text
Day 6 Quiz 2 — Q16–Q30
Score: 45 / 60 (75%)
Attempted 15/15 · Correct 12 · Wrong 3 · Skipped 0
Time: 11m 40s

Wrong (3): Day → Question → Chosen → Correct → Type → Note
Day 6 → Q16 → C → B → R → DAT is etiology, not a threshold
Day 6 → Q22 → C → B → K
Day 6 → Q29 → B → A → S (2×)
Total: K1 R1 S1 · Retest: 6–7 Oct 2026
```

Untagged entries show `?` as the type (grand mock before tagging); repeated mistakes add `(2×)` after the type.

Each portal has an Error Notebook page; `notebook.html` combines all days and mocks. New pages must include `assets/notebook.js` and pass a `NB_CTX` ({srcId, label, set, href}).

If a new document uses a Heading 1 the build does not recognise, it becomes a Study Notes page and is listed under `warnings` — review it before committing.
