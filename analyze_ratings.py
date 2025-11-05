"""
Analyze rating distribution by genre in the book dataset.
"""
import pandas as pd

books_path = 'dataset/book32-listing.csv'
col_names = ['ISBN', 'Image', 'ImageURL', 'Title', 'Author', 'Rating', 'Genre']
df = pd.read_csv(books_path, sep=',', usecols=range(7), names=col_names, header=0, encoding='utf-8')

# Group by genre and show rating statistics
rating_stats = df.groupby('Genre')['Rating'].describe()
print("Rating distribution by genre:")
print(rating_stats)

# Show genres with only one unique rating
single_rating_genres = df.groupby('Genre')['Rating'].nunique()
problem_genres = single_rating_genres[single_rating_genres == 1].index.tolist()
if problem_genres:
    print("\nGenres with only one unique rating:")
    for g in problem_genres:
        print(f"- {g}")
else:
    print("\nAll genres have diverse ratings.")
