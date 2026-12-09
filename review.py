"""AI PR reviewer: sends the PR diff to Claude and posts the verdict as a PR comment.

Uses only the Python standard library. Expects these environment variables:
  ANTHROPIC_API_KEY, GITHUB_TOKEN, GITHUB_REPOSITORY, PR_NUMBER
"""
import json
import os
import urllib.request

MODEL = "claude-sonnet-5-5"
MAX_DIFF_CHARS = 60000

PROMPT = """You are a code reviewer. Review the following pull request diff.

Check for bugs, security problems (e.g. hardcoded secrets, injection), and
clarity/style issues.

Reply in exactly this format:

VERDICT: APPROVED or NOT APPROVED
SUMMARY: one or two sentences.
SUGGESTIONS:
- bullet list of concrete suggestions (write "None" if there are none)

Use NOT APPROVED if there are bugs or security issues. Minor style notes alone
should still be APPROVED.

DIFF:
{diff}
"""


def call_json(url, payload, headers):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), headers=headers, method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def main():
    with open("pr.diff", encoding="utf-8", errors="replace") as f:
        diff = f.read()

    if not diff.strip():
        body = "## 🤖 AI Review\n\nNo changes to review."
    else:
        truncated = len(diff) > MAX_DIFF_CHARS
        diff = diff[:MAX_DIFF_CHARS]
        result = call_json(
            "https://api.anthropic.com/v1/messages",
            {
                "model": MODEL,
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": PROMPT.format(diff=diff)}],
            },
            {
                "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
        review = "".join(b["text"] for b in result["content"] if b["type"] == "text")
        icon = "❌" if "NOT APPROVED" in review.upper() else "✅"
        note = "\n\n_Diff was truncated for review._" if truncated else ""
        body = f"## 🤖 AI Review {icon}\n\n{review}{note}"

    repo = os.environ["GITHUB_REPOSITORY"]
    pr = os.environ["PR_NUMBER"]
    call_json(
        f"https://api.github.com/repos/{repo}/issues/{pr}/comments",
        {"body": body},
        {
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github+json",
            "content-type": "application/json",
        },
    )
    print("Review posted.")


if __name__ == "__main__":
    main()
