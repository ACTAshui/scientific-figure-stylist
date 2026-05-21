#!/usr/bin/env python
"""Collect open-access article metadata and optionally PMC figure image files.

Default mode is metadata-only. Use --download to fetch files from the official
PMC OA package endpoint when a PMCID is available.
"""

from __future__ import annotations

import argparse
import json
import re
import tarfile
import time
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path

import requests


EUROPE_PMC_SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
PMC_OA = "https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi"
PMC_S3 = "https://pmc-oa-opendata.s3.amazonaws.com/"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".gif"}


@dataclass
class ArticleRecord:
    title: str
    journal: str | None
    year: str | None
    doi: str | None
    pmcid: str | None
    pmid: str | None
    license: str | None
    source: str
    europe_pmc_url: str | None
    oa_package_url: str | None = None
    s3_prefix: str | None = None
    downloaded_figures: list[str] | None = None
    errors: list[str] | None = None


def request_json(url: str, params: dict[str, str | int], delay: float) -> dict:
    time.sleep(delay)
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def search_europe_pmc(query: str, limit: int, delay: float) -> list[dict]:
    records: list[dict] = []
    cursor = "*"
    page_size = min(100, max(1, limit))
    while len(records) < limit:
        payload = request_json(
            EUROPE_PMC_SEARCH,
            {
                "query": query,
                "format": "json",
                "pageSize": page_size,
                "cursorMark": cursor,
                "resultType": "core",
            },
            delay,
        )
        batch = payload.get("resultList", {}).get("result", [])
        if not batch:
            break
        records.extend(batch)
        next_cursor = payload.get("nextCursorMark")
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    return records[:limit]


def pmc_oa_package_url(pmcid: str, delay: float) -> tuple[str | None, str | None]:
    time.sleep(delay)
    response = requests.get(PMC_OA, params={"id": pmcid}, timeout=30)
    response.raise_for_status()
    root = ET.fromstring(response.text)
    license_text = None
    record = root.find(".//record")
    if record is not None:
        license_text = record.attrib.get("license")
    for link in root.findall(".//link"):
        if link.attrib.get("format") == "tgz":
            href = link.attrib.get("href")
            if href:
                return href.replace("ftp://", "https://"), license_text
    return None, license_text


def safe_extract_figures(tgz_path: Path, output_dir: Path, max_figures: int) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    with tarfile.open(tgz_path, "r:gz") as tar:
        members = []
        for member in tar.getmembers():
            name = Path(member.name)
            if member.isfile() and name.suffix.lower() in IMAGE_EXTENSIONS:
                lowered = name.name.lower()
                if "fig" in lowered or "f" == lowered[:1]:
                    members.append(member)
            if len(members) >= max_figures:
                break
        for member in members:
            filename = Path(member.name).name
            target = output_dir / filename
            source = tar.extractfile(member)
            if source is None:
                continue
            target.write_bytes(source.read())
            extracted.append(str(target))
    return extracted


def download_pmc_figures(url: str, article_dir: Path, max_figures: int) -> list[str]:
    article_dir.mkdir(parents=True, exist_ok=True)
    tgz_path = article_dir / "oa_package.tgz"
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with tgz_path.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    handle.write(chunk)
    return safe_extract_figures(tgz_path, article_dir / "images", max_figures)


def s3_version_number(prefix: str) -> int:
    match = re.search(r"\.(\d+)/$", prefix)
    if not match:
        return -1
    return int(match.group(1))


def pmc_s3_prefixes(pmcid: str, delay: float) -> list[str]:
    time.sleep(delay)
    response = requests.get(
        PMC_S3,
        params={"list-type": "2", "prefix": f"{pmcid}.", "delimiter": "/"},
        timeout=30,
    )
    response.raise_for_status()
    root = ET.fromstring(response.text)
    prefixes = [item.text or "" for item in root.findall(".//{*}CommonPrefixes/{*}Prefix")]
    return sorted((prefix for prefix in prefixes if prefix), key=s3_version_number, reverse=True)


def list_s3_article_keys(prefix: str, delay: float) -> list[str]:
    keys: list[str] = []
    params: dict[str, str] = {"list-type": "2", "prefix": prefix}
    while True:
        time.sleep(delay)
        response = requests.get(PMC_S3, params=params, timeout=30)
        response.raise_for_status()
        root = ET.fromstring(response.text)
        keys.extend(item.text or "" for item in root.findall(".//{*}Contents/{*}Key"))
        token = root.findtext(".//{*}NextContinuationToken")
        if not token:
            break
        params["continuation-token"] = token
    return [key for key in keys if key]


def is_candidate_figure_key(key: str) -> bool:
    name = Path(key).name.lower()
    stem = Path(name).stem
    suffix = Path(name).suffix
    if suffix not in IMAGE_EXTENSIONS:
        return False
    if "equ" in name or "moesm" in name or "supp" in name:
        return False
    if "fig" in stem:
        return True
    if re.search(r"(^|[-_.])f\d+[a-z]?$", stem):
        return True
    if re.search(r"^(gr|fx)\d+[a-z]?$", stem):
        return True
    return False


def download_s3_figures(
    pmcid: str,
    article_dir: Path,
    max_figures: int,
    delay: float,
) -> tuple[list[str], str | None]:
    article_dir.mkdir(parents=True, exist_ok=True)
    image_dir = article_dir / "images"
    image_dir.mkdir(parents=True, exist_ok=True)
    for prefix in pmc_s3_prefixes(pmcid, delay):
        keys = [key for key in list_s3_article_keys(prefix, delay) if is_candidate_figure_key(key)]
        if not keys:
            continue
        downloaded: list[str] = []
        for key in keys[:max_figures]:
            url = PMC_S3 + urllib.parse.quote(key, safe="/")
            time.sleep(delay)
            with requests.get(url, stream=True, timeout=60) as response:
                response.raise_for_status()
                target = image_dir / Path(key).name
                with target.open("wb") as handle:
                    for chunk in response.iter_content(chunk_size=1024 * 256):
                        if chunk:
                            handle.write(chunk)
            downloaded.append(str(target))
        return downloaded, prefix
    return [], None


def normalize_record(raw: dict) -> ArticleRecord:
    doi = raw.get("doi")
    pmcid = raw.get("pmcid")
    europe_url = None
    if raw.get("source") and raw.get("id"):
        europe_url = "https://europepmc.org/article/{}/{}".format(
            urllib.parse.quote(raw["source"]),
            urllib.parse.quote(raw["id"]),
        )
    return ArticleRecord(
        title=raw.get("title", ""),
        journal=raw.get("journalTitle"),
        year=raw.get("pubYear"),
        doi=doi,
        pmcid=pmcid,
        pmid=raw.get("pmid"),
        license=raw.get("license"),
        source=raw.get("source", "Europe PMC"),
        europe_pmc_url=europe_url,
        downloaded_figures=[],
        errors=[],
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True, help="Europe PMC query. Include OPEN_ACCESS:Y and HAS_FT:Y when mining figures.")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--out", type=Path, default=Path("oa_figures"))
    parser.add_argument("--download", action="store_true", help="Download PMC OA packages and extract likely figure image files.")
    parser.add_argument("--max-figures-per-article", type=int, default=6)
    parser.add_argument("--delay", type=float, default=0.4, help="Delay between API calls in seconds.")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    records = [normalize_record(item) for item in search_europe_pmc(args.query, args.limit, args.delay)]

    for record in records:
        if not record.pmcid:
            continue
        try:
            package_url, package_license = pmc_oa_package_url(record.pmcid, args.delay)
            record.oa_package_url = package_url
            record.license = record.license or package_license
            if args.download and package_url:
                article_dir = args.out / "articles" / record.pmcid
                try:
                    record.downloaded_figures = download_pmc_figures(
                        package_url,
                        article_dir,
                        args.max_figures_per_article,
                    )
                except Exception as exc:
                    record.errors = (record.errors or []) + [f"oa_package_download: {exc}"]
            if args.download and not record.downloaded_figures:
                article_dir = args.out / "articles" / record.pmcid
                s3_figures, s3_prefix = download_s3_figures(
                    record.pmcid,
                    article_dir,
                    args.max_figures_per_article,
                    args.delay,
                )
                record.downloaded_figures = s3_figures
                record.s3_prefix = s3_prefix
        except Exception as exc:  # Keep batch collection resilient.
            record.errors = (record.errors or []) + [str(exc)]

    manifest = {
        "query": args.query,
        "policy": "Use only records and files whose licenses permit the intended reuse. Keep this manifest with derived features.",
        "records": [asdict(record) for record in records],
    }
    manifest_path = args.out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {manifest_path} with {len(records)} records")
    if args.download:
        figure_count = sum(len(record.downloaded_figures or []) for record in records)
        print(f"Downloaded/extracted {figure_count} candidate figure files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
