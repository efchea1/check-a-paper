"""Look up published research using free, official APIs.

Fill in any of the settings below, then run: python lookup.py
Leave a setting as "" to skip that part.
"""
import time
from urllib.parse import quote

import requests

# ---------------- Change these ----------------
SEARCH = "malaria vaccine"   # a topic, in any field
DOI = ""                     # a paper's DOI, such as 10.1000/xyz123
NCT = ""                     # a trial's number, such as NCT01234567
RESULTS = 10                 # how many papers to show from each search
# ----------------------------------------------


def get(url, **params):
    """Fetch JSON. Wait and retry if the site says to slow down."""
    for wait in (5, 15, 30, 0):
        r = requests.get(url, params=params, timeout=30)
        if r.status_code != 429 or wait == 0:  # 429 = too many requests
            break
        time.sleep(wait)
    r.raise_for_status()
    return r.json()


def search_health(topic):
    print("\nOpen-access health and life science papers (Europe PMC)")
    data = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
               query=f"({topic}) AND OPEN_ACCESS:y", format="json", pageSize=RESULTS)
    papers = data["resultList"]["result"]
    for p in papers:
        print("-", p.get("pubYear"), "|", p.get("title"), "|", p.get("doi", "no DOI"))
    if not papers:
        print("Nothing found.")


def clean_doi(doi):
    """Accept a plain DOI or a full doi.org link."""
    return doi.strip().split("doi.org/")[-1]


def search_all_fields(topic):
    print("\nPapers from any field (Crossref)")
    data = get("https://api.crossref.org/works",
               **{"query.bibliographic": topic, "filter": "type:journal-article", "rows": RESULTS})
    papers = data["message"]["items"]
    for p in papers:
        year = p.get("issued", {}).get("date-parts", [[None]])[0][0]
        title = (p.get("title") or ["No title"])[0]
        journal = (p.get("container-title") or ["journal not listed"])[0]
        print("-", year, "|", title, "|", journal, "|", p["DOI"])
    if not papers:
        print("Nothing found.")


def show_paper(doi):
    """Show the basic record, even if the paper is behind a paywall."""
    print("\nPaper record (Crossref)")
    doi = clean_doi(doi)
    paper = get(f"https://api.crossref.org/works/{quote(doi)}")["message"]
    title = (paper.get("title") or ["No title"])[0]
    print("Title:    ", title)
    print("Journal:  ", (paper.get("container-title") or ["not listed"])[0])
    print("Publisher:", paper.get("publisher", "not listed"))
    print("Year:     ", paper.get("issued", {}).get("date-parts", [[None]])[0][0])
    print("Cited by: ", paper.get("is-referenced-by-count", 0), "papers in Crossref")
    funders = sorted({f["name"] for f in paper.get("funder", [])})
    print("Funders:  ", ", ".join(funders) or "not listed (check the paper itself)")

    print("\nCorrections and retractions (Crossref)")
    updates = {(u.get("label", u["type"]), u["DOI"]) for u in paper.get("updated-by", [])}
    for label, notice in sorted(updates):
        print("-", label, "| https://doi.org/" + notice)
    if not updates:
        print("No updates listed. This does not prove the paper is sound.")

    print("\nMore places to look (open these in your browser)")
    print("- Journal page:        https://doi.org/" + quote(doi))
    print("- Other free versions: https://scholar.google.com/scholar?q=" + quote(title))
    print("- Repository copies:   https://core.ac.uk/search?q=" + quote(title))
    print("- Comments on PubPeer: https://pubpeer.com/search?q=" + quote(doi))


def find_free_copy(doi):
    """List legal free copies that Europe PMC knows about."""
    print("\nFree legal copies (Europe PMC, mostly health and life sciences)")
    data = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
               query=f'DOI:"{clean_doi(doi)}"', format="json", resultType="core")
    found = set()
    for p in data["resultList"]["result"]:
        for link in p.get("fullTextUrlList", {}).get("fullTextUrl", []):
            if link.get("availability") in ("Open access", "Free") and "doi.org/" not in link["url"]:
                found.add(link["url"])
    for url in sorted(found):
        print("-", url)
    if not found:
        print("None found here. Search the title on Google Scholar, email the author, or ask a library.")


def show_trial(nct):
    print("\nRegistered main outcomes, current version (ClinicalTrials.gov)")
    trial = get(f"https://clinicaltrials.gov/api/v2/studies/{nct.strip().upper()}")
    section = trial["protocolSection"]
    print(section["identificationModule"]["briefTitle"])
    outcomes = section.get("outcomesModule", {}).get("primaryOutcomes", [])
    for o in outcomes:
        print("-", o["measure"], "|", o.get("timeFrame", "no time frame given"))
    if not outcomes:
        print("No main outcomes listed.")


def run(part, value):
    """Run one part. If it fails, explain why and carry on."""
    try:
        part(value)
    except requests.HTTPError as e:
        code = e.response.status_code
        if code in (400, 404):
            print("Not found. Check for typos.")
            if part is show_paper:
                print("Some DOIs, such as arXiv ones, are not in Crossref.")
                print("Paste the DOI at https://doi.org to open those.")
        else:
            print(f"The site returned error {code}. Wait a minute and try again.")
    except requests.RequestException:
        print("Could not reach the site. Check your internet connection.")


if __name__ == "__main__":
    if SEARCH:
        run(search_health, SEARCH)
        run(search_all_fields, SEARCH)
    if DOI:
        run(show_paper, DOI)
        run(find_free_copy, DOI)
    if NCT:
        run(show_trial, NCT)
    if not (SEARCH or DOI or NCT):
        print("Fill in at least one setting at the top of lookup.py.")
