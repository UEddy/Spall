"""Download the public sources listed in data/manifests and turn them into text.

One source per kind of text, as the plan says:
  * state law from the California Legislature's own site (leginfo)
  * HCD's handbook and letters from HCD's own folder
  * each city's ADU chapter from that city's official online code

Requests are slow and polite (one at a time, a pause between them) and only
publicly posted documents are fetched.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from . import config

PAUSE = 1.5
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": config.USER_AGENT})


def read_manifest(name: str) -> list[dict]:
    with open(config.MANIFESTS / name, newline="") as f:
        return [r for r in csv.DictReader(f) if not r.get("id", "").startswith("#")]


def _get(url: str, **kw) -> requests.Response:
    for attempt in range(4):
        try:
            r = SESSION.get(url, timeout=60, **kw)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"{r.status_code}")
            return r
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError):
            if attempt == 3:
                raise
            time.sleep(PAUSE * (attempt + 2) * 2)
    raise RuntimeError("unreachable")


# ---------------------------------------------------------------- text tools

def pdf_to_text(pdf: Path) -> str:
    if shutil.which("pdftotext"):
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"],
                             capture_output=True, text=True, check=True)
        text = out.stdout
    else:  # pragma: no cover - fallback when poppler is missing
        from pypdf import PdfReader
        text = "\n\f".join((p.extract_text() or "") for p in PdfReader(str(pdf)).pages)
    return clean_text(text)


def pdf_columns_to_text(pdf: Path) -> str:
    """Text of a two-column PDF form, read down the left column of each page, then the right."""
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    w, h = (float(x) for x in re.search(r"^Page size:\s+([\d.]+) x ([\d.]+)", info, re.M).groups())
    parts = []
    for p in range(1, pages + 1):
        for x in (0, w / 2):
            out = subprocess.run(["pdftotext", "-enc", "UTF-8", "-f", str(p), "-l", str(p), "-x", str(int(x)),
                                  "-y", "0", "-W", str(int(w / 2) + 1), "-H", str(int(h) + 1), str(pdf), "-"],
                                 capture_output=True, text=True, check=True)
            parts.append(out.stdout)
    return clean_text("\n".join(parts))


def html_to_text(html: str, selector: str | None = None) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "noscript"]):
        tag.decompose()
    node = soup.select_one(selector) if selector else None
    node = node or soup.body or soup
    return clean_text(node.get_text("\n"))


def clean_text(text: str) -> str:
    text = text.replace("\r", "")
    text = re.sub(r"[ \t ]+", " ", text)
    text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
    return text.strip() + "\n"


def _write(kind: str, doc_id: str, text: str, meta: dict) -> Path:
    out = config.TEXT / kind / f"{doc_id}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    meta = {**meta, "id": doc_id, "chars": len(text),
            "sha256": hashlib.sha256(text.encode()).hexdigest()[:16],
            "fetched": time.strftime("%Y-%m-%d")}
    (out.with_suffix(".json")).write_text(json.dumps(meta, indent=2))
    return out


def _download(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    r = _get(url)
    r.raise_for_status()
    dest.write_bytes(r.content)
    time.sleep(PAUSE)
    return dest


# ---------------------------------------------------------------- law + handbook

def fetch_law(force: bool = False) -> list[str]:
    done = []
    for row in read_manifest("law.csv"):
        out = config.TEXT / "law" / f"{row['id']}.txt"
        if out.exists() and not force:
            done.append(row["id"])
            continue
        if row["kind"] == "pdf":
            pdf = _download(row["url"], config.RAW / "law" / f"{row['id']}.pdf")
            text = pdf_to_text(pdf)
        elif row["kind"] == "leginfo":
            r = _get(row["url"])
            soup = BeautifulSoup(r.text, "html.parser")
            node = soup.select_one("#codeLawSectionNoHead") or soup.select_one("#display_code_many_law_sections")
            if node is None or len(node.get_text(strip=True)) < 40:
                print(f"  skip {row['id']}: no section text (may not exist)")
                time.sleep(PAUSE)
                continue
            text = clean_text(node.get_text("\n"))
            time.sleep(PAUSE)
        elif row["kind"] == "publiclaw_chapter":
            # The legislature's own site returns 403 to GitHub runners, so the statute text comes from
            # california.public.law, a mirror of it. Each section is saved as its own document and
            # spot-checked against leginfo by hand (see PLAN.md).
            _fetch_publiclaw_chapter(row, force)
            continue
        else:
            raise ValueError(row["kind"])
        _write("law", row["id"], text, {"title": row["title"], "url": row["url"]})
        done.append(row["id"])
        print(f"  law {row['id']}: {len(text):,} chars")
    return done


def _fetch_publiclaw_chapter(row: dict, force: bool) -> None:
    from urllib.parse import urljoin
    base = row["url"]
    soup = BeautifulSoup(_get(base).text, "html.parser")
    time.sleep(PAUSE)
    pages = [base] + sorted({urljoin(base, a["href"]) for a in soup.select("a[href]")
                             if "chapter_13,_article_" in a["href"]})
    sections: list[str] = []
    for page in pages:
        if page != base:
            soup = BeautifulSoup(_get(page).text, "html.parser")
            time.sleep(PAUSE)
        for a in soup.select("a[href]"):
            u = urljoin(base, a["href"])
            if re.search(r"government_code_section_663[1-4]\d(\.\d+)?$", u) and u not in sections:
                sections.append(u)
    print(f"  public.law: {len(pages)} pages, {len(sections)} sections")
    for u in sections:
        num = u.rsplit("_", 1)[-1]
        doc_id = f"gov-{num}"
        if (config.TEXT / "law" / f"{doc_id}.txt").exists() and not force:
            continue
        try:
            soup = BeautifulSoup(_get(u).text, "html.parser")
        except Exception as e:
            print(f"  FAIL {doc_id}: {e}")
            continue
        time.sleep(PAUSE)
        node = soup.select_one("#leaf-statute-body") or soup.select_one("main") or soup.body
        text = clean_text(node.get_text("\n"))
        if len(text) < 80:
            print(f"  skip {doc_id}: {len(text)} chars")
            continue
        _write("law", doc_id, f"California Government Code section {num}\n\n{text}",
               {"title": f"California Government Code section {num}", "url": u,
                "source_note": "california.public.law mirror of leginfo.legislature.ca.gov"})
        print(f"  law {doc_id}: {len(text):,} chars")


# ---------------------------------------------------------------- HCD letters

def fetch_letters(force: bool = False) -> list[str]:
    done = []
    for row in read_manifest("letters.csv"):
        out = config.TEXT / "letters" / f"{row['id']}.txt"
        if out.exists() and not force:
            done.append(row["id"])
            continue
        try:
            pdf = _download(row["url"], config.RAW / "letters" / f"{row['id']}.pdf")
            text = pdf_to_text(pdf)
        except Exception as e:  # keep going; report at the end
            print(f"  FAIL {row['id']}: {e}")
            continue
        if len(text) < 500:
            print(f"  WARN {row['id']}: only {len(text)} chars (scanned PDF?)")
        _write("letters", row["id"], text, {k: row[k] for k in ("jurisdiction", "date", "type", "url")})
        done.append(row["id"])
        print(f"  letter {row['id']}: {len(text):,} chars")
    return done


# ---------------------------------------------------------------- city chapters

def _municode(row: dict) -> str:
    """Municode's public library API. locator = 'Client Name|CA|node id'."""
    name, state, node = (row["locator"].split("|") + ["", "", ""])[:3]
    api = "https://api.municode.com"
    client = _get(f"{api}/Clients/name", params={"clientName": name, "stateAbbr": state}).json()
    cid = client["ClientID"]
    content = _get(f"{api}/ClientContent/{cid}").json()
    product = content["codes"][0]["productId"]
    job = _get(f"{api}/Jobs/latest/{product}").json()["Id"]
    data = _get(f"{api}/CodesContent", params={"jobId": job, "nodeId": node, "productId": product}).json()
    parts = []
    for d in data.get("Docs", []):
        parts.append(d.get("Title") or "")
        parts.append(BeautifulSoup(d.get("Content") or "", "html.parser").get_text("\n"))
    return clean_text("\n".join(parts))


def _html(row: dict) -> str:
    r = _get(row["locator"])
    r.raise_for_status()
    return html_to_text(r.text, row.get("selector") or None)


def _pdf(row: dict) -> str:
    pdf = _download(row["locator"], config.RAW / "cities" / f"{row['id']}.pdf")
    return pdf_to_text(pdf)


ADAPTERS = {"municode": _municode, "html": _html, "pdf": _pdf}


def fetch_cities(force: bool = False, only: list[str] | None = None) -> list[str]:
    done = []
    for row in read_manifest("cities.csv"):
        if only and row["id"] not in only:
            continue
        if row.get("role") == "excluded":
            continue
        out = config.TEXT / "cities" / f"{row['id']}.txt"
        if out.exists() and not force:
            done.append(row["id"])
            continue
        try:
            text = ADAPTERS[row["kind"]](row)
        except Exception as e:
            print(f"  FAIL city {row['id']} ({row['kind']}): {type(e).__name__}: {e}")
            continue
        time.sleep(PAUSE)
        if text.lstrip().startswith("%PDF"):
            print(f"  FAIL city {row['id']}: got raw PDF bytes, not text")
            continue
        if len(text) < 1500:
            print(f"  WARN city {row['id']}: only {len(text)} chars")
        _write("cities", row["id"], text, {"city": row["city"], "kind": row["kind"],
                                            "source": row["locator"], "role": row.get("role", "")})
        done.append(row["id"])
        print(f"  city {row['id']}: {len(text):,} chars")
    return done


def fetch_samples(force: bool = False) -> list[str]:
    """Public documents used as real inputs for builder mode (data/manifests/samples.csv)."""
    done = []
    for row in read_manifest("samples.csv"):
        out = config.TEXT / "samples" / f"{row['id']}.txt"
        if out.exists() and not force:
            done.append(row["id"])
            continue
        try:
            r = _get(row["url"])
            r.raise_for_status()
        except Exception as e:
            print(f"  FAIL sample {row['id']}: {type(e).__name__}: {e}")
            continue
        if r.content[:5] == b"%PDF-":
            pdf = config.RAW / "samples" / f"{row['id']}.pdf"
            pdf.parent.mkdir(parents=True, exist_ok=True)
            pdf.write_bytes(r.content)
            text = pdf_columns_to_text(pdf) if row.get("columns") == "2" else pdf_to_text(pdf)
        else:
            text = html_to_text(r.text)
        _write("samples", row["id"], text, {"title": row["title"], "source": row["url"], "note": row["note"],
                                             "columns": row.get("columns", ""), "content_type": r.headers.get("content-type", "")})
        done.append(row["id"])
        print(f"  sample {row['id']}: {len(text):,} chars")
        time.sleep(PAUSE)
    return done


# ---------------------------------------------------------------- long-context filler (2M+ tokens)
# For the "past 2M tokens" test we pad the window with real, mostly unrelated California law:
# Government Code Title 7 (Planning and Land Use), from the same public.law mirror, in code order,
# until the text reaches TARGET chars. Chapter 13 (the ADU law itself) is skipped: it is already loaded.

# Title 7 alone is ~2.65M chars, so Title 5 (Local Agencies) follows it. The first Gardena run showed
# ~4.5 chars per Savant token for statute text, so ~9.8M chars of filler pushes one call past 2M tokens.
DISTRACT_ROOTS = ["https://california.public.law/codes/government_code,_title_7",
                  "https://california.public.law/codes/government_code,_title_5",
                  "https://california.public.law/codes/government_code,_title_4"]
DISTRACT_TARGET = 10_200_000


def fetch_distract(target: int = DISTRACT_TARGET) -> int:
    from concurrent.futures import ThreadPoolExecutor
    from urllib.parse import urljoin
    out_dir = config.TEXT / "distract"
    seen_pages, sections = set(), []
    for root in DISTRACT_ROOTS:
        _crawl_toc(root, seen_pages, sections)
    print(f"  public.law filler: {len(seen_pages)} toc pages, {len(sections)} sections")
    return _fetch_filler(sections, out_dir, target)


def _crawl_toc(root: str, seen_pages: set, sections: list) -> None:
    from urllib.parse import urljoin
    queue = [root]
    while queue:
        page = queue.pop(0)
        if page in seen_pages:
            continue
        seen_pages.add(page)
        try:
            soup = BeautifulSoup(_get(page).text, "html.parser")
        except Exception as e:
            print(f"  FAIL toc {page}: {e}")
            continue
        time.sleep(PAUSE)
        kids = []
        for a in soup.select("a[href]"):
            u = urljoin(page, a["href"]).split("#")[0]
            if u.startswith(root + ",") and u not in seen_pages:
                kids.append(u)
            m = re.search(r"government_code_section_(\d+(?:\.\d+)?)$", u)
            if m and u not in sections:
                n = float(m.group(1))
                if not (66310 <= n < 66343):
                    sections.append(u)
        queue = kids + queue  # depth first keeps code order


def _fetch_filler(sections: list, out_dir, target: int) -> int:
    from concurrent.futures import ThreadPoolExecutor
    have = sum(len(p.read_text()) for p in out_dir.glob("*.txt")) if out_dir.exists() else 0
    todo = [u for u in sections if not (out_dir / f"gov-{u.rsplit('_', 1)[-1]}.txt").exists()]

    def one(u: str) -> int:
        num = u.rsplit("_", 1)[-1]
        try:
            soup = BeautifulSoup(_get(u).text, "html.parser")
        except Exception as e:
            print(f"  FAIL gov-{num}: {e}")
            return 0
        time.sleep(PAUSE)
        node = soup.select_one("#leaf-statute-body") or soup.select_one("main") or soup.body
        text = clean_text(node.get_text("\n"))
        if len(text) < 40:
            return 0
        body = f"California Government Code section {num}\n\n{text}"
        _write("distract", f"gov-{num}", body,
               {"title": f"California Government Code section {num}", "url": u,
                "source_note": "california.public.law mirror of leginfo.legislature.ca.gov; filler for the 2M-token test"})
        return len(body)

    with ThreadPoolExecutor(max_workers=3) as ex:
        for i in range(0, len(todo), 30):
            if have >= target:
                break
            have += sum(ex.map(one, todo[i:i + 30]))
            print(f"  filler: {have:,} chars after {min(i + 30, len(todo))} sections")
    print(f"  filler total {have:,} chars")
    return have
