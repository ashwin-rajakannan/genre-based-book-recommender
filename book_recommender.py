"""
Book Recommendation System - Python Script Version
This module provides functions for loading, filtering, and recommending books from a CSV dataset.
"""
import pandas as pd

# Load books dataset
def load_books(csv_path):
    col_names = ['ISBN', 'Image', 'ImageURL', 'Title', 'Author', 'Rating', 'Genre']
    df = pd.read_csv(csv_path, sep=',', usecols=range(7), names=col_names, header=0, encoding='utf-8')
    return df

# Filter/search books
def filter_books(df, search_term=None, isbn=None, title=None, author=None, rating=None, genre=None, order_by=None):
    filtered = df.copy()
    if search_term:
        mask = (
            filtered['Title'].str.contains(search_term, case=False, na=False) |
            filtered['Author'].str.contains(search_term, case=False, na=False) |
            filtered['ISBN'].astype(str).str.contains(search_term, case=False, na=False)
        )
        filtered = filtered[mask]
    if isbn:
        filtered = filtered[filtered['ISBN'].astype(str).str.contains(str(isbn), case=False, na=False)]
    if title:
        filtered = filtered[filtered['Title'].str.contains(title, case=False, na=False)]
    if author:
        filtered = filtered[filtered['Author'].str.contains(author, case=False, na=False)]
    if rating:
        filtered = filtered[filtered['Rating'].astype(str) == str(rating)]
    if genre:
        filtered = filtered[filtered['Genre'].str.contains(genre, case=False, na=False)]
    if order_by:
        if order_by.lower() == 'latest':
            filtered = filtered.sort_index(ascending=False)
        elif order_by.lower() == 'rating':
            filtered = filtered.sort_values(by='Rating', ascending=False)
        elif order_by.lower() == 'title':
            filtered = filtered.sort_values(by='Title')
    return filtered

# Example usage (for demo/testing)
if __name__ == "__main__":
    books_path = 'dataset/book32-listing.csv'
    df = load_books(books_path)
    print(f"Loaded {len(df)} books.")

    # Curated list of valid genres (add/remove as needed)
    valid_genres = [
        "Calendars", "Science Fiction & Fantasy", "Romance", "Children's Books", "Mystery, Thriller & Suspense",
        "Comics & Graphic Novels", "Cookbooks, Food & Wine", "Biographies & Memoirs", "Christian Books & Bibles",
        "Medical Books", "Parenting & Relationships", "Politics & Social Sciences", "Reference", "Religion & Spirituality",
        "Self-Help", "Sports & Outdoors", "Teen & Young Adult", "Travel", "History", "Business & Money",
        "Education & Teaching", "Engineering & Transportation", "Arts & Photography", "Computers & Technology",
        "Crafts, Hobbies & Home", "Health, Fitness & Dieting", "Humor & Entertainment", "Law", "Literature & Fiction",
        "Science & Math"
    ]
    print("\nAvailable genres:")
    for g in valid_genres:
        print(f"- {g}")

    # Prompt user to enter filters
    user_genre = input("\nEnter a genre from the list above (or leave blank for all): ").strip()
    user_author = input("Enter author name (or leave blank for all): ").strip()
    user_rating = input("Enter rating (or leave blank for all): ").strip()
    user_search = input("Enter search term (title, author, ISBN, or leave blank): ").strip()

    # Validate genre
    genre_filter = user_genre if user_genre in valid_genres else None
    if user_genre and not genre_filter:
        print(f"Genre '{user_genre}' not found. Showing results for all genres.")

    # Validate rating
    rating_filter = user_rating if user_rating.isdigit() else None
    if user_rating and not rating_filter:
        print(f"Rating '{user_rating}' is not valid. Ignoring rating filter.")

    # Apply filters
    filtered_results = filter_books(
        df,
        search_term=user_search if user_search else None,
        author=user_author if user_author else None,
        rating=rating_filter,
        genre=genre_filter
    )

    print(f"\nFound {len(filtered_results)} books matching your filters:")
    if filtered_results.empty:
        print("No books found.")
    else:
        # Display ImageURL, Title, Author, Genre in a formatted table
        display_cols = ["ImageURL", "Title", "Author", "Genre"]
        print(filtered_results[display_cols].head(10).to_string(index=False))
