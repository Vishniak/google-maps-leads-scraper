import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        print("Launching browser...")
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print("Navigating to Google Maps...")
        await page.goto("https://www.google.com/maps")
        print(f"URL: {page.url}")
        print(f"Title: {await page.title()}")
        await page.wait_for_timeout(5000)
        
        print("\n--- INPUT ELEMENTS ---")
        inputs = await page.locator("input").all()
        for idx, inp in enumerate(inputs):
            print(f"Input [{idx}]: ID='{await inp.get_attribute('id')}', Name='{await inp.get_attribute('name')}', Class='{await inp.get_attribute('class')}', Placeholder='{await inp.get_attribute('placeholder')}', Visible={await inp.is_visible()}")
            
        print("\n--- BUTTON ELEMENTS ---")
        buttons = await page.locator("button").all()
        for idx, btn in enumerate(buttons[:30]): # show first 30
            print(f"Button [{idx}]: ID='{await btn.get_attribute('id')}', Text='{await btn.inner_text()}', Class='{await btn.get_attribute('class')}', Visible={await btn.is_visible()}")
            
        print("\n--- IFRAME ELEMENTS ---")
        iframes = await page.locator("iframe").all()
        for idx, iframe in enumerate(iframes):
            print(f"Iframe [{idx}]: ID='{await iframe.get_attribute('id')}', Src='{await iframe.get_attribute('src')}'")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
