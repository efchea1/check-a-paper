"""Look up published research using free, official APIs.

Fill in any of the three settings below, then run: python lookup.py
Leave a setting as "" to skip that part.
"""
import time

import requests

# ---------------- Change these ----------------
SEARCH = "malaria vaccine"   # a topic, in any field
DOI = ""                     # a paper's DOI, such as 10.1000/xyz123
NCT = ""                     # a trial's number, such as NCT01234567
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
               query=f"({topic}) AND OPEN_ACCESS:y", format="json", pageSize=5)
    papers = data["resultList"]["result"]
    for p in papers:
        print("-", p.get("pubYear"), "|", p.get("title"), "|", p.get("doi", "no DOI"))
    if not papers:
        print("Nothing found.")


def search_all_fields(topic):
    print("\nPapers from any field (Crossref)")
    data = get("https://api.crossref.org/works",
               **{"query.bibliographic": topic, "filter": "type:journal-article", "rows": 5})
    papers = data["message"]["items"]
    for p in papers:
        year = p.get("issued", {}).get("date-parts", [[None]])[0][0]
        title = (p.get("title") or ["No title"])[0]
        print("-", year, "|", title, "|", p["DOI"])
    if not papers:
        print("Nothing found.")


def check_updates(doi):
    print("\nCorrections and retractions (Crossref)")
    doi = doi.strip().split("doi.org/")[-1]  # also accepts a full doi.org link
    paper = get(f"https://api.crossref.org/works/{doi}")["message"]
    print((paper.get("title") or ["No title"])[0])
    updates = {(u.get("label", u["type"]), u["DOI"]) for u in paper.get("updated-by", [])}
    for label, notice in sorted(updates):
        print("-", label, "| https://doi.org/" + notice)
    if not updates:
        print("No updates listed. This does not prove the paper is sound.")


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
            print("Not found. Check the DOI or trial number.")
        else:
            print(f"The site returned error {code}. Wait a minute and try again.")
    except requests.RequestException:
        print("Could not reach the site. Check your internet connection.")


if __name__ == "__main__":
    if SEARCH:
        run(search_health, SEARCH)
        run(search_all_fields, SEARCH)
    if DOI:
        run(check_updates, DOI)
    if NCT:
        run(show_trial, NCT)
    if not (SEARCH or DOI or NCT):
        print("Fill in at least one setting at the top of lookup.py.")
