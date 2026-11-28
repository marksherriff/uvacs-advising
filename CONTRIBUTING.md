# Maintaining uvacsadvising.org

Jekyll + Just the Docs, deployed by GitHub Pages. Edit Markdown, open a pull request (faculty) or push (site owners).

## Where does it go?

| If... | It goes in... |
|---|---|
| The CS department sets and enforces the rule | **Policies and Procedures** (`policies.md` or its own child page) |
| It is "who do I ask / how do I do X" | **Get Help** (`advising.md`) |
| The College, SEAS or the University owns the rule | A short pointer + link in **Get Help**. Do not copy the rule. Link it through `_data/externallinks.yml` |
| It is about a degree, minor or concentration | **Programs** |
| It is about courses, credit, transfer or placement | **Courses and Credit** |
| It is research, UVAccelerate, TAs, talks | **Opportunities** |

## Each term (about 10 minutes)

1. Edit `_data/current_term.yml`: update `current`, `special_topics_terms` (add the upcoming term, drop the finished one) and `advising_hours`.
2. A weekly GitHub Action (`.github/workflows/update-special-topics.yml`) refreshes `_data/special_topics/<term>.yml` from SIS and opens a pull request. The PR body lists sections still needing a description.
3. Fill in descriptions, prerequisites and websites in `_data/special_topics_details.yml` (SIS does not provide them). Descriptions are carried forward when the same topic, instructor and level is offered again; check them.
4. Run it by hand any time: `python3 _scripts/update_special_topics.py --from-config` (needs PyYAML and requests). Tests: `python3 -m unittest _scripts/test_update_special_topics.py`.

Never hand-edit `_data/special_topics/*.yml`; it is regenerated.

## People and links

- Names and emails: `_data/contacts.yml`. Write pages in terms of roles and use `{{ site.data.contacts.<key>.name }}` or `{% include contact.html who="<key>" %}`.
- External URLs: `_data/externallinks.yml`, referenced as `{{ site.data.externallinks.<key> }}`.
- `last_reviewed:` in a page's front matter shows a "Last reviewed" date; update it when a person has actually checked the page.
