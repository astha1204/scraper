import requests
from bs4 import BeautifulSoup
import json
import os
from urllib.parse import urlparse, urljoin
from datetime import datetime

# PDF libraries
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


class WebScraperSpider:
    def __init__(self, urls, output_format="all", output_dir="scraped_data"):
        self.urls = urls
        self.output_format = output_format
        self.output_dir = output_dir
        self.scraped_data = []

        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)

        # Generate a base filename with domain + timestamp
        domain = urlparse(urls[0]).netloc.replace("www.", "")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.base_filename = f"{domain}_{timestamp}"

    def crawl(self, start_url, max_pages=50):
        """Crawl the full website starting from start_url"""
        domain = urlparse(start_url).netloc
        to_visit = [start_url]
        visited = set()

        while to_visit and len(self.scraped_data) < max_pages:
            url = to_visit.pop(0)
            if url in visited:
                continue
            visited.add(url)

            print(f"Crawling: {url}")
            soup = self.fetch_page(url)
            if not soup:
                continue

            # Extract data for this page
            data = self.extract_data(soup, url)
            self.scraped_data.append(data)

            # Find new internal links
            for link in soup.find_all("a", href=True):
                full_url = urljoin(url, link["href"])
                if urlparse(full_url).netloc == domain and full_url not in visited:
                    to_visit.append(full_url)

    def fetch_page(self, url):
        """Fetch a webpage and return BeautifulSoup object"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def extract_data(self, soup, url):
        """Extract useful data from a webpage"""
        # Build full image URLs
        images = [urljoin(url, img["src"]) for img in soup.find_all("img", src=True)]

        data = {
            "url": url,
            "title": soup.title.string.strip() if soup.title else "No Title",
            "headings": {
                "h1": [h.get_text(strip=True) for h in soup.find_all("h1")],
                "h2": [h.get_text(strip=True) for h in soup.find_all("h2")],
                "h3": [h.get_text(strip=True) for h in soup.find_all("h3")],
            },
            "paragraphs": [p.get_text(strip=True) for p in soup.find_all("p")],
            "links": [urljoin(url, a["href"]) for a in soup.find_all("a", href=True)],
            "images": images,  # full image URLs
            "tables": len(soup.find_all("table")),
            "forms": len(soup.find_all("form")),
            "scraped_at": datetime.now().isoformat(),
        }
        return data

    def scrape(self):
        """Run the spider on all given URLs"""
        for url in self.urls:
            print(f"Scraping: {url}")
            soup = self.fetch_page(url)
            if soup:
                data = self.extract_data(soup, url)
                self.scraped_data.append(data)

    def save_as_json(self):
        filename = os.path.join(self.output_dir, f"{self.base_filename}.json")
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.scraped_data, f, indent=4, ensure_ascii=False)
        print(f"Data saved to: {filename}")
        return filename

    def save_as_pdf(self):
        """Save scraped data as PDF and return file path"""
        filename = os.path.join(self.output_dir, f"{self.base_filename}.pdf")
        doc = SimpleDocTemplate(filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        for item in self.scraped_data:
            # URL, Title, Time
            story.append(Paragraph(f"<b>URL:</b> {item['url']}", styles['Normal']))
            story.append(Paragraph(f"<b>Title:</b> {item['title']}", styles['Normal']))
            story.append(Paragraph(f"<b>Scraped at:</b> {item['scraped_at']}", styles['Normal']))
            story.append(Spacer(1, 12))

            # Headings
            for level, headings in item["headings"].items():
                if headings:
                    story.append(Paragraph(f"<b>{level.upper()} Headings:</b>", styles['Heading3']))
                    for heading in headings:
                        story.append(Paragraph(f"• {heading}", styles['Normal']))
                    story.append(Spacer(1, 12))

            # Paragraphs (first 5 for readability)
            if item["paragraphs"]:
                story.append(Paragraph("<b>Paragraphs (first 5):</b>", styles['Heading3']))
                for para in item["paragraphs"][:5]:
                    story.append(Paragraph(para, styles['Normal']))
                story.append(Spacer(1, 12))

            # Links (first 5 only)
            if item["links"]:
                story.append(Paragraph("<b>Links (first 5):</b>", styles['Heading3']))
                for link in item["links"][:5]:
                    story.append(Paragraph(f'<a href="{link}">{link}</a>', styles['Normal']))
                story.append(Spacer(1, 12))

            # Images (first 5 URLs clickable)
            if item["images"]:
                story.append(Paragraph(f"<b>Images ({len(item['images'])} found):</b>", styles['Heading3']))
                for img_url in item["images"][:5]:
                    story.append(Paragraph(f'<a href="{img_url}">{img_url}</a>', styles['Normal']))
                story.append(Spacer(1, 12)) 

            # Summary
            summary = f"Tables: {item['tables']} | Forms: {item['forms']}"
            story.append(Paragraph(f"<b>Summary:</b> {summary}", styles['Normal']))

            # Divider
            story.append(Spacer(1, 24))
            story.append(Paragraph("=" * 80, styles['Normal']))
            story.append(Spacer(1, 24))

        doc.build(story)
        print(f"Data saved to: {filename}")
        return filename

    def save_data(self):
        """Save scraped data in the chosen format"""
        if not self.scraped_data:
            return

        saved_files = {}

        if self.output_format == "pdf":
            saved_files["pdf"] = self.save_as_pdf()
        else:  # Save all
            saved_files["pdf"] = self.save_as_pdf()
            saved_files["json"] = self.save_as_json()

        return saved_files

    def save_to_mongo(self, collection, job_id):
        """Save scraped data into MongoDB"""
        if not self.scraped_data:
            return None

        for page in self.scraped_data:
            page["job_id"] = job_id
            page["inserted_at"] = datetime.now()

        collection.insert_many(self.scraped_data)
        print(f"Inserted {len(self.scraped_data)} pages into MongoDB for job {job_id}")
        return {"inserted_count": len(self.scraped_data)}

    def search_keyword(self, keyword):
        """Search for keyword in scraped data (local search, not MongoDB)"""
        results = []
        keyword = keyword.lower()

        for item in self.scraped_data:
            matches = {
                "url": item["url"],
                "title": item["title"],
                "headings": [
                    h for lvl in item["headings"].values()
                    for h in lvl if keyword in h.lower()
                ],
                "paragraphs": [
                    p for p in item["paragraphs"] if keyword in p.lower()
                ],
            }

            if matches["headings"] or matches["paragraphs"]:
                results.append(matches)

        return results
