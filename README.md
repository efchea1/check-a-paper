# Check a paper

A small Python script to help anyone check published research for themselves.

## What it does

1. **Searches for papers** on a topic, using Europe PMC (health and life sciences) and Crossref (any field)
2. **Checks a paper for corrections or retractions**, using Crossref (any field, if the paper has a Crossref DOI)
3. **Shows a clinical trial's registered main outcomes**, using ClinicalTrials.gov

## How to use it

1. Install Python 3.
2. Install the one package it needs: `pip install requests`
3. Open `lookup.py` and fill in the settings at the top:

   | Setting | What to put | Example |
   |---|---|---|
   | `SEARCH` | A topic | `"malaria vaccine"` |
   | `DOI` | A paper's DOI or doi.org link | `"10.1000/xyz123"` |
   | `NCT` | A trial's number | `"NCT01234567"` |

   Leave any setting as `""` to skip it.
4. Run it: `python lookup.py`

## Limits

- It shows only the first five results from each search. For a full search, use the websites themselves.
- Search results can include preprints, which have not been peer reviewed.
- If no update is listed, that does not prove a paper is sound.
- A retraction is not proof of fraud. Many are honest mistakes.
- The trial record shown is the current version. For earlier versions, see the record history on ClinicalTrials.gov.
- If something doesn't match, treat it as a question for the authors, not an accusation.

## Fair use of these sites

The script uses each site's official API. Please go slowly and follow each site's terms.

## License

MIT
