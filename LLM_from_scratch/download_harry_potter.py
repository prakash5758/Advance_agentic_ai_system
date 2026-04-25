"""
Harry Potter Books Downloader and Reader
Downloads all 7 Harry Potter books from Project Gutenberg and reads them in Python.
"""

import os
from pathlib import Path

import requests

# Project Gutenberg URLs for Harry Potter books
HARRY_POTTER_BOOKS = {
    1: {
        "title": "Harry Potter and the Philosopher's Stone",
        "url": "https://www.gutenberg.org/cache/epub/3825/pg3825.txt",
        "filename": "hp1_philosophers_stone.txt",
    },
    2: {
        "title": "Harry Potter and the Chamber of Secrets",
        "url": "https://www.gutenberg.org/cache/epub/4085/pg4085.txt",
        "filename": "hp2_chamber_of_secrets.txt",
    },
    3: {
        "title": "Harry Potter and the Prisoner of Azkaban",
        "url": "https://www.gutenberg.org/cache/epub/5043/pg5043.txt",
        "filename": "hp3_prisoner_of_azkaban.txt",
    },
    4: {
        "title": "Harry Potter and the Goblet of Fire",
        "url": "https://www.gutenberg.org/cache/epub/5084/pg5084.txt",
        "filename": "hp4_goblet_of_fire.txt",
    },
    5: {
        "title": "Harry Potter and the Order of the Phoenix",
        "url": "https://www.gutenberg.org/cache/epub/5115/pg5115.txt",
        "filename": "hp5_order_of_phoenix.txt",
    },
    6: {
        "title": "Harry Potter and the Half-Blood Prince",
        "url": "https://www.gutenberg.org/cache/epub/5647/pg5647.txt",
        "filename": "hp6_half_blood_prince.txt",
    },
    7: {
        "title": "Harry Potter and the Deathly Hallows",
        "url": "https://www.gutenberg.org/cache/epub/5659/pg5659.txt",
        "filename": "hp7_deathly_hallows.txt",
    },
}


class HarryPotterDownloader:
    """Downloads and manages Harry Potter books."""

    def __init__(self, output_dir="harry_potter_books"):
        """Initialize the downloader with an output directory."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.books_data = {}

    def download_books(self, books_to_download=None):
        """
        Download Harry Potter books from Project Gutenberg.

        Args:
            books_to_download: List of book numbers (1-7) to download.
                              If None, downloads all books.
        """
        if books_to_download is None:
            books_to_download = list(HARRY_POTTER_BOOKS.keys())

        for book_num in books_to_download:
            if book_num not in HARRY_POTTER_BOOKS:
                print(f"Invalid book number: {book_num}")
                continue

            book_info = HARRY_POTTER_BOOKS[book_num]
            filepath = self.output_dir / book_info["filename"]

            # Check if file already exists
            if filepath.exists():
                print(f"✓ Book {book_num}: {book_info['title']} (already downloaded)")
                with open(filepath, "r", encoding="utf-8") as f:
                    self.books_data[book_num] = f.read()
                continue

            print(f"Downloading Book {book_num}: {book_info['title']}...")
            try:
                response = requests.get(book_info["url"], timeout=30)
                response.raise_for_status()

                # Save to file
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(response.text)

                # Store in memory
                self.books_data[book_num] = response.text
                print(f"✓ Successfully downloaded: {book_info['filename']}")

            except requests.exceptions.RequestException as e:
                print(f"✗ Failed to download book {book_num}: {e}")
            except Exception as e:
                print(f"✗ Error processing book {book_num}: {e}")

    def read_book(self, book_num):
        """Read a specific Harry Potter book."""
        if book_num in self.books_data:
            return self.books_data[book_num]

        filepath = self.output_dir / HARRY_POTTER_BOOKS[book_num]["filename"]
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
                self.books_data[book_num] = content
                return content

        raise FileNotFoundError(f"Book {book_num} not found. Please download it first.")

    def read_all_books(self):
        """Read all available Harry Potter books."""
        all_books = {}
        for book_num in range(1, 8):
            try:
                all_books[book_num] = self.read_book(book_num)
            except FileNotFoundError:
                print(f"Book {book_num} not available")
        return all_books

    def get_book_stats(self, book_num):
        """Get statistics about a specific book."""
        content = self.read_book(book_num)
        return {
            "title": HARRY_POTTER_BOOKS[book_num]["title"],
            "word_count": len(content.split()),
            "character_count": len(content),
            "line_count": len(content.split("\n")),
        }

    def get_all_books_stats(self):
        """Get statistics for all downloaded books."""
        stats = {}
        for book_num in self.books_data.keys():
            stats[book_num] = self.get_book_stats(book_num)
        return stats

    def combine_all_books(self):
        """Combine all books into one text."""
        combined = ""
        for book_num in sorted(self.books_data.keys()):
            combined += self.books_data[book_num] + "\n\n"
        return combined


def main():
    """Main function to demonstrate usage."""
    # Initialize downloader
    downloader = HarryPotterDownloader(output_dir="harry_potter_books")

    # Download all books
    print("=" * 60)
    print("Harry Potter Books Downloader")
    print("=" * 60)
    downloader.download_books()

    # Print statistics
    print("\n" + "=" * 60)
    print("Book Statistics")
    print("=" * 60)
    stats = downloader.get_all_books_stats()

    total_words = 0
    for book_num in sorted(stats.keys()):
        book_stats = stats[book_num]
        print(f"\nBook {book_num}: {book_stats['title']}")
        print(f"  Words: {book_stats['word_count']:,}")
        print(f"  Characters: {book_stats['character_count']:,}")
        print(f"  Lines: {book_stats['line_count']:,}")
        total_words += book_stats["word_count"]

    print(f"\n{'=' * 60}")
    print(f"Total words across all books: {total_words:,}")
    print(f"{'=' * 60}")

    # Example: Read a specific book
    print("\n" + "=" * 60)
    print("Sample: First 500 characters of Book 1")
    print("=" * 60)
    book1_content = downloader.read_book(1)
    print(book1_content[:500])

    # Get all books as a combined text
    print("\nAll books have been downloaded and are ready for processing!")
    print(f"Location: {downloader.output_dir.absolute()}")


if __name__ == "__main__":
    main()
