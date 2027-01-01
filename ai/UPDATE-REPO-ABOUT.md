# Update Repo About

`gh repo create` does NOT set any of this. Skipping it is not cosmetic --
the consistency tests hit the GitHub API in CI and FAIL on the very first
push if the topics are missing (test_topics.py).

## Description
Scraper automat pentru locurile de muncă E-VORTECH HOLDINGS S.R.L. (CIF: 52284673) — extrage de pe https://www.e-vortech.com/career, validează via ANAF și publică pe peviitor.ro

## Topics (exactly 2, per TOPICS.md)
- job-seeker-ro-spider
- peviitor-ro

## Topics and description
No GitHub Pages site and no homepage URL.
```
gh repo edit <owner>/<repo> --add-topic job-seeker-ro-spider --add-topic peviitor-ro \
  --description "Scraper pentru E-VORTECH HOLDINGS S.R.L. - peViitor.ro"
```

## Workflow file
`.github/workflows/scrape.yml`
