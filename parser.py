import csv
import logging
from dataclasses import dataclass, astuple
from typing import List, Optional
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from requests.exceptions import RequestException

# ==========================================
# Configuration & Professional Logging Setup
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class Quote:
    """Data model representing a single extracted quote."""
    author: str
    text: str

class WebScraper:
    """
    A robust, object-oriented web scraper designed for reliable data extraction.
    """
    
    def __init__(self, base_url: str, output_file: str):
        self.base_url = base_url
        self.output_file = Path(output_file)
        # Using a standard User-Agent to prevent basic bot-blocking mechanisms
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def fetch_page(self) -> Optional[str]:
        """Fetches the HTML content from the target URL with error handling."""
        try:
            logger.info(f"Initiating secure request to: {self.base_url}")
            response = requests.get(self.base_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except RequestException as e:
            logger.error(f"Network request failed for {self.base_url}: {e}")
            return None

    def parse_quotes(self, html_content: str) -> List[Quote]:
        """Parses the raw HTML content to extract structured quote data."""
        logger.info("Initializing HTML parser...")
        soup = BeautifulSoup(html_content, 'html.parser')
        quotes_data = []
        
        for quote_block in soup.find_all('div', class_='quote'):
            try:
                text = quote_block.find('span', class_='text').text.strip()
                author = quote_block.find('small', class_='author').text.strip()
                quotes_data.append(Quote(author=author, text=text))
            except AttributeError as e:
                logger.warning(f"Skipping malformed node structure: {e}")
                continue
                
        logger.info(f"Successfully extracted {len(quotes_data)} data points.")
        return quotes_data

    def export_to_csv(self, data: List[Quote]) -> None:
        """Exports the structured dataset to a formatted CSV file."""
        if not data:
            logger.warning("Dataset is empty. Aborting export operation.")
            return

        try:
            logger.info(f"Writing data pipeline to {self.output_file}...")
            # Using context manager for safe file handling
            with open(self.output_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['Author', 'Quote'])
                writer.writerows([astuple(quote) for quote in data])
            logger.info("Data export completed successfully.")
        except IOError as e:
            logger.error(f"I/O Exception during file writing {self.output_file}: {e}")

    def run(self) -> None:
        """Executes the complete end-to-end scraping pipeline."""
        logger.info("Starting WebScraper pipeline...")
        html_content = self.fetch_page()
        
        if html_content:
            extracted_data = self.parse_quotes(html_content)
            self.export_to_csv(extracted_data)
        else:
            logger.critical("Pipeline terminated early due to fetching failure.")

if __name__ == '__main__':
    scraper = WebScraper(
        base_url='https://quotes.toscrape.com/',
        output_file='extracted_portfolio_data.csv'
    )
    scraper.run()