import pandas as pd
from surprise import Dataset, Reader, SVD
from surprise.model_selection import train_test_split

# Load Book-Crossing dataset (assume ratings.csv in dataset/)
ratings_path = 'dataset/ratings.csv'
ratings = pd.read_csv(ratings_path, delimiter=';')

# Prepare data for Surprise
reader = Reader(rating_scale=(1, 10))
data = Dataset.load_from_df(ratings[['User-ID', 'ISBN', 'Rating']], reader)
trainset, testset = train_test_split(data, test_size=0.2)

# Train SVD collaborative filtering model
model = SVD()
model.fit(trainset)

# Recommend books for a sample user
sample_user = ratings['User-ID'].iloc[0]
user_books = ratings[ratings['User-ID'] == sample_user]['ISBN'].tolist()

print(f"Recommendations for User {sample_user}:")
count = 0
for isbn in ratings['ISBN'].unique():
    if isbn not in user_books:
        pred = model.predict(sample_user, isbn)
        if pred.est > 7:  # Recommend if predicted rating > 7
            print(f"Book ISBN: {isbn}, Predicted Rating: {pred.est:.2f}")
            count += 1
        if count >= 5:
            break
