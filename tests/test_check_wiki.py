"""Verifica il lint con una piccola wiki temporanea, senza leggere i segnali."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.check_wiki import check_wiki


class CheckWikiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        (self.root / "docs").mkdir()
        self.original = self.root / "docs/fonte prova.md"
        self.original.write_text("Fonte originale\n", encoding="utf-8")
        self.write_page("index.md", "index", "[Sintesi](overview.md)\n[Log](log.md)\n"
                        "[Fonte](sources/fonte.md)\n")
        self.write_page("overview.md", "synthesis", "## Fonti\n[Fonte](sources/fonte.md)\n")
        self.write_page("sources/fonte.md", "source", "[Sintesi](../overview.md)\n"
                        "## Fonti\n[Originale](../../docs/fonte%20prova.md)\n")
        self.write_page("log.md", "log", "## [2026-11-17] ingest | Fonte\n"
                        "[Fonte](sources/fonte.md)\n")
        (self.root / "wiki/AGENTS.md").write_text("[Indice](index.md)\n", encoding="utf-8")
        self.manifest_path = self.root / "wiki/sources/manifest.json"
        self.manifest = {"version": 1, "sources": [{
            "page": "sources/fonte.md", "ingested": "2026-11-17",
            "files": [{"path": "docs/fonte prova.md", "sha256":
                       hashlib.sha256(self.original.read_bytes()).hexdigest()}],
        }]}
        self.save_manifest()

    def write_page(self, relative: str, kind: str, body: str) -> None:
        path = self.root / "wiki" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\ntype: {kind}\nupdated: 2026-11-17\nstatus: active\n---\n"
                        f"\n# Pagina\n\n{body}", encoding="utf-8")

    def append(self, relative: str, text: str) -> None:
        with (self.root / "wiki" / relative).open("a", encoding="utf-8") as stream:
            stream.write(text)

    def save_manifest(self) -> None:
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def assert_error(self, fragment: str) -> None:
        errors = check_wiki(self.root)
        self.assertTrue(any(fragment in error for error in errors), errors)

    def test_valid_wiki_is_read_only(self) -> None:
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        self.assertEqual(check_wiki(self.root), [])
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob("*")
                                  if path.is_file()})

    def test_changed_source_is_reported(self) -> None:
        self.original.write_text("Fonte aggiornata\n", encoding="utf-8")
        self.assert_error("Fonte cambiata: docs/fonte prova.md")

    def test_missing_local_target_is_reported(self) -> None:
        self.append("overview.md", "[Mancante](pagina-assente.md)\n")
        self.assert_error("link locale non valido: pagina-assente.md")

    def test_self_link_does_not_hide_orphan(self) -> None:
        self.write_page("concepts/orfana.md", "concept", "[Me](orfana.md)\n"
                        "## Fonti\n[Fonte](../sources/fonte.md)\n")
        self.append("index.md", "[Orfana](concepts/orfana.md)\n")
        self.assert_error("orfana.md: pagina orfana")

    def test_incoming_link_does_not_replace_catalog_entry(self) -> None:
        self.write_page("concepts/nuova.md", "concept", "## Fonti\n"
                        "[Fonte](../sources/fonte.md)\n")
        self.append("overview.md", "[Nuova](concepts/nuova.md)\n")
        self.assert_error("nuova.md: pagina non catalogata")

    def test_invalid_metadata_date_is_reported(self) -> None:
        path = self.root / "wiki/overview.md"
        path.write_text(path.read_text(encoding="utf-8").replace("2026-11-17", "2026-02-30"),
                        encoding="utf-8")
        self.assert_error("frontmatter non valido")

    def test_content_requires_citations(self) -> None:
        self.write_page("overview.md", "synthesis", "[Fonte](sources/fonte.md)\n")
        self.assert_error("sezione Fonti con citazioni mancante")

    def test_code_samples_and_remote_links_are_ignored(self) -> None:
        self.append("overview.md", '\n```markdown\n[Falso](assente.md)\n```\n'
                    '`[Falso](altro.md)`\n[Web](https://example.com/path)\n[Qui](#titolo)\n')
        self.assertEqual(check_wiki(self.root), [])

    def test_malformed_manifest_is_reported(self) -> None:
        self.manifest_path.write_text("{", encoding="utf-8")
        self.assert_error("Manifesto delle fonti non leggibile")

    def test_unregistered_source_page_is_reported(self) -> None:
        self.write_page("sources/nuova.md", "source", "## Fonti\n"
                        "[Fonte](fonte.md)\n")
        self.append("index.md", "[Nuova](sources/nuova.md)\n")
        self.append("overview.md", "[Nuova](sources/nuova.md)\n")
        self.assert_error("scheda non registrata: sources/nuova.md")

    def test_invalid_log_entry_is_reported(self) -> None:
        self.append("log.md", "\n## Una voce senza data\n")
        self.assert_error("intestazione non valida")

    def test_cli_returns_failure_from_another_directory(self) -> None:
        self.append("overview.md", "[Mancante](assente.md)\n")
        script = Path(__file__).resolve().parents[1] / "scripts/check_wiki.py"
        result = subprocess.run([sys.executable, str(script), "--root", str(self.root)],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("link locale non valido: assente.md", result.stdout)


if __name__ == "__main__":
    unittest.main()
