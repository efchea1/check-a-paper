# Check a paper

A small Python script to help anyone check published research for themselves.

## What it does

1. **Searches for papers** on a topic, using Europe PMC (mostly health and life sciences)
2. **Checks a paper for corrections or retractions**, using Crossref (any field, if the paper has a Crossref DOI)
3. **Shows a clinical trial's registered main outcomes**, using ClinicalTrials.gov

## How to use it

1. Install Python 3.
2. Install the one package it needs: `pip install requests`
3. Open `lookup.py` and change three things:
   - the search phrase (the example is "malaria vaccine")
   - `PASTE_DOI_HERE`: the paper's DOI, such as `10.1000/xyz123`
   - `PASTE_NCT_NUMBER_HERE`: the trial's number, such as `NCT01234567`
4. Run it: `python lookup.py`

No DOI or trial number? Delete that numbered section from the script before you run it.

## Limits

- If no update is listed, that does not prove a paper is sound.
- A retraction is not proof of fraud. Many are honest mistakes.
- The trial record shown is the current version. For earlier versions, see the record history on ClinicalTrials.gov.
- If something doesn't match, treat it as a question for the authors, not an accusation.

## Fair use of these sites

The script uses each site's official API. Please go slowly and follow each site's terms.

## License

MIT
