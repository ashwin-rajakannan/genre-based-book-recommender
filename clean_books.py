"""
Clean book dataset by removing genres with only one unique rating.
"""
import pandas as pd

books_path = 'dataset/book32-listing.csv'
cleaned_path = 'dataset/book32-listing.cleaned.csv'
col_names = ['ISBN', 'Image', 'ImageURL', 'Title', 'Author', 'Rating', 'Genre']
df = pd.read_csv(books_path, sep=',', usecols=range(7), names=col_names, header=0, encoding='utf-8')

# Find genres with only one unique rating

# Find genres with less than 2 unique ratings
low_rating_genres = df.groupby('Genre')['Rating'].nunique()
problem_genres = low_rating_genres[low_rating_genres < 2].index.tolist()

# Remove books in those genres
cleaned_df = df[~df['Genre'].isin(problem_genres)]

print(f"Removed {len(df) - len(cleaned_df)} books from genres with only one unique rating.")
print(f"Cleaned dataset has {len(cleaned_df)} books.")

# Save cleaned dataset
cleaned_df.to_csv(cleaned_path, index=False)
print(f"Cleaned CSV saved to {cleaned_path}")