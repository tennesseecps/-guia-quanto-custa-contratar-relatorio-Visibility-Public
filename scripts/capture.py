"""Generate real screenshots of pinned source revisions, without altering the guide."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json, subprocess, tempfile, sys, tarfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "evidencias"
OUT.mkdir(parents=True, exist_ok=True)
CAPTURES = json.loads((ROOT / "scripts" / "captures.json").read_text())
REPO = "https://github.com/tennesseecps/guia-quanto-custa-contratar.git"

def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)

def main():
    outcomes = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        repo = work / "repo"
        sites = work / "sites"
        sites.mkdir()
        run("git", "clone", "--no-checkout", REPO, str(repo))
        built = {}
        for _, sha, *_ in CAPTURES:
            if sha in built:
                continue
            source = work / ("src-" + sha[:12])
            source.mkdir()
            archive = work / "snapshot.tar"
            run("git", "archive", "--format=tar", "-o", str(archive), sha, cwd=repo)
            with tarfile.open(archive) as bundle:
                bundle.extractall(source, filter="data")
            dest = sites / sha[:12]
            try:
                run(sys.executable, "-m", "mkdocs", "build", "--clean", "--site-dir", str(dest), cwd=source)
                built[sha] = True
            except subprocess.CalledProcessError:
                built[sha] = False
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(sites)))
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(headless=True)
                for name, sha, route, width, height, selector in CAPTURES:
                    status = {"name": name, "sha": sha, "width": width, "height": height, "ok": False}
                    page = None
                    try:
                        if not built.get(sha):
                            raise RuntimeError("MkDocs build failed")
                        page = browser.new_page(viewport={"width":width,"height":height}, device_scale_factor=1)
                        response = page.goto(f"http://127.0.0.1:{server.server_port}/{sha[:12]}/{route + '/' if route else ''}", wait_until="domcontentloaded", timeout=30000)
                        if not response or response.status != 200:
                            raise RuntimeError("Page not found")
                        page.evaluate("Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 3000))])")
                        if selector:
                            page.locator(selector).first.evaluate("el => el.scrollIntoView({block:'center'})", timeout=5000)
                        page.wait_for_timeout(500)
                        page.screenshot(path=str(OUT / f"{name}.png"), timeout=15000, animations="disabled")
                        status["ok"] = True
                    except Exception as error:
                        print(f"::warning::{name}: {error}", flush=True)
                        status["error"] = str(error)[:400]
                    finally:
                        if page:
                            page.close()
                    outcomes.append(status)
                browser.close()
        finally:
            server.shutdown()
    (OUT / "manifest.json").write_text(json.dumps(outcomes, ensure_ascii=False, indent=2))
    print(f"Captured {sum(x['ok'] for x in outcomes)}/{len(outcomes)} screenshots")
    if not all(x["ok"] for x in outcomes):
        print("::warning::Some screenshots unavailable; report can still be published.")

if __name__ == "__main__":
    main()
