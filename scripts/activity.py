"""Redraw the activity cards from the public GitHub contribution calendar."""
import datetime as dt
import json
import os
import re
import urllib.request

query = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }"""
request = urllib.request.Request(
    "https://api.github.com/graphql",
    json.dumps({"query": query, "variables": {"login": os.environ["GH_LOGIN"]}}).encode(),
    {"Authorization": "bearer " + os.environ["GH_TOKEN"]},
)
with urllib.request.urlopen(request, timeout=30) as response:
    calendar = json.load(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]

total = calendar["totalContributions"]
today = dt.date.today()
when = f"{today:%B} {today.day}, {today.year}"

for path in ("assets/activity.svg", "assets/activity-dark.svg"):
    with open(path, encoding="utf-8") as file:
        head = re.match(r"<svg.*?</style>", file.read(), re.S).group(0)  # keeps the font and colors
    body = ('<rect x="0" y="0" width="860" height="220" rx="28" class="bg"/>'
            '<text x="26" y="48" class="h">GitHub activity</text>'
            f'<text x="26" y="82">{total} contributions in the last year, as of {when}</text>')
    for column, week in enumerate(calendar["weeks"]):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            row = dt.date.fromisoformat(day["date"]).isoweekday() % 7
            opacity = 1 if count > 100 or not count else 0.8 if count > 25 else 0.6 if count > 10 else 0.4
            body += (f'<rect x="{34 + column * 15}" y="{100 + row * 15}" width="11" height="11" '
                     f'rx="{3 if count else 5.5}" class="{"p" if count else "w"}" opacity="{opacity}"/>')
    with open(path, "w", encoding="utf-8") as file:
        file.write(head + body + "</svg>")
