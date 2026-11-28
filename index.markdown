---
layout: default
title: Home
nav_order: 1
description: "UVA CS Advising Guide"
permalink: /
---

# UVA CS Advising Guide

<img style="float: right;" src="/assets/images/qrcode.png" alt="QR code linking to uvacsadvising.org">

This website is maintained by the faculty and staff of the Department of Computer Science and is intended to be a resource for students, faculty, staff, and prospective students who have questions regarding the undergraduate programs offered by the department.  We work to keep this website as up-to-date as possible, but if there are any conflicts between this website and official resources provided by the University of Virginia (e.g., information from the Registrar's Office, the official Academic Record, etc.), the official resources should be considered the authoritative source.  Please report any discrepancies or suggestions for other content to [{{ site.data.contacts.bscs_director.email }}](mailto:{{ site.data.contacts.bscs_director.email }}).

## Common questions

- [How do I graduate early?]({{ site.baseurl }}/graduating-early.html)
- **Declaring:** [BSCS]({{ site.baseurl }}/bscs.html#declaring-the-major) · [BACS]({{ site.baseurl }}/bacs/declaring.html) · [CS minor]({{ site.baseurl }}/minor.html#declaring-the-cs-minor) · [AI concentration]({{ site.baseurl }}/ai-concentration.html#declaring-the-ai-concentration) · [second major]({{ site.baseurl }}/advising.html#help-with-declaring-a-second-major--double-major)
- **Courses:** [what's offered this term (special topics)]({{ site.baseurl }}/special-topics/) · [which CS 1 course should I take?]({{ site.baseurl }}/courses.html#which-cs1-course-should-i-take) · [prerequisite chart]({{ site.baseurl }}/courses.html#cs-course-prerequisite-chart)
- **Credit:** [transfer a course]({{ site.baseurl }}/transfer.html) · [place out of CS 1110 or CS 2100]({{ site.baseurl }}/placeout.html) · [AP/IB credit]({{ site.baseurl }}/courses.html#apibdual-enrollment-credit) · [missing or replacement credits]({{ site.baseurl }}/policies.html#missingreplacement-credits-policy)
- **Registration:** [overload hours]({{ site.baseurl }}/advising.html#help-with-taking-overload-credit-hours) · [get into a full course]({{ site.baseurl }}/advising.html#help-with-getting-into-a-course) · [take a graduate course]({{ site.baseurl }}/advising.html#help-with-taking-a-graduate-course-as-an-undergrad) · [5th-year master's (UVAccelerate)]({{ site.baseurl }}/uvaccelerate.html)
- **Other:** [study abroad]({{ site.baseurl }}/advising.html#help-with-studying-abroad) · [something wrong in SIS or Stellic]({{ site.baseurl }}/advising.html#help-with-issues-in-sis) · [undergraduate research]({{ site.baseurl }}/ug_research.html) · [all help topics]({{ site.baseurl }}/advising.html#find-help-by-situation)

## This term: {{ site.data.current_term.current.label }}

- [Special topics courses, undergraduate and graduate]({{ site.baseurl }}/special-topics/)

### Walk-in CS advising hours ({{ site.data.current_term.advising_hours.term_label }})

Advising staff:

{% for h in site.data.current_term.advising_hours.staff -%}
{% if h.slots -%}
- {{ h.day }} w/ {{ site.data.contacts[h.who].name }} in {{ h.room }}:{% for s in h.slots %}
  - {{ s.time }}{% if s.note %} ({{ s.note }}){% endif %}{% endfor %}
{% else -%}
- {{ h.day }}: {{ h.time }} w/ {{ site.data.contacts[h.who].name }} in {{ h.room }}
{% endif -%}
{% endfor %}
Peer advisors ({{ site.data.current_term.advising_hours.peer.term_label }}):

{% for s in site.data.current_term.advising_hours.peer.slots -%}
- {{ s.days }}: {{ s.time }} in {{ s.place }}
{% endfor %}
## Where do I go for help?

- First, use the search bar above and search this online guide!  Most answers are here!
- For questions about CS topics, CS research, opportunities in graduate school, aligning career goals with department courses, etc, please reach out to your assigned faculty advisor that you see listed in SIS or Stellic.
- For questions about applying for jobs, help with your resume, internships, etc, please contact [the Career Development Center](https://engineering.virginia.edu/offices-programs/center-engineering-career-development).
- For questions about navigating academic policies or getting help with University resources (e.g., CAPS, SDAC), please contact {{ site.data.contacts.grimes.name }} ([{{ site.data.contacts.grimes.email }}](mailto:{{ site.data.contacts.grimes.email }})), or email [{{ site.data.contacts.cs_office.email }}](mailto:{{ site.data.contacts.cs_office.email }}).
- For questions about SIS or Stellic (exceptions, how things count, etc.), department resources, processing academic forms, taking placement exams, space reservations, listservs, graduation, etc., please email [{{ site.data.contacts.cs_office.email }}](mailto:{{ site.data.contacts.cs_office.email }}).
- For questions about exceptions to your degree program (e.g., substituting courses for other requirements), please email your appropriate program director. For graduating early, see [Graduating Early]({{ site.baseurl }}/graduating-early.html).

{: .note }
The information contained on this website is for informational purposes only. The Undergraduate Record and Graduate Record represent the official repository for academic program requirements. These publications may be found at [http://records.ureg.virginia.edu/](http://records.ureg.virginia.edu/index.php).
