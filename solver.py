# solver.py
import json
import requests
from bs4 import BeautifulSoup
from browser import load_page
from concurrent.futures import ThreadPoolExecutor
import asyncio

executor = ThreadPoolExecutor(max_workers=2)

async def solve_quiz(email, secret, url):
    current_url = url

    loop = asyncio.get_event_loop()

    while current_url:
        # Run sync Playwright in a separate thread
        html, _ = await loop.run_in_executor(executor, load_page, current_url)
        soup = BeautifulSoup(html, "html.parser")

        # Extract question text
        question = soup.get_text(separator="\n")

        # Extract submit URL
        submit_url = None
        for script in soup.find_all("script"):
            if "submit" in script.text:
                if "https://" in script.text:
                    submit_url = script.text.split("https://")[1].split('"')[0]
                    submit_url = "https://" + submit_url
                    break

        if not submit_url:
            raise Exception("Submit URL not found")

        # Simple question handler
        if "sum" in question.lower() and "value" in question.lower():
            answer = handle_sum_question(soup)
        else:
            answer = "Cannot auto-detect question."

        payload = {
            "email": email,
            "secret": secret,
            "url": current_url,
            "answer": answer
        }

        r = requests.post(submit_url, json=payload)
        result = r.json()

        if result.get("correct"):
            current_url = result.get("url")
        else:
            current_url = result.get("url")


def handle_sum_question(soup):
    tables = soup.find_all("table")
    if not tables:
        raise Exception("No table found")
    table = tables[0]
    values = []
    for row in table.find_all("tr"):
        cols = row.find_all("td")
        if len(cols) >= 2:
            try:
                values.append(float(cols[1].text.strip()))
            except:
                pass
    return sum(values)
