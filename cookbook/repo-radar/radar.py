"""Keep a searchable shortlist of GitHub repositories in Hindsight."""

import argparse
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def repository(value):
    slug = value.strip().removeprefix("https://github.com/").rstrip("/").removesuffix(".git")
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", slug) or slug.split("/")[1] in (".", ".."):
        raise argparse.ArgumentTypeError("Use owner/repo or https://github.com/owner/repo")
    return slug.lower()


def post(bank, path, payload):
    base = os.getenv("HINDSIGHT_API_URL", "http://localhost:8888").rstrip("/")
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("HINDSIGHT_API_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    url = f"{base}/v1/default/banks/{quote(bank, safe='')}/{path}"
    request = Request(url, data=json.dumps(payload).encode(), headers=headers)
    with urlopen(request, timeout=180) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", default="repo-radar", help="Memory bank (default: repo-radar)")
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("save", help="Save or replace a repository note")
    save.add_argument("repo", type=repository)
    save.add_argument("note")
    commands.add_parser("find", help="Find matching memories and their sources").add_argument("question")
    commands.add_parser("ask", help="Ask Hindsight to reason over saved notes").add_argument("question")
    args = parser.parse_args()

    try:
        if args.command == "save":
            link = f"https://github.com/{args.repo}"
            item = {
                "document_id": args.repo,
                "content": f"Repository: {args.repo}\nURL: {link}\nProject note: {args.note}",
                "metadata": {"url": link},
            }
            result = post(args.bank, "memories", {"items": [item], "async": False})
            if not result["success"]:
                raise SystemExit("Hindsight could not retain this note.")
            print(f"Saved {args.repo} in {args.bank}.")
        elif args.command == "find":
            result = post(args.bank, "memories/recall", {"query": args.question})
            for fact in result["results"]:
                print(f"- {fact['text']}")
                if link := (fact.get("metadata") or {}).get("url"):
                    print(f"  {link}")
            if not result["results"]:
                print("No matching memories. Try another query or save a repo first.")
        else:
            result = post(args.bank, "reflect", {
                "query": f"{args.question}\nUse the saved repository notes. Distinguish suggestions from "
                         "recorded facts. If the notes are insufficient, say what is missing.",
            })
            print(result["text"])
    except HTTPError as error:
        sys.exit(f"Hindsight returned HTTP {error.code}: {error.reason}. Check the server logs and API settings.")
    except (URLError, TimeoutError) as error:
        sys.exit(f"Hindsight connection failed: {error}. Check HINDSIGHT_API_URL and the server.")


if __name__ == "__main__":
    main()
