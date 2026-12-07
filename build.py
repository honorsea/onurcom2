import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def build_site():
    config = {
        "en": "index.html",
        "fr": "index_fr.html",
        "tr": "index_tr.html",
    }

    template = (ROOT / "template.html").read_text(encoding="utf-8")

    # Prepare clean Cloudflare Pages output directory
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    # Generate localized HTML files (both in root for local preview and in dist/ for Cloudflare Pages)
    for lang, output_file in config.items():
        translations = json.loads((ROOT / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
        html_content = template

        for key, value in translations.items():
            placeholder = f"{{{{ {key} }}}}"
            html_content = html_content.replace(placeholder, str(value))

        # Check for any unresolved placeholders
        if "{{" in html_content or "}}" in html_content:
            raise ValueError(f"Unresolved template placeholder found while building {output_file}")

        (ROOT / output_file).write_text(html_content, encoding="utf-8")
        (DIST / output_file).write_text(html_content, encoding="utf-8")
        print(f"Built {output_file}")

    # Copy public static assets and Cloudflare Pages config into dist/
    shutil.copy2(ROOT / "style.css", DIST / "style.css")
    shutil.copytree(ROOT / "src", DIST / "src")

    for cf_file in ("_headers", "_redirects"):
        src_path = ROOT / cf_file
        if src_path.exists():
            shutil.copy2(src_path, DIST / cf_file)

    print("Cloudflare Pages bundle ready in dist/")


if __name__ == "__main__":
    build_site()
