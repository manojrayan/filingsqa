# FilingsQA

Ask plain-English questions about company filings — and get answers pulled
straight from the actual documents, with the sources cited.

> *"What are SBIN's key risk factors?"*
> → a clear answer, drawn from the real annual report, with a note pointing you
> to exactly where it came from.

No made-up numbers. If the filing doesn't say it, the app tells you so instead
of guessing. For anything money-related, that honesty is the whole point.

---

## Why I built this

Regular AI chatbots answer from memory. That's fine for trivia, but dangerous
for financial filings — they'll sometimes state a number with total confidence
that was never in the report. When you're researching a stock, that's a real
problem.

So I built FilingsQA around a simple idea: **make the AI read the source before
it answers.** Think of it like an open-book exam. Instead of a student answering
from memory and bluffing, they look up the exact page first, then write the
answer with the book open. That's all this is — the AI gets the open book.

The technical name for this approach is **RAG** (Retrieval-Augmented
Generation), and it's one of the most in-demand skills in AI right now.

---

## How it works (in plain English)

Here's the whole thing, start to finish. Seven steps, no jargon:

**1. The big idea.**
Before answering, the app goes and fetches the relevant pages from the real
filing, hands them to the AI, and says *"answer using only this."* Open-book
exam.

**2. Slice the filings into small pieces.**
A 200-page report is too big to use all at once, so it gets cut into small,
readable chunks. Like tearing out just the few pages that matter instead of
photocopying the whole textbook.

**3. Turn each piece into "meaning coordinates."**
Computers think in numbers, not words. So every chunk is converted into a list
of numbers that captures its *meaning*. Pieces about similar topics end up with
similar numbers — like pins dropped on a map, where everything about "risk"
clusters in one neighborhood.

**4. Store everything in a smart cabinet (Qdrant).**
All those pieces go into a special database that's brilliant at one thing:
finding the chunks closest in *meaning* to whatever you ask — instantly, even
across thousands of them. It's a filing cabinet where the folders organize
themselves by topic. It can also filter by company and year, so you can say
"only look in the SBIN 2024 folder."

**5. Ask a question.**
Your question gets turned into a pin on the same map, and the cabinet grabs the
handful of chunks sitting closest to it. Like a librarian who walks straight to
the five right shelves instead of reading every book.

**6. Write a grounded, cited answer.**
Those few chunks plus your question go to the AI, with strict instructions:
*answer using only these pages, cite where each fact came from, and if the
answer isn't here, say so — don't guess.* That last rule is what keeps it
honest.

**7. Prove it actually works.**
A tool called RAGAS automatically grades the answers — checking whether every
claim is backed by the source, whether it answered the actual question, and
whether the right pages were pulled. Numbers, not vibes. Most demo projects skip
this part. This one doesn't.

That's the entire system. Nothing more mysterious than: **slice the document →
understand its meaning → store it → find the right bit → answer from it → check
the work.**

---

## Why RAG, and not just a chatbot?

Fair question — a normal AI chatbot can already talk about finance. So what does
all this retrieval machinery actually buy you? Four things that matter:

1. **No made-up numbers.** A plain chatbot will state a revenue figure with total
   confidence even if it was never in the report. RAG forces it to read the real
   page first. For anything money-related, that's the whole ballgame.
2. **It knows the newest stuff.** A chatbot's knowledge is frozen on the day it
   was trained — it never saw this quarter's filing. RAG lets it answer about
   documents it has never seen before. Just drop them in.
3. **It shows its sources.** You can click through and check. A plain chatbot
   gives you a paragraph and a "trust me."
4. **It's cheap to keep current.** New filing? Add the PDF, rebuild the index,
   done. No expensive retraining.

To be honest about it, RAG isn't always the right tool. If a document is small
enough to just paste into the AI in one go, you don't need any of this. And if
you wanted the AI to *write in a particular style*, that's a different technique
(fine-tuning) — RAG adds *knowledge*, not *writing skills*.

But this project is the textbook case where RAG wins: a large, growing pile of
documents, where the answers have to be factual, cited, and always up to date.
That's exactly what it's built for.

---

## The tech stack (and why)

Everything runs **for free on your own machine**. You only need a paid API key
if you want to swap in a cloud model for a "production" version — and that's a
one-line change.

| Job                  | Tool used                          | Why                                      |
|----------------------|------------------------------------|------------------------------------------|
| Tie it all together  | LlamaIndex                         | The standard toolkit for building RAG    |
| Understand meaning   | BAAI `bge-small` embeddings        | Strong, free, runs on a normal laptop    |
| Store & search       | Qdrant                             | Fast, free, great at filtered search     |
| Write the answer     | Ollama (Llama 3)                   | Runs locally, costs nothing              |
| Grade the answers    | RAGAS                              | Proves quality instead of just claiming it |
| Simple web app       | Streamlit                          | A clean demo in a few lines              |

---

## Try it yourself

```bash
# 1. Install
pip install -r requirements.txt

# 2. Start the database and the AI model (in separate terminals)
docker run -p 6333:6333 qdrant/qdrant
ollama pull llama3.1 && ollama serve

# 3. Drop some filings into data/filings/
#    Name them like  SBIN_FY2024.pdf  so the app knows the company and year

# 4. Build the searchable index
python -m src.ingest

# 5. Ask a question
python -m src.query "What are SBIN's key risk factors?"

# 6. Or launch the web app
streamlit run app.py

# 7. Check how good the answers are
python -m eval.evaluate
```

Where to find free filings (SEC 10-Ks, Indian annual reports) is explained in
[`scripts/GET_DATA.md`](scripts/GET_DATA.md).

---

## What this project shows

- It reads real documents and answers from them — no hallucinated numbers.
- It **cites its sources** and **admits when it doesn't know**.
- It comes with **actual quality scores**, not just a "looks good to me."
- Every choice (why Qdrant, why these chunk sizes, why hybrid search next) is a
  deliberate decision I can explain — which matters more than the code itself.

Want the full design reasoning? See [`APPROACH.md`](APPROACH.md).

---

## Results

<!-- Run `python -m eval.evaluate` and paste your real numbers / screenshot here. -->

| Metric             | Score | What it means                                  |
|--------------------|-------|------------------------------------------------|
| Faithfulness       | _TBD_ | Are the answers backed by the source text?     |
| Answer relevancy   | _TBD_ | Did it answer the actual question asked?        |
| Context precision  | _TBD_ | Were the right chunks retrieved?                |

*(Scores from RAGAS on a sample set of questions. Replace once you've run it.)*

---

## What's next

A few upgrades I'm planning, each a meaningful step up in retrieval quality:

- **Hybrid search** — combine meaning-based search with exact keyword matching,
  so specific terms (tickers, ratios, exact figures) never slip through.
- **Reranking** — a second pass that reorders results so the very best chunk
  lands on top.
- **Pick-a-company filter** in the web app.
- **A self-correcting loop** — if the quality score on an answer comes back low,
  the system re-searches and tries again.
