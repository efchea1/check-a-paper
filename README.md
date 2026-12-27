# Check a paper

Small Python tools to help anyone check published research for themselves.

| File | Use it to |
|---|---|
| `lookup.py` | Look up one topic, paper or trial |
| `screen_papers.py` | Check many papers at once and list things to look at |
| `check_images.py` | Find pictures, or parts of pictures, that appear more than once |

**These tools find questions, not fraud.** A person has to look at every result.

## New to Python? Start here

You can run everything in your browser with Google Colab. It is free, but you need a Google account.

1. Go to [colab.new](https://colab.new) to open a blank notebook.
2. Paste this into the box and press the play button:

   ```
   !git clone https://github.com/efchea1/check-a-paper
   %cd check-a-paper
   !pip install -q -r requirements.txt
   !python lookup.py
   ```

   You should see a list of papers about malaria vaccines. That means it works.
3. To look up your own topic or paper, click the folder icon on the left, open `check-a-paper`, and double-click `lookup.py`. Change the settings at the top and save with Ctrl+S (Cmd+S on a Mac).
4. Click **+ Code**, paste `!python lookup.py`, and press play.

To run the other tools, use `!python screen_papers.py` or `!python check_images.py` in step 4. Results are saved in the `results` folder on the left. Download what you want to keep, because Colab deletes files when the session ends.

**Using Jupyter on your own computer?** Click the green **Code** button on this page, choose **Download ZIP**, and unzip it. In a notebook, run these with your own folder path:

```
%cd C:\path\to\check-a-paper-main
%pip install -q -r requirements.txt
%run lookup.py
```

If it says a file is not found, run the `%cd` line again.

## lookup.py: what it does

1. **Searches for papers** on a topic, using Crossref (any field) and Europe PMC (health and life sciences)
2. **Shows a paper's record**: journal, publisher, year, citations and listed funders. This works for paywalled papers too.
3. **Checks for corrections or retractions**, using Crossref
4. **Looks for a free, legal copy**, using Europe PMC, and gives you links to try on Google Scholar, CORE and PubPeer
5. **Shows a clinical trial's registered main outcomes**, using ClinicalTrials.gov

It does not get around paywalls. If there is no free copy, email the author or ask a library.

## lookup.py: how to use it

1. Install Python 3.
2. Install the one package it needs: `pip install requests`
3. Open `lookup.py` and fill in the settings at the top:

   | Setting | What to put | Example |
   |---|---|---|
   | `SEARCH` | A topic | `"malaria vaccine"` |
   | `DOI` | A paper's DOI or doi.org link | `"10.1000/xyz123"` |
   | `NCT` | A trial's number | `"NCT01234567"` |
   | `RESULTS` | How many papers to show from each search | `10` |

   Leave `SEARCH`, `DOI` or `NCT` as `""` to skip it.
4. Run it: `python lookup.py`

## screen_papers.py: check many papers

1. Install what it needs: `pip install -r requirements.txt`
2. Fill in `TOPIC` or `DOIS` at the top of the file. To include paywalled papers you already have legal access to, put the PDFs in a folder named `my_papers`.
3. Run it: `python screen_papers.py`
4. Open the `results` folder:

| File | What is in it |
|---|---|
| `papers.csv` | Every paper, with correction or retraction notices, and whether it mentions data, code, funding and conflicts |
| `to_look_at.csv` | Percentages and p-values that do not match when recalculated, with the sentence they came from |
| `ai_prompts/` | One file per paper. Give it to ChatGPT, Claude, Gemini or another AI to review the question, methods, analysis, results, conclusions, code, and what later research says |

It reads full text only from open-access papers in Europe PMC (mostly health and life sciences) and from your own PDFs. For other papers it checks the record only.

**Innocent reasons for a mismatch:** rounding, a typo, a one-sided test, a statistical correction such as Greenhouse-Geisser, or a PDF that was read badly.

## check_images.py: check pictures

1. Put PDFs in `my_papers`, or pictures in `my_images`.
2. Run it: `python check_images.py`
3. Open `results/image_matches`. Each file shows two pictures side by side, with the matching areas boxed.

It can find copies that were flipped, rotated, resized, cropped or changed in contrast. It compares only the pictures you give it, not every paper ever published.

**Innocent reasons for a repeat:** the same control shown twice on purpose, the same sample under different settings, a zoomed-in view, a figure reused with credit, or naturally repeating texture.

**It can miss** plain blots with few details, charts, drawings, heavily edited or low-quality pictures, and AI-made pictures.

## When you find something

Anyone has the right to question published research, whoever wrote it or published it. Being careful is what makes people take your question seriously.

1. Open the paper and check it yourself. These tools make mistakes.
2. Read the figure caption and methods. They may explain it.
3. If you can, ask someone who works in that field.
4. Ask the authors, and tell the journal if it looks serious.
5. If it still doesn't add up, you can raise it publicly, for example on [PubPeer](https://pubpeer.com). You don't need the journal's permission. Show your evidence and say what you found, not why you think it happened.

Please don't publish a raw list of flagged papers. Many flags are false alarms, and that can hurt people who did nothing wrong.

## Limits

- No tool covers every paper. Some journals, books, reports and preprints (including arXiv) are not in Crossref.
- `lookup.py` shows only the top results. For a full search, use the websites themselves.
- Search results can include preprints, which have not been peer reviewed.
- If no update is listed, that does not prove a paper is sound.
- A retraction is not proof of fraud. Many are honest mistakes.
- The trial record shown is the current version. For earlier versions, see the record history on ClinicalTrials.gov.
- If something doesn't match, treat it as a question for the authors, not an accusation.

## Fair use of these sites

The tools use official APIs and do not get around paywalls. Go slowly and follow each site's terms. Only use PDFs you are allowed to use, and check the terms before giving one to an AI. Never upload patient data.

## License

MIT
