"""Add every pinned repo that is not yet in the Featured table. Existing rows are never changed or removed."""
import json
import os
import re
import urllib.request

USER = "foqunty"
QUERY = """{user(login:"%s"){pinnedItems(first:6,types:REPOSITORY){nodes{... on Repository{
  name description homepageUrl url isPrivate}}}}}""" % USER

req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY}).encode(),
                             headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
pinned = json.load(urllib.request.urlopen(req))["data"]["user"]["pinnedItems"]["nodes"]

readme = open("README.md", encoding="utf-8").read()
start, end = readme.index("<!-- featured:start -->"), readme.index("<!-- featured:end -->")
table = readme[start:end]
rows = []
for repo in pinned:
    if repo.get("isPrivate") or re.search(rf"github\.com/{USER}/{re.escape(repo['name'])}[)/#]", table, re.I):
        continue
    title = repo["name"].replace("-", " ").replace("_", " ")
    desc = (repo.get("description") or "").strip().rstrip(".") or "Personal website"
    live = f" [Live]({repo['homepageUrl']})" if repo.get("homepageUrl") else ""
    rows.append(f"| [**{title}**]({repo['url']}) | {desc}.{live} |")
if rows:
    table = table.rstrip("\n") + "\n" + "\n".join(rows) + "\n\n"
    open("README.md", "w", encoding="utf-8").write(readme[:start] + table + readme[end:])
print(f"added {len(rows)} row(s)")
