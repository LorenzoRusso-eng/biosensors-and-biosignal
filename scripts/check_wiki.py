"""Controlla struttura, link e snapshot delle fonti senza modificare la wiki.

Esecuzione: uv run scripts/check_wiki.py
Supporta il Markdown inline e il frontmatter piatto descritti in wiki/AGENTS.md.
Non verifica anchor, URL remoti, contenuto scientifico o file raw non registrati.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'!?\[[^\]\n]*\]\((<[^>\n]+>|[^\s)]+)(?:\s+"[^"\n]*")?\)')
PAGE_TYPES = {"index", "log", "source", "concept", "synthesis", "project"}
STATUSES = {"active", "draft", "superseded"}
LOG_ENTRY = re.compile(r"## \[(\d{4}-\d{2}-\d{2})\] (ingest|query|lint|decision) \| .+")


def valid_date(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def prose(text: str) -> str:
    """Esclude gli esempi nei blocchi di codice e nel codice inline."""
    text = re.sub(r"(?ms)^```[^\n]*\n.*?^```[ \t]*$", "", text)
    return re.sub(r"`[^`\n]*`", "", text)


def metadata(text: str) -> dict[str, str]:
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        return {}
    header = text[4:].split("\n---\n", 1)[0]
    fields: dict[str, str] = {}
    for line in header.splitlines():
        match = re.fullmatch(r"([a-z]+): ([a-z0-9-]+)", line)
        if not match or match[1] in fields:
            return {}
        fields[match[1]] = match[2]
    return fields


def local_links(page: Path, text: str, root: Path, errors: list[str]) -> set[Path]:
    targets: set[Path] = set()
    label = page.relative_to(root).as_posix()
    for match in LINK.finditer(prose(text)):
        href = match[1].strip("<>")
        url = urlsplit(href)
        if url.scheme in {"https", "http", "mailto"}:
            continue
        if url.scheme or url.netloc or "\\" in href or Path(url.path).is_absolute():
            errors.append(f"{label}: usare un link relativo: {href}")
            continue
        if not url.path:
            continue
        target = (page.parent / unquote(url.path)).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            errors.append(f"{label}: link locale non valido: {href}")
        else:
            targets.add(target)
    return targets


def check_manifest(root: Path, source_pages: set[Path],
                   links: dict[Path, set[Path]], errors: list[str]) -> None:
    wiki = root / "wiki"
    try:
        manifest = json.loads((wiki / "sources/manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        errors.append(f"Manifesto delle fonti non leggibile: {exc}")
        return
    if (not isinstance(manifest, dict) or manifest.get("version") != 1
            or not isinstance(manifest.get("sources"), list) or not manifest["sources"]):
        errors.append("Manifesto: richiesti version=1 e sources non vuoto")
        return

    registered: set[Path] = set()
    for entry in manifest["sources"]:
        if (not isinstance(entry, dict) or not isinstance(entry.get("page"), str)
                or not valid_date(entry.get("ingested"))
                or not isinstance(entry.get("files"), list) or not entry["files"]):
            errors.append("Manifesto: voce fonte incompleta o data non valida")
            continue
        page = (wiki / entry["page"]).resolve()
        if page not in source_pages or page in registered:
            errors.append(f"Manifesto: scheda fonte assente o duplicata: {entry['page']}")
            continue
        registered.add(page)
        for item in entry["files"]:
            if (not isinstance(item, dict) or not isinstance(item.get("path"), str)
                    or not isinstance(item.get("sha256"), str)
                    or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])):
                errors.append(f"Manifesto: file o hash non valido in {entry['page']}")
                continue
            path = (root / item["path"]).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                errors.append(f"Manifesto: fonte locale assente o fuori progetto: {item['path']}")
                continue
            if path not in links.get(page, set()):
                errors.append(f"{entry['page']}: manca il link alla fonte {item['path']}")
            try:
                with path.open("rb") as stream:
                    current = hashlib.file_digest(stream, "sha256").hexdigest()
            except OSError as exc:
                errors.append(f"Fonte non leggibile: {item['path']}: {exc}")
                continue
            if current != item["sha256"]:
                errors.append(f"Fonte cambiata: {item['path']}; rileggere {entry['page']}")
    for page in sorted(source_pages - registered):
        errors.append(f"Manifesto: scheda non registrata: {page.relative_to(wiki).as_posix()}")


def check_wiki(root: Path) -> list[str]:
    root = root.resolve()
    wiki = root / "wiki"
    errors: list[str] = []
    pages = sorted(path.resolve() for path in wiki.rglob("*.md") if path.name != "AGENTS.md")
    index, log = wiki / "index.md", wiki / "log.md"
    for required in (index, log, wiki / "AGENTS.md"):
        if not required.is_file():
            errors.append(f"File obbligatorio assente: {required.relative_to(root).as_posix()}")

    texts: dict[Path, str] = {}
    links: dict[Path, set[Path]] = {}
    source_pages: set[Path] = set()
    for page in pages:
        label = page.relative_to(wiki).as_posix()
        try:
            text = page.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{label}: pagina non leggibile: {exc}")
            continue
        texts[page] = text
        fields = metadata(text)
        if (set(fields) != {"type", "updated", "status"}
                or fields.get("type") not in PAGE_TYPES
                or fields.get("status") not in STATUSES
                or not valid_date(fields.get("updated"))):
            errors.append(f"{label}: frontmatter non valido (type, updated, status)")
        expected = {"sources": "source", "concepts": "concept", "project": "project"}.get(
            page.relative_to(wiki).parts[0]
        )
        if page == index:
            expected = "index"
        elif page == log:
            expected = "log"
        if expected and fields.get("type") != expected:
            errors.append(f"{label}: type atteso: {expected}")
        if page.is_relative_to(wiki / "sources"):
            source_pages.add(page)
        links[page] = local_links(page, text, root, errors)
        if page not in {index, log}:
            citations = re.search(r"(?ms)^## Fonti\s*\n(.*?)(?=^## |\Z)", prose(text))
            if not citations or not LINK.search(citations[1]):
                errors.append(f"{label}: sezione Fonti con citazioni mancante")

    # Controlla anche i link dello schema, ma non usarli per mascherare orfani.
    schema = wiki / "AGENTS.md"
    if schema.is_file():
        local_links(schema, schema.read_text(encoding="utf-8"), root, errors)
    for page in pages:
        label = page.relative_to(wiki).as_posix()
        if page != index and page not in links.get(index, set()):
            errors.append(f"{label}: pagina non catalogata nell'indice")
        if page not in {index, log} and not any(
            page in targets for origin, targets in links.items()
            if origin not in {index, log, page}
        ):
            errors.append(f"{label}: pagina orfana (nessun collegamento da altre pagine di contenuto)")

    entries = re.findall(r"(?m)^## .+$", prose(texts.get(log, "")))
    if not entries:
        errors.append("log.md: nessuna voce cronologica")
    for heading in entries:
        match = LOG_ENTRY.fullmatch(heading)
        if not match or not valid_date(match[1]):
            errors.append(f"log.md: intestazione non valida: {heading}")
    check_manifest(root, source_pages, links, errors)
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Radice del progetto")
    args = parser.parse_args()
    errors = check_wiki(args.root)
    if errors:
        print("Wiki: controlli falliti")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Wiki: controlli superati (struttura, link, indice, fonti e SHA-256).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
