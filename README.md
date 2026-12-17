# Smart University Assistant
An AI-powered university support and student analytics system (all data fictional).

## Problem and solution
Staff repeatedly answer the same questions and process student records by hand. This app
answers questions from university documents and analyses marks from a CSV file.

## Features and technologies
Document-grounded chatbot with sources, PDF/TXT/DOCX knowledge base, analytics dashboard,
two AI tools, token and cost tracking. Python, Streamlit, pandas, OpenAI SDK, pypdf,
python-docx, pytest.

## Install and run (Python 3.10+)
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
streamlit run app.py
```
In `.env`, set `OPENAI_API_KEY`, `OPENAI_MODEL` (a Chat Completions model with tool calling
that your account can use) and both token prices. For GPT-6 Luna also keep
`OPENAI_REASONING_EFFORT=none`, or requests with tools fail. Analytics works without a key.

Tests: `python tests/make_report.py`

## Architecture
```
app.py (interface)
 ├─ document_processor → rag_engine → ai_assistant → Chat Completions API
 ├─ student_analyzer → ai_tools (also callable by the model)
 └─ cost_tracker
```

## How it works
- **RAG:** files in `data/documents/` are split into chunks of up to 500 characters. BM25
  keyword search picks up to 4, which are sent to the model with the question.
- **API and conversation:** the system prompt, the last 6 messages and the context are sent.
- **Tool calling:** the model requests a function, Python runs it, and the JSON result goes
  back to the model for the final answer.
- **Student data:** total = assignment (20) + midterm (30) + final (50). A student's average
  is the mean of their course totals. Class average is the mean of all course records.
  Grades: A ≥90, B ≥80, C ≥70, D ≥60, F below 60. Pass ≥60. Edit `GRADE_THRESHOLDS` and
  `PASS_MARK` in `src/student_analyzer.py`, and the grading policy document to match.
- **Cost:** API-reported tokens × your configured prices per million. This is an estimate.

## Example questions
See `docs/sample_questions.md`.

## Screenshots
Add your own here after running the app.

## Security
`.env` is ignored by git. API logs record only the error type. Uploads are checked for
type, size and readable text. Use fictional records only.

## Limitations
- Chat needs a working API, and questions and excerpts are sent to the provider.
- Keyword search misses synonyms and works for English only. Answers can still be wrong.
- "Sources consulted" lists retrieved files, not proof that each supports the answer.
- There is no login: anyone using the app can view any record and add documents.
- History and usage totals last for one browser session. Scanned PDFs are not supported.

## Upload to GitHub
Create an empty repository on github.com, then in this folder:
```bash
git init
git add .
git status                       # confirm .env is NOT listed
git commit -m "Smart University Assistant"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/Smart-University-Assistant.git
git push -u origin main
```

## Requirement checklist
| Requirement | File |
|---|---|
| Interface, chatbot, dashboard | app.py |
| Document processing | src/document_processor.py |
| Retrieval | src/rag_engine.py |
| API, conversation, errors | src/ai_assistant.py |
| Student analytics | src/student_analyzer.py |
| Tool calling | src/ai_tools.py, src/ai_assistant.py |
| Token and cost tracking | src/cost_tracker.py |
| Sample data | data/ |
| Tests and report | tests/, docs/testing_report.md |
| Questions and answers | docs/sample_questions.md |
| Documentation, limitations | README.md |
