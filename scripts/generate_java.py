import datetime
import json
import os
import re
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

MODEL = "gemini-3.8-flash"
API_KEY = os.environ["GEMINI_API_KEY"]
MAX_RETRIES = 3
RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}


def post_json(url, payload, headers=None):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0", **(headers or {})},
    )
    for attempt in range(MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code not in RETRYABLE_HTTP_CODES or attempt == MAX_RETRIES:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == MAX_RETRIES:
                raise
        time.sleep(2 ** attempt)


def get_daily_question():
    query = """
    query {
      activeDailyCodingChallengeQuestion {
        link
        question {
          questionFrontendId
          title
          titleSlug
          difficulty
          content
          codeSnippets { langSlug code }
        }
      }
    }
    """
    data = post_json("https://leetcode.com/graphql", {"query": query})
    return data["data"]["activeDailyCodingChallengeQuestion"]


def get_java_solution(question, starter_code):
    prompt = f"""Solve this LeetCode problem in Java.
Keep the class name and method signature from the starter code.
Add the needed imports, short comments, and the time and space complexity.
Return only Java code.

Title: {question['title']}
Problem (HTML): {question['content']}
Starter code:
{starter_code}
"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    data = post_json(url, {"contents": [{"parts": [{"text": prompt}]}]},
                     {"x-goog-api-key": API_KEY})
    parts = data["candidates"][0]["content"]["parts"]
    text = "".join(part.get("text", "") for part in parts)
    # remove ``` fences if the model adds them
    return re.sub(r"^```[a-zA-Z]*\s*$", "", text, flags=re.MULTILINE).strip()


def main():
    today = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y_%m_%d")
    daily = get_daily_question()
    question = daily["question"]
    link = "https://leetcode.com" + daily["link"]

    folder = os.path.join("daily-java", f"{today}_{question['titleSlug']}")
    file_path = os.path.join(folder, "Solution.java")
    if os.path.exists(file_path):
        print(f"Already created {file_path}")
        return

    starter_code = next(s["code"] for s in question["codeSnippets"] if s["langSlug"] == "java")
    solution = get_java_solution(question, starter_code)

    header = f"""/*
 * {question['questionFrontendId']}. {question['title']} ({question['difficulty']})
 * {link}
 * Date: {today}
 * AI-generated solution. Test it on LeetCode before relying on it.
 */
"""
    os.makedirs(folder, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(header + solution + "\n")
    print(f"Created {file_path}")


if __name__ == "__main__":
    main()
