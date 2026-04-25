"""
Tokenizer Module for Harry Potter Books
Uses tiktoken to encode and decode text, integrating with download_harry_potter.py
"""

from typing import List, Union

import tiktoken
from download_harry_potter import HarryPotterDownloader


class Tokenizer:
    """Base tokenizer class for encoding and decoding text using tiktoken."""

    def __init__(self, model="gpt2"):
        """
        Initialize the tokenizer with a specific model encoding.

        Args:
            model: The model encoding to use (default: "gpt2")
                   Options: "gpt2", "cl100k_base" (for GPT-3.5/4), etc.
        """
        self.model = model
        self.encoding = tiktoken.get_encoding(model)
        self.token_count = 0

    def encode(self, text: str) -> List[int]:
        """
        Encode text into tokens.

        Args:
            text: The text to encode

        Returns:
            List of token IDs
        """
        tokens = self.encoding.encode(text)
        self.token_count = len(tokens)
        return tokens

    def decode(self, tokens: List[int]) -> str:
        """
        Decode tokens back into text.

        Args:
            tokens: List of token IDs to decode

        Returns:
            Decoded text string
        """
        return self.encoding.decode(tokens)

    def get_token_count(self) -> int:
        """Get the count of tokens from the last encoding operation."""
        return self.token_count

    def encode_with_metadata(self, text: str) -> dict:
        """
        Encode text and return metadata about the encoding.

        Args:
            text: The text to encode

        Returns:
            Dictionary with tokens, count, and text length info
        """
        tokens = self.encode(text)
        return {
            "tokens": tokens,
            "token_count": len(tokens),
            "text_length": len(text),
            "compression_ratio": len(text) / len(tokens) if tokens else 0,
        }


class HarryPotterTokenizer:
    """Tokenizer specialized for Harry Potter books."""

    def __init__(self, model="gpt2", output_dir="harry_potter_books"):
        """
        Initialize the Harry Potter tokenizer.

        Args:
            model: Tokenizer model to use
            output_dir: Directory containing Harry Potter books
        """
        self.tokenizer = Tokenizer(model=model)
        self.downloader = HarryPotterDownloader(output_dir=output_dir)
        self.tokenized_books = {}

    def tokenize_book(self, book_num: int) -> dict:
        """
        Tokenize a specific Harry Potter book.

        Args:
            book_num: Book number (1-7)

        Returns:
            Dictionary with book title, tokens, and metadata
        """
        book_content = self.downloader.read_book(book_num)
        metadata = self.tokenizer.encode_with_metadata(book_content)

        self.tokenized_books[book_num] = {
            "title": self.downloader.get_book_stats(book_num)["title"],
            "tokens": metadata["tokens"],
            "token_count": metadata["token_count"],
            "text_length": metadata["text_length"],
            "compression_ratio": metadata["compression_ratio"],
        }

        return self.tokenized_books[book_num]

    def tokenize_all_books(self) -> dict:
        """
        Tokenize all available Harry Potter books.

        Returns:
            Dictionary with tokenized data for all books
        """
        for book_num in range(1, 8):
            try:
                self.tokenize_book(book_num)
            except FileNotFoundError:
                print(f"Book {book_num} not available for tokenization")

        return self.tokenized_books

    def get_combined_tokens(self) -> List[int]:
        """
        Get all tokens from all books combined.

        Returns:
            List of all tokens across all books
        """
        combined_tokens = []
        for book_num in sorted(self.tokenized_books.keys()):
            combined_tokens.extend(self.tokenized_books[book_num]["tokens"])
        return combined_tokens

    def decode_book(self, book_num: int) -> str:
        """
        Decode tokens back to text for a specific book.

        Args:
            book_num: Book number (1-7)

        Returns:
            Decoded text string
        """
        if book_num not in self.tokenized_books:
            raise ValueError(f"Book {book_num} has not been tokenized yet")

        return self.tokenizer.decode(self.tokenized_books[book_num]["tokens"])

    def get_tokenization_stats(self) -> dict:
        """
        Get comprehensive tokenization statistics for all books.

        Returns:
            Dictionary with statistics about tokenization
        """
        stats = {
            "total_books_tokenized": len(self.tokenized_books),
            "books": self.tokenized_books,
            "overall_stats": {
                "total_tokens": sum(b["token_count"] for b in self.tokenized_books.values()),
                "total_characters": sum(b["text_length"] for b in self.tokenized_books.values()),
                "average_compression_ratio": sum(
                    b["compression_ratio"] for b in self.tokenized_books.values()
                )
                / len(self.tokenized_books)
                if self.tokenized_books
                else 0,
            },
        }
        return stats

    def preview_tokens(self, book_num: int, num_tokens: int = 50) -> dict:
        """
        Preview the first N tokens of a book with their decoded text.

        Args:
            book_num: Book number (1-7)
            num_tokens: Number of tokens to preview

        Returns:
            Dictionary with token IDs and decoded text
        """
        if book_num not in self.tokenized_books:
            raise ValueError(f"Book {book_num} has not been tokenized yet")

        tokens = self.tokenized_books[book_num]["tokens"][:num_tokens]
        decoded_text = self.tokenizer.decode(tokens)

        return {"tokens": tokens, "decoded_text": decoded_text, "num_tokens": len(tokens)}


def main():
    """Demonstrate the tokenizer functionality."""
    print("=" * 70)
    print("Harry Potter Tokenizer")
    print("=" * 70)

    # Initialize tokenizer
    hp_tokenizer = HarryPotterTokenizer(model="gpt2")

    # Download and tokenize books
    print("\nDownloading Harry Potter books...")
    hp_tokenizer.downloader.download_books()

    print("\nTokenizing all Harry Potter books...")
    hp_tokenizer.tokenize_all_books()

    # Print statistics
    stats = hp_tokenizer.get_tokenization_stats()
    print("\n" + "=" * 70)
    print("Tokenization Statistics")
    print("=" * 70)

    for book_num, book_data in sorted(stats["books"].items()):
        print(f"\nBook {book_num}: {book_data['title']}")
        print(f"  Token Count: {book_data['token_count']:,}")
        print(f"  Character Count: {book_data['text_length']:,}")
        print(f"  Compression Ratio: {book_data['compression_ratio']:.2f}")

    print(f"\n{'=' * 70}")
    print(f"Total Tokens (All Books): {stats['overall_stats']['total_tokens']:,}")
    print(f"Total Characters (All Books): {stats['overall_stats']['total_characters']:,}")
    print(f"Average Compression Ratio: {stats['overall_stats']['average_compression_ratio']:.2f}")
    print(f"{'=' * 70}")

    # Preview example
    print("\n" + "=" * 70)
    print("Token Preview (First 50 tokens of Book 1)")
    print("=" * 70)
    preview = hp_tokenizer.preview_tokens(1, num_tokens=50)
    print(f"Decoded Text:\n{preview['decoded_text']}")
    print(f"\nToken IDs: {preview['tokens'][:20]}... (showing first 20)")


if __name__ == "__main__":
    main()
