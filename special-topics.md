---
layout: default
title: Special Topics
parent: Courses and Credit
nav_order: 1
permalink: /special-topics/
summary: "Undergraduate and graduate special topics courses (CS x501) this term, refreshed from SIS."
---

# CS Special Topics Courses
{: .no_toc }

Special topics courses (CS 1501, 2501, 3501, 4501 for undergraduates and CS 6501 for graduate students) change from term to term. The lists below come straight from SIS and refresh automatically, so new sections appear here without anyone editing this page. Descriptions and prerequisites are provided by instructors and are added as they arrive. Whether a course counts as a CS elective is governed by the [CS Elective Policy]({{ site.baseurl }}/policies.html#cs-elective-policy).

{% for t in site.data.current_term.special_topics_terms %}{% include special_topics.html term=t %}
{% endfor %}
