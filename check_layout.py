from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(__file__).resolve().parent / "static" / "index.html"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", headless=True)
    for width, height in ((1280, 720), (1200, 660), (1024, 600)):
        page = browser.new_page(viewport={"width":width,"height":height})
        page.goto(html.as_uri())
        page.evaluate("document.querySelector('#authDialog').close()")
        start = page.locator("#question").bounding_box()
        page.evaluate("""() => {
            const response=document.querySelector('#response');
            response.hidden=false;
            response.textContent='Long answer '.repeat(1500);
            const sources=document.querySelector('#sources');
            for(let i=0;i<5;i++){
                const card=document.createElement('div');
                card.className='card';
                const text=document.createElement('p');
                text.className='source-text';
                text.textContent='Long source passage '.repeat(400);
                card.append(text);
                sources.append(card);
            }
        }""")
        end=page.locator("#question").bounding_box()
        answer=page.locator("#response").bounding_box()
        assert abs(start["y"]-end["y"]) < 2,(start,end)
        assert answer["height"] >= height*0.55, (width,height,answer)
        assert page.evaluate("document.documentElement.scrollHeight <= innerHeight + 1")
        assert page.locator(".sources").evaluate("(el) => el.scrollHeight > el.clientHeight")
        assert page.locator("#response").evaluate("(el) => el.scrollHeight > el.clientHeight")
        page.locator("#response").hover()
        page.mouse.wheel(0,700)
        page.wait_for_function("document.querySelector('#response').scrollTop > 0")
        print(f"{width}x{height}: answer height {answer['height']:.0f}px; composer stable; wheel scroll works.")
        page.close()
    browser.close()
