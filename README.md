# 📍 Google Maps Leads Scraper

An advanced, asynchronous Python-based scraper designed to gather business leads from Google Maps. Built on top of **Playwright** and **Pandas**, it automatically extracts essential contact information and business metrics into structured Excel sheets.

This tool is highly valuable for lead generation, B2B sales campaigns, and market analysis.

---

## ✨ Features
* **Asynchronous Execution:** Fast and non-blocking performance using Python's `asyncio` and Playwright.
* **Consent Screen Bypass:** Programmatically handles Google's Consent/Cookie dialogs.
* **Smart Infinite Scrolling:** Automatically scrolls the sidebar to load the requested number of businesses.
* **Lead Validation:** Detects and filters out permanently or temporarily closed businesses.
* **Data Fields Extracted:**
  * Business Name
  * Phone Number (from `phone:tel:` attributes)
  * Website URL
  * Full Physical Address
  * Rating (e.g., 4.7)
  * Number of Reviews
  * Google Maps URL
* **Excel Export:** Exports clean, ready-to-use data in `.xlsx` format.

---

## 🛠️ Requirements & Installation

1. Clone or download this directory to your computer.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install the Playwright browser binaries:
   ```bash
   playwright install chromium
   ```

---

## 🚀 How to Use

You can run the script from the command line by passing the search query and the target limit (number of businesses to scrape) as arguments:

```bash
python scraper.py "[SEARCH_QUERY]" [LIMIT]
```

### Examples:
* Scrape 20 auto repair shops in Kyiv (default query):
  ```bash
  python scraper.py
  ```
* Scrape 50 dental clinics in Chicago:
  ```bash
  python scraper.py "Dentist in Chicago" 50
  ```
* Scrape 30 cafes in London:
  ```bash
  python scraper.py "Cafe in London" 30
  ```

---

## 📁 Output

The scraper generates an Excel spreadsheet named `leads_output.xlsx` in the same directory. The output columns are:
* **Назва** (Name)
* **Телефон** (Phone)
* **Сайт** (Website)
* **Адреса** (Address)
* **Рейтинг** (Rating)
* **Відгуки (к-сть)** (Reviews count)
* **Посилання Maps** (Google Maps URL)

---

## ⚠️ Disclaimer
This script is intended for educational and personal research purposes. Please review Google's Terms of Service regarding automated data collection before running active scans.
