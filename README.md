# Scheme Finder

Describe your situation in **Telugu, Hindi or English** and see which Indian government schemes you may qualify for, with the reason and a link to the source. Then ask questions about a scheme and get answers taken from the official documents, with quotes.

It covers 52 schemes: 38 central and 14 from Telangana.

> This is guidance, not a decision. Only the government office can confirm eligibility.

## How it works

```
message -> hide private numbers -> read facts -> check fixed rules -> ranked answer + next questions
                                   (AI or words)  (plain code, no AI)
```

1. **Private numbers are removed.** Numbers that look like Aadhaar or phone numbers, and emails, are hidden before anything else reads the text. Names are not detected, so the page asks people not to type them.
2. **One AI request turns the message into facts** such as age, income and work. Each fact must come with a quote that really appears in the message, or it is thrown away. Without an AI key, simple word matching is used.
3. **Plain code checks eligibility.** Each rule gives yes, no or *not known yet*. The AI never decides who qualifies.
4. **The app asks the most useful question next:** the missing fact that would settle the most undecided schemes.
5. **Search ranks the results** by how close they are to the person's own words. It uses character n-gram TF-IDF, which copes with changing word endings in Telugu and Hindi.

### Questions and answers (RAG)

```
question -> semantic + keyword + scheme-name search over 1,113 official passages -> AI answer -> quote and number check
```

- **Documents:** 35 official documents are split into short passages. Newspaper pages are left out.
- **Search across languages:** `multilingual-e5-small` runs on your computer, so a Telugu or Hindi question can find English text. Three rankings are joined with reciprocal rank fusion.
- **Checked answers:** an answer is shown only if its quotes really appear in the passages and every number in it appears in a cited passage. Otherwise the app says the documents do not clearly answer the question. These checks catch invented quotes and numbers, but not every possible mistake in wording.
- **Without AI,** the app shows the closest passages instead.

The user can remove any fact the app got wrong. Nothing is saved on the server.

## Results so far

The test data is 36 made-up people, each written in three languages (108 messages). 12 people were used for improving the app and 24 (72 messages) were kept for the final test.

| Final test, 72 messages | Suggested schemes that were right | Right schemes that were found |
|---|---|---|
| Keyword search only (top 8) | 15.3% (88/576) | 48.1% (88/183) |
| Word matching + rules, no AI (first run) | 97.0% (159/164) | 82.8% (159/192) |
| **AI reader + rules** (`openai/gpt-oss-120b`) | **97.2% (174/179)** | **95.1% (174/183)** |

With AI, the share of right schemes found was 98% in English, 95% in Hindi and 92% in Telugu.

**Finding the right official passage** (16 final questions in three languages, top 5 passages, all documents searched):

| Search | English | Hindi | Telugu | Total |
|---|---|---|---|---|
| Keywords only | 14/16 | 0/16 | 0/16 | 14/48 |
| Meaning only | 13/16 | 14/16 | 14/16 | 41/48 |
| All three rankings | 14/16 | 14/16 | 14/16 | **42/48** |

This was run once on questions not used for tuning.

**Written AI answers** (16 final questions, one language each, plus 6 off-topic questions):

- 12 of 16 cited a passage from the right scheme that contained the expected fact.
- Of the other 4, one was declined, two were correct but incomplete, and one missed the point: it gave the interest cap on education loans instead of the 3% interest support.
- All 6 off-topic questions were refused.

The quote and number checks cannot catch an answer that is true but does not answer the question. All answers are in `eval/answers_final.jsonl`. Reading them is also how the PMAY-Gramin error was found.

Read these numbers with care:

- After these runs, two schemes were corrected: PMAY-Gramin and PM crop insurance are not currently run in Telangana. The AI and keyword rows were rescored from the same saved replies (before: 183/188 right and 183/192 found). The word-matching row still uses the rules from before that change, so its total is 192 instead of 183.
- One author wrote the messages, the word patterns and the rules, so real messages will be harder.
- The "right" schemes are what the rules give for the correct facts. This measures reading and matching. The rules are checked separately by hand-worked cases for all 52 schemes in `tests/test_rules.py`.
- The word-matching row is its first and only unseen run (`eval/first_run_word_matching.json`). Errors seen there, such as "B.Sc" being read as "SC" in Hindi and Telugu, were fixed afterwards, so running it again gives a higher score that is no longer a fair test.

## Run it (Windows)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\build_corpus.py
.venv\Scripts\python -m uvicorn app.main:app --port 8020
```

The third command downloads the search model (about 135 MB) and reads the official pages. It is needed only for questions and answers.

Open http://localhost:8020. To turn on the AI reader, copy `.env.example` to `.env`, then add your key and model.

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m eval.run_eval --split tune --reader ai
.venv\Scripts\python -m eval.run_eval --split test --reader ai
.venv\Scripts\python -m eval.run_retrieval --split test
.venv\Scripts\python -m eval.run_answers
```

Each message uses one AI request. Progress is saved, so if you reach a daily limit, run the same command again later.

## Scheme data

`scripts/build_schemes.py` holds every rule with its source and the date it was checked. Run it after a change to rebuild `data/schemes.json`. `scripts/check_sources.py` opens every source and reports pages that no longer contain the text a rule was based on.

On 28 December 2026:

- 50 schemes were checked against the text of an official page.
- PM Kisan Maandhan was seen only in a search summary, because its site has a broken security certificate.
- Indiramma Kutumba Jeevitha Bima is based on a newspaper report.

The app shows a warning on the last two. myScheme was not used, because its terms forbid automated tools.

## Known limits

- Three official sites could not be read automatically because of certificate problems, so questions about PM Kisan Maandhan, the Senior Citizens' Savings Scheme and Sukanya Samriddhi may not be answered.
- Rules are simplified. Conditions the app does not check are listed under "Also check" on each result, in English only.
- State schemes cover Telangana only, and not every scheme is included. Indiramma Indlu and AICTE Pragati/Saksham were left out because their sources disagreed.
- It reads one person at a time.
- The Telugu and Hindi wording was written and checked with an AI assistant. No fluent speaker has reviewed it independently.
