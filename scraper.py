import asyncio
import sys
import os
import pandas as pd
from playwright.async_api import async_playwright

async def scrape_google_maps(query, limit=30):
    async with async_playwright() as p:
        print("Запуск браузера Chromium...")
        # Запускаємо браузер у видимому режимі (headless=False), щоб бачити процес і уникати капчі
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            locale="uk-UA",
            viewport={"width": 1280, "height": 800}
        )
        page = await context.new_page()
        
        print("Перехід на Google Maps...")
        await page.goto("https://www.google.com/maps")
        
        # Чекаємо наявності поля пошуку (з обробкою сторінки згоди Google Consent)
        try:
            await page.wait_for_selector("input[name='q']", timeout=5000)
        except Exception:
            print(f"Пошуковий рядок не знайдено за 5 сек. Поточний URL: {page.url}. Заголовок сторінки: '{await page.title()}'.")
            
            # Діагностика кнопок у головному вікні
            try:
                buttons = await page.locator("button").all()
                print(f"Діагностика: знайдено кнопок у головному вікні: {len(buttons)}")
                for idx, btn in enumerate(buttons):
                    try:
                        print(f"  Кнопка [{idx}]: Text='{await btn.inner_text()}', ID='{await btn.get_attribute('id')}'")
                    except Exception:
                        pass
            except Exception as diag_btn_err:
                print(f"Помилка при діагностиці кнопок: {diag_btn_err}")

            # Діагностика iframes
            try:
                iframes = await page.locator("iframe").all()
                print(f"Діагностика: знайдено iframes: {len(iframes)}")
                for idx, iframe_el in enumerate(iframes):
                    try:
                        print(f"  Iframe [{idx}]: ID='{await iframe_el.get_attribute('id')}', Src='{await iframe_el.get_attribute('src')}'")
                    except Exception:
                        pass
            except Exception as diag_ifr_err:
                print(f"Помилка при діагностиці iframes: {diag_ifr_err}")
            
            consent_clicked = False
            # Список текстів для пошуку кнопки згоди (як тегів button, так і будь-яких елементів)
            consent_texts = ["Прийняти все", "Принять все", "Accept all", "I agree", "Згоден", "Погоджуюсь"]
            
            # 1. Шукаємо кнопку згоди в головному вікні (за текстом на будь-якому елементі)
            print("Шукаємо кнопку згоди в головному вікні...")
            for text in consent_texts:
                try:
                    # Шукаємо елемент за текстом
                    loc = page.locator(f'text="{text}"').last
                    if await loc.count() > 0 and await loc.is_visible():
                        await loc.click()
                        print(f"Натиснуто елемент згоди за текстом: '{text}' в головному вікні.")
                        consent_clicked = True
                        break
                except Exception:
                    continue

            # 2. Якщо не знайшли, шукаємо всередині iframe
            if not consent_clicked:
                print("Кнопку не знайдено в головному вікні. Шукаємо всередині iframe...")
                try:
                    iframe = page.frame_locator('iframe')
                    for text in consent_texts:
                        try:
                            loc = iframe.locator(f'text="{text}"').first
                            if await loc.count() > 0:
                                await loc.click()
                                print(f"Натиснуто елемент згоди '{text}' всередині iframe.")
                                consent_clicked = True
                                break
                        except Exception:
                            continue
                except Exception as iframe_err:
                    print(f"Помилка при спробі знайти кнопку в iframe: {iframe_err}")
            
            if consent_clicked:
                print("Очікуємо перенаправлення на карти та появи поля пошуку...")
                await page.wait_for_selector("input[name='q']", timeout=15000)
            else:
                print("Кнопку згоди не знайдено. Чекаємо завантаження поля пошуку ще 10 секунд...")
                await page.wait_for_selector("input[name='q']", timeout=10000)
        
        print(f"Пошук за запитом: '{query}'...")
        await page.fill("input[name='q']", query)
        await page.keyboard.press("Enter")
        
        # Чекаємо появи результатів
        feed_selector = 'div[role="feed"]'
        try:
            await page.wait_for_selector(feed_selector, timeout=15000)
        except Exception:
            print("Панель результатів не знайдена. Перевірте запит або підключення.")
            await browser.close()
            return []

        # Прокручуємо бічну панель для завантаження списку
        print("Прокручуємо список результатів...")
        feed = page.locator(feed_selector)
        
        last_count = 0
        retries = 0
        while True:
            # Скролимо контейнер вниз
            await page.evaluate('(feed) => feed.scrollBy(0, 8000)', await feed.element_handle())
            await page.wait_for_timeout(2000)
            
            # Шукаємо всі посилання на картки закладів
            links = await page.locator('a[href*="/maps/place/"]').all()
            current_count = len(links)
            print(f"Знайдено посилань: {current_count}...")
            
            if current_count >= limit:
                print(f"Досягнуто ліміту у {limit} записів.")
                break
                
            if current_count == last_count:
                retries += 1
                if retries > 7:  # якщо після 7 прокруток список не збільшився — це кінець
                    print("Досягнуто кінця списку в Google Maps.")
                    break
            else:
                retries = 0
                last_count = current_count
                
        # Отримуємо фінальний список посилань
        links = await page.locator('a[href*="/maps/place/"]').all()
        links = links[:limit]
        
        results = []
        print(f"Починаємо збір деталей для {len(links)} закладу(ів)...")
        
        for index, link in enumerate(links):
            try:
                # Зчитуємо назву з атрибуту або тексту
                title = await link.get_attribute("aria-label")
                if not title:
                    title = await link.inner_text()
                    title = title.split("\n")[0] if title else "Без назви"
                
                print(f"[{index + 1}/{len(links)}] Аналізуємо: {title}...")
                
                # Клікаємо на картку, щоб відкрити панель деталей справа
                await link.click()
                await page.wait_for_timeout(2000) # чекаємо завантаження картки
                
                # Перевіряємо чи заклад не зачинений назавжди
                closed_el = page.locator('span:has-text("Зачинено назавжди"), span:has-text("Тимчасово зачинено")')
                if await closed_el.count() > 0:
                    print(f"-> Пропущено (заклад зачинено)")
                    continue
                
                # Витягуємо номер телефону
                phone = "Не вказано"
                phone_el = page.locator('button[data-item-id^="phone:tel:"]')
                if await phone_el.count() > 0:
                    phone_val = await phone_el.first.get_attribute("data-item-id")
                    phone = phone_val.replace("phone:tel:", "").strip()
                
                # Витягуємо веб-сайт
                website = "Немає сайту"
                web_el = page.locator('a[data-item-id="authority"]')
                if await web_el.count() > 0:
                    website = await web_el.first.get_attribute("href")
                
                # Витягуємо адресу
                address = "Не вказано"
                addr_el = page.locator('button[data-item-id="address"]')
                if await addr_el.count() > 0:
                    address = await addr_el.first.inner_text()
                
                # Витягуємо рейтинг та кількість відгуків
                rating = "Немає рейтингу"
                reviews = "0"
                rating_el = page.locator('div.F7nice span[aria-hidden="true"]')
                if await rating_el.count() > 0:
                    rating = await rating_el.first.inner_text()
                    
                    # Кількість відгуків (шукаємо текст в дужках або сусідній span)
                    rev_el = page.locator('div.F7nice span:has-text("відгук"), div.F7nice span:has-text("відгуків")')
                    if await rev_el.count() > 0:
                        rev_text = await rev_el.first.inner_text()
                        reviews = ''.join(filter(str.isdigit, rev_text))
                
                results.append({
                    "Назва": title,
                    "Телефон": phone,
                    "Сайт": website,
                    "Адреса": address,
                    "Рейтинг": rating,
                    "Відгуки (к-сть)": reviews,
                    "Посилання Maps": await link.get_attribute("href")
                })
                
            except Exception as e:
                print(f"Помилка при зборі даних для {title}: {e}")
                
        await browser.close()
        return results

if __name__ == "__main__":
    # За замовчуванням парсимо СТО в Києві, якщо не передано параметрів
    query = sys.argv[1] if len(sys.argv) > 1 else "СТО Київ"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    
    print(f"=== СТАРТ ПАРСИНГУ ===")
    print(f"Запит: {query}")
    print(f"Ліміт записів: {limit}")
    
    results = asyncio.run(scrape_google_maps(query, limit))
    
    if results:
        # Зберігаємо результати в Excel
        df = pd.DataFrame(results)
        filename = "leads_output.xlsx"
        df.to_excel(filename, index=False)
        print(f"\n=== УСПІХ ===")
        print(f"Зібрано {len(results)} активних лідів.")
        print(f"Файл збережено під назвою: {os.path.abspath(filename)}")
    else:
        print("\nНе вдалося зібрати жодного запису.")
