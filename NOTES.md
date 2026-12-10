Broke: min_years kept the last number, so "0-2 yrs" and "1-3 years" were not freshers (2 and 3).
Broke: city aliases were matched before case-folding, so "Bangalore" never became Bengaluru.
Broke: dedupe compared company, title, and city with exact case, so a utm_ link looked like a new post.
Changed: min_years returns the smallest number. Fresher and Internship stay 0.
Changed: cities are stripped and case-folded, then aliased. Dedupe uses that key plus the url with tracking params removed.
Changed: search(jobs, city=None, role_contains=None, fresher_only=True) and GET /jobs?city=Pune&q=analyst, newest first. Run: python -m jobfeed.server
Threw away: collapsing same title + company + city when the urls differ. In this file those are different openings, often fresher vs senior.
Vercel deploy failed until a WSGI app was set: tool.vercel.entrypoint = jobfeed.server:app. Tests: pytest -q, 3 passed.
Added a phone-first page. A browser opening /jobs sees the list; curl still gets JSON.
