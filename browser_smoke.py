import os, subprocess, sys, tempfile, time
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright

env = {**os.environ, "DOCUMIND_DATA": tempfile.mkdtemp()}
server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8765"], cwd=Path(__file__).parent, env=env)
try:
    for _ in range(100):
        try:
            if httpx.get("http://127.0.0.1:8765").status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(.2)
    with sync_playwright() as browser:
        instance = browser.chromium.launch(executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", headless=True)
        page = instance.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto("http://127.0.0.1:8765")
        page.locator("#email").fill("browser@example.com")
        page.locator("#password").fill("browser-test-password")
        page.locator("#register").click()
        page.locator("#authDialog").wait_for(state="hidden")
        page.locator("#files").set_input_files({"name":"paper.txt","mimeType":"text/plain","buffer":b"Document analysis example."})
        page.locator("#library").get_by_text("ready", exact=False).wait_for(timeout=10000)
        page.locator("#settingsButton").click()
        page.locator("#mode").select_option("hosted")
        assert page.locator("#generation").input_value()=="gpt-4o-mini"
        page.locator("#closeSettings").click()
        assert not errors, errors
        page.locator("#logout").click()
        page.locator("#authDialog").wait_for(state="visible")
        instance.close()
        print("Browser smoke test passed")
finally:
    server.terminate()
    server.wait(timeout=10)

