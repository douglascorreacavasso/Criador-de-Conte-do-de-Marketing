"""Regressão do protótipo. Instale playwright e chromium (playwright install chromium)."""
from pathlib import Path
import json
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
def main():
    checks = []
    with sync_playwright() as p:
        options = {"headless": True}
        executable = shutil.which("chromium") or shutil.which("chromium-browser")
        if executable:
            options["executable_path"] = executable
        b = p.chromium.launch(**options)
        q = b.new_page(viewport={"width": 1600, "height": 1000}, accept_downloads=True)
        errors = []
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.set_content((ROOT / "estudio.html").read_text(encoding="utf-8"))
        q.locator("#rail button").filter(has_text="Fotos").click()
        q.get_by_text("Criar imagem de teste").click()
        q.get_by_label("Contraste", exact=True).wait_for()
        original = q.evaluate("layer().src")
        before = q.evaluate("draw(true);canvas.toDataURL()")
        q.evaluate("draw()")
        q.get_by_label("Contraste", exact=True).fill("140")
        after = q.evaluate("draw(true);canvas.toDataURL()")
        q.evaluate("draw()")
        assert before != after and q.evaluate("layer().src") == original
        checks.append("filtro não destrutivo")
        q.get_by_text("Restaurar original").click()
        assert q.evaluate("draw(true);canvas.toDataURL()") == before
        q.evaluate("draw()")
        checks.append("restauração")
        q.locator("#rail button").filter(has_text="Vídeo").click()
        q.get_by_label("Duração da cena atual").fill("1")
        q.get_by_label("Duração da cena atual").dispatch_event("change")
        q.get_by_text("Duplicar como nova cena").click()
        q.get_by_label("Duração da cena atual").fill("2")
        q.get_by_label("Duração da cena atual").dispatch_event("change")
        assert q.evaluate("doc.pages.map(p=>p.seconds).join()") == "1,2"
        checks.append("cenas com duração")
        assert not errors, errors
        checks.append("sem erros JS")
        b.close()
    print(json.dumps({"passed": checks}, ensure_ascii=False))
if __name__ == "__main__":
    main()
