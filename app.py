# Simple in-memory cache for enrichment results
enrichment_cache = {}
from enrichment_cache import get_enrichment_from_db, save_enrichment_to_db
"""
Flask Web App for Book Recommendation System
"""
from flask import Flask, render_template_string, request, session, redirect, url_for
import requests
import datetime
import pandas as pd
from book_recommender import load_books, filter_books

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Needed for session

# Load dataset once at startup
books_path = 'dataset/book32-listing.csv'
df = load_books(books_path)

# Curated genres (same as script)
GENRES = [
    "Calendars", "Science Fiction & Fantasy", "Romance", "Children's Books", "Mystery, Thriller & Suspense",
    "Comics & Graphic Novels", "Cookbooks, Food & Wine", "Biographies & Memoirs", "Christian Books & Bibles",
    "Medical Books", "Parenting & Relationships", "Politics & Social Sciences", "Reference", "Religion & Spirituality",
    "Self-Help", "Sports & Outdoors", "Teen & Young Adult", "Travel", "History", "Business & Money",
    "Education & Teaching", "Engineering & Transportation", "Arts & Photography", "Computers & Technology",
    "Crafts, Hobbies & Home", "Health, Fitness & Dieting", "Humor & Entertainment", "Law", "Literature & Fiction",
    "Science & Math"
]

def get_unique_authors():
    return sorted(set(df['Author'].dropna().unique()))

def fetch_book_summary(isbn=None, title=None, author=None):
    """Fetch book summary from Google Books API using ISBN, or fallback to title/author."""
    api_url = "https://www.googleapis.com/books/v1/volumes"
    cache_key = None
    if isbn:
        cache_key = f'isbn:{isbn}'
    elif title:
        cache_key = f'title:{title}|author:{author}'
    # Try persistent cache first
    if cache_key:
        cached = get_enrichment_from_db(cache_key)
        if cached:
            print(f"[CACHE] Loaded enrichment for {cache_key}")
            return cached

    def fetch_from_api(params):
        try:
            resp = requests.get(api_url, params=params, timeout=5)
            resp.raise_for_status()
            data = resp.json()
            items = data.get('items', [])
            if items:
                volume = items[0].get('volumeInfo', {})
                description = volume.get('description', None)
                image_url = None
                if 'imageLinks' in volume:
                    image_url = volume['imageLinks'].get('thumbnail') or volume['imageLinks'].get('smallThumbnail')
                average_rating = volume.get('averageRating', None)
                ratings_count = volume.get('ratingsCount', None)
                result = {
                    'description': description,
                    'image_url': image_url,
                    'average_rating': average_rating,
                    'ratings_count': ratings_count
                }
                if cache_key:
                    print(f"[API] Fetched and cached enrichment for {cache_key}")
                    save_enrichment_to_db(cache_key, result)
                return result
        except Exception:
            pass
        return None

    # Try ISBN first
    if isbn:
        params = {'q': f'isbn:{isbn}'}
        result = fetch_from_api(params)
        if result:
            return result

    # Fallback to title/author if ISBN fails or not found
    if title:
        q = f'intitle:{title}'
        if author:
            q += f'+inauthor:{author}'
        params = {'q': q}
        result = fetch_from_api(params)
        if result:
            return result

    # If nothing found, cache and return empty result
    result = {'description': None, 'image_url': None, 'average_rating': None, 'ratings_count': None}
    if cache_key:
        print(f"[API] Fetched and cached enrichment for {cache_key}")
        save_enrichment_to_db(cache_key, result)
    return result

HTML_TEMPLATE = """

<!DOCTYPE html>
<html lang='en'>
<head>
    <title>Book Recommendation System based on Genre</title>
    <style>
    body {
        font-family: Arial, sans-serif;
        margin: 0;
        background: #18181b;
        color: #fff;
    }
    .container {
        max-width: 1400px;
        margin: 0 auto;
        padding: 0 24px;
    }
    .top-row {
        display: flex;
        flex-direction: row;
        align-items: flex-start;
        gap: 32px;
        margin-top: 32px;
        margin-bottom: 24px;
    }
    .featured, .favorites-section {
        background: #222;
        border-radius: 10px;
        padding: 24px 18px 18px 18px;
        min-width: 320px;
        max-width: 340px;
        box-shadow: 0 2px 8px #0002;
    }
    .featured {
        flex: 1;
        margin-right: 0;
    }
    .favorites-section {
        flex: 1;
        margin-left: 0;
    }
    .favorites-section h2 {
        margin-top: 0;
        margin-bottom: 1em;
    }
    .favorites-list {
        display: flex;
        flex-direction: column;
        gap: 1em;
    }
    .favorite-card {
        background: #18181b;
        border-radius: 8px;
        padding: 1em;
        text-align: left;
        color: #fff;
        box-shadow: 0 2px 8px #0002;
        display: flex;
        gap: 1em;
        align-items: center;
    }
    .favorite-card img {
        max-width: 60px;
        max-height: 80px;
        border-radius: 4px;
    }
    .favorite-card .title {
        font-weight: bold;
        font-size: 1em;
        margin-bottom: 0.2em;
    }
    .favorite-card .author {
        color: #aaa;
        font-size: 0.95em;
        margin-bottom: 0.2em;
    }
    .favorite-card .genre {
        font-size: 0.9em;
        color: #4ade80;
    }
    .form-group { margin-bottom: 1em; }
    .footer {
        background: #111;
        color: #aaa;
        text-align: center;
        padding: 24px 0 12px 0;
        font-size: 1em;
        margin-top: 48px;
    }
    .pagination {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 4px;
        margin: 32px 0 0 0;
        flex-wrap: wrap;
    }
    .page-btn, .page-ellipsis {
        background: #222;
        border-radius: 6px;
        padding: 6px 14px;
        border: none;
        margin: 0 2px;
        font-size: 1em;
        text-decoration: none;
        transition: background 0.2s;
    }
    .page-btn:hover {
        background: #4ade80;
        color: #222;
    }
    .page-btn.active {
        background: #4ade80;
        color: #fff;
        font-weight: bold;
    }
    .page-ellipsis {
        background: none;
        color: #aaa;
        padding: 6px 8px;
        cursor: default;
    }
    .grid {
        display: grid;
        grid-template-columns: repeat(auto-fit,minmax(180px,1fr));
        gap: 1.5em;
        margin-bottom: 0;
    }
    .card {
        background: #222;
        border-radius: 8px;
        padding: 1em;
        text-align: center;
        color: #fff;
        box-shadow: 0 2px 8px #0002;
    }
    .card img {
        max-width: 120px;
        max-height: 160px;
        border-radius: 4px;
        margin-bottom: 0.5em;
    }
    .card .title {
        font-weight: bold;
        font-size: 1.05em;
        margin-bottom: 0.3em;
    }
    .card .author {
        color: #aaa;
        font-size: 0.95em;
        margin-bottom: 0.2em;
    }
    .card .genre {
        font-size: 0.9em;
        color: #4ade80;
    }
    </style>
</head>
<body>
    <div class="container">
        <h1 style="margin-bottom:1.2em;">Book Recommendation System based on Genre</h1>
        <form method="get" style="display:flex;flex-direction:row;align-items:center;gap:1.2em;margin-bottom:2em;flex-wrap:nowrap;">
                <label style="margin-right:0.7em;">Genre:
                    <select name="genre" style="min-width:140px;">
                        <option value="">All</option>
                        {% for g in genres %}
                        <option value="{{g}}" {% if g==genre %}selected{% endif %}>{{g}}</option>
                        {% endfor %}
                    </select>
                </label>
                <label style="margin-right:0.7em;">Author:
                    <input type="text" name="author" value="{{author}}" style="min-width:120px;" placeholder="Author" />
                </label>
                <label style="margin-right:0.7em;">Search:
                    <input type="text" name="search" value="{{search}}" style="min-width:120px;" placeholder="Title or Author" />
                </label>
                <button type="submit" style="padding:0.5em 1.2em;background:#2ecc40;color:#fff;border:none;border-radius:4px;">Search</button>
        </form>
        <div class="main-row" style="display:flex;flex-direction:row;align-items:flex-start;gap:32px;">
            <div class="featured" style="flex:0 0 340px;max-width:340px;">
                <h2>Book of the Day</h2>
                {% if book_of_the_day %}
                <div class="card" style="max-width:300px;margin-bottom:0;">
                    <img src="{{book_of_the_day['ImageURL']}}" alt="Book Cover" />
                    <div class="title">{{book_of_the_day['Title']}}</div>
                    <div class="author">{{book_of_the_day['Author']}}</div>
                    <div class="genre">{{book_of_the_day['Genre']}}</div>
                </div>
                {% endif %}
            </div>
            <div style="flex:1;min-width:0;">
                <h2 style="margin-bottom:1.2em;">Results ({{total_results}} found)</h2>
                <div class="grid">
                    {% for row in results %}
                    <div class="card">
                        <img src="{{row['ImageURL']}}" alt="Book Cover" />
                        <div class="title">{{row['Title']}}</div>
                        <div class="author">{{row['Author']}}</div>
                        <div class="genre">{{row['Genre']}}</div>
                        <form method="post" action="/favorite">
                            <input type="hidden" name="isbn" value="{{row['ISBN']}}" />
                            <input type="hidden" name="genre" value="{{genre}}" />
                            <input type="hidden" name="author" value="{{author}}" />
                            <input type="hidden" name="search" value="{{search}}" />
                            <input type="hidden" name="sort" value="{{sort_by}}" />
                            <input type="hidden" name="page" value="{{page}}" />
                            <button type="submit">Add to Favorites</button>
                        </form>
                        <button class="accordion-toggle" onclick="toggleAccordion(this)" style="background:none;border:none;color:#aaa;font-size:1.2em;cursor:pointer;margin-top:0.5em;">&#9660; Details</button>
                        <div class="accordion-content" style="display:none;margin-top:0.5em;">
                            <div class="summary" style="font-size:0.95em;color:#e5e5e5;background:#222;padding:0.5em;border-radius:6px;">
                                <strong>Summary:</strong><br>
                                {% if row['Summary'] %}{{row['Summary']}}{% else %}<span style="color:#888;">Summary not available.</span>{% endif %}
                            </div>
                            <div style="margin-top:0.5em;font-size:0.95em;">
                                <strong>Ratings:</strong><br>
                                {% if row['AverageRating'] %}
                                    <span style="color:#ffd700;">&#9733; {{row['AverageRating']}} / 5</span>
                                    {% if row['RatingsCount'] %}
                                    <span style="color:#aaa;">({{row['RatingsCount']}} ratings)</span>
                                    {% endif %}
                                {% else %}
                                    <span style="color:#888;">No ratings yet.</span>
                                {% endif %}
                            </div>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% if total_pages > 1 %}
                <div class="pagination">
                    {% if page > 1 %}
                        <a class="page-btn" href="?{{query_string}}&page={{page-1}}">Prev</a>
                    {% endif %}
                    {% set start_page = max(1, page-4) %}
                    {% set end_page = min(total_pages, page+4) %}
                    {% if start_page > 1 %}
                        <a class="page-btn" href="?{{query_string}}&page=1">1</a>
                        {% if start_page > 2 %}
                            <span class="page-ellipsis">...</span>
                        {% endif %}
                    {% endif %}
                    {% for p in range(start_page, end_page+1) %}
                        {% if p == page %}
                            <span class="page-btn active">{{p}}</span>
                        {% else %}
                            <a class="page-btn" href="?{{query_string}}&page={{p}}">{{p}}</a>
                        {% endif %}
                    {% endfor %}
                    {% if end_page < total_pages %}
                        {% if end_page < total_pages-1 %}
                            <span class="page-ellipsis">...</span>
                        {% endif %}
                        <a class="page-btn" href="?{{query_string}}&page={{total_pages}}">{{total_pages}}</a>
                    {% endif %}
                    {% if page < total_pages %}
                        <a class="page-btn" href="?{{query_string}}&page={{page+1}}">Next</a>
                    {% endif %}
                </div>
                {% endif %}
            </div>
            <div class="favorites-section" style="flex:0 0 340px;max-width:340px;">
                <h2>Your Favorites</h2>
                {% if favorites_list %}
                <div class="favorites-list">
                    {% for fav in favorites_list %}
                    <div class="favorite-card" style="position:relative;">
                        <img src="{{fav['ImageURL']}}" alt="Book Cover" />
                        <div>
                            <div class="title">{{fav['Title']}}</div>
                            <div class="author">{{fav['Author']}}</div>
                            <div class="genre">{{fav['Genre']}}</div>
                                <button class="accordion-toggle" onclick="toggleAccordion(this)" style="background:none;border:none;color:#aaa;font-size:1.2em;cursor:pointer;margin-top:0.5em;">&#9660; Details</button>
                                <div class="accordion-content" style="display:none;margin-top:0.5em;">
                                    <div class="summary" style="font-size:0.95em;color:#e5e5e5;background:#222;padding:0.5em;border-radius:6px;">
                                        <strong>Summary:</strong><br>
                                        {% if fav['Summary'] %}{{fav['Summary']}}{% else %}<span style="color:#888;">Summary not available.</span>{% endif %}
                                    </div>
                                    <div style="margin-top:0.5em;font-size:0.95em;">
                                        <strong>Ratings:</strong><br>
                                        {% if fav['AverageRating'] %}
                                            <span style="color:#ffd700;">&#9733; {{fav['AverageRating']}} / 5</span>
                                            {% if fav['RatingsCount'] %}
                                            <span style="color:#aaa;">({{fav['RatingsCount']}} ratings)</span>
                                            {% endif %}
                                        {% else %}
                                            <span style="color:#888;">No ratings yet.</span>
                                        {% endif %}
                                    </div>
                                </div>
                        </div>
                        <form method="post" action="/unfavorite" style="position:absolute;top:8px;right:8px;">
                            <input type="hidden" name="isbn" value="{{fav['ISBN']}}" />
                            <input type="hidden" name="genre" value="{{genre}}" />
                            <input type="hidden" name="author" value="{{author}}" />
                            <input type="hidden" name="search" value="{{search}}" />
                            <input type="hidden" name="sort" value="{{sort_by}}" />
                            <input type="hidden" name="page" value="{{page}}" />
                            <button type="submit" style="background:none;border:none;color:#aaa;font-size:1.2em;cursor:pointer;" title="Remove from Favorites">&#10006;</button>
                        </form>
                    </div>
                    {% endfor %}
                </div>
                {% else %}
                <div style="color:#aaa;">No favorites yet.</div>
                {% endif %}
            </div>
        </div>
    </div>
    <div class="footer">
        Ashwin Rajakannan © 2011 - 2025 &nbsp; - &nbsp; Browse Books
    </div>
    <script>
    function toggleAccordion(btn) {
        var content = btn.nextElementSibling;
        if (content.style.display === "none" || content.style.display === "") {
            content.style.display = "block";
            btn.innerHTML = "&#9650; Hide";
        } else {
            content.style.display = "none";
            btn.innerHTML = "&#9660; Details";
        }
    }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    genre = request.args.get('genre', '')
    author = request.args.get('author', '').strip()
    search = request.args.get('search', '').strip()
    sort_by = request.args.get('sort', '')
    try:
        page = int(request.args.get('page', '1'))
        if page < 1:
            page = 1
    except ValueError:
        page = 1

    filtered = df.copy()
    # If no filters, show a random mix
    if not genre and not author and not search and not sort_by:
        filtered = filtered.sample(frac=1).reset_index(drop=True)
    else:
        if genre:
            filtered = filtered[filtered['Genre'].str.contains(genre, case=False, na=False)]
        if author:
            filtered = filtered[filtered['Author'].str.contains(author, case=False, na=False)]
        if search:
            filtered = filtered[
                filtered['Title'].str.contains(search, case=False, na=False) |
                filtered['Author'].str.contains(search, case=False, na=False)
            ]
        if sort_by == 'title':
            filtered = filtered.sort_values('Title')
        elif sort_by == 'author':
            filtered = filtered.sort_values('Author')

    total_results = len(filtered)
    per_page = 10
    total_pages = max(1, (total_results + per_page - 1) // per_page)
    start = (page - 1) * per_page
    end = start + per_page
    books = filtered.iloc[start:end]
    results = []
    # For instant load, only use cached enrichment; trigger background fetch if missing
    import threading
    def background_enrich(isbn, title, author):
        # This will fetch and cache enrichment in the background
        fetch_book_summary(isbn=isbn, title=title, author=author)

    for _, row in books.iterrows():
        isbn = row.get('ISBN', '')
        title = row.get('Title', '')
        author_ = row.get('Author', '')
        cache_key = f'isbn:{isbn}' if isbn else f'title:{title}|author:{author_}'
        enrichment = get_enrichment_from_db(cache_key)
        if enrichment is None:
            # Show placeholders, trigger background enrichment
            enrichment = {'description': None, 'image_url': None, 'average_rating': None, 'ratings_count': None}
            threading.Thread(target=background_enrich, args=(isbn, title, author_)).start()
        image_url = row.get('ImageURL', '')
        if not image_url and enrichment['image_url']:
            image_url = enrichment['image_url']
        results.append({
            'ISBN': isbn,
            'ImageURL': image_url,
            'Title': title,
            'Author': author_,
            'Genre': row.get('Genre', ''),
            'Summary': enrichment['description'],
            'AverageRating': enrichment.get('average_rating'),
            'RatingsCount': enrichment.get('ratings_count')
        })

    # Book of the Day (consistent for the day)
    book_of_the_day = get_book_of_the_day()

    # Similar books (by genre)
    similar_books = []
    if results:
        main_genre = results[0]['Genre']
        sim_df = df[df['Genre'].str.contains(main_genre, case=False, na=False)].sample(5)
        for _, row in sim_df.iterrows():
            similar_books.append({
                'ImageURL': row.get('ImageURL', ''),
                'Title': row.get('Title', ''),
                'Author': row.get('Author', ''),
                'Genre': row.get('Genre', '')
            })

    # Favorites list for sidebar
    favorites_isbns = session.get('favorites', [])
    favorites_list = []
    if favorites_isbns:
        fav_df = df[df['ISBN'].isin(favorites_isbns)]
        for _, row in fav_df.iterrows():
            isbn = row.get('ISBN', '')
            title = row.get('Title', '')
            author_ = row.get('Author', '')
            cache_key = f'isbn:{isbn}' if isbn else f'title:{title}|author:{author_}'
            enrichment = get_enrichment_from_db(cache_key)
            if enrichment is None:
                enrichment = {'description': None, 'image_url': None, 'average_rating': None, 'ratings_count': None}
                threading.Thread(target=background_enrich, args=(isbn, title, author_)).start()
            image_url = row.get('ImageURL', '')
            if not image_url and enrichment['image_url']:
                image_url = enrichment['image_url']
            favorites_list.append({
                'ISBN': isbn,
                'ImageURL': image_url,
                'Title': title,
                'Author': author_,
                'Genre': row.get('Genre', ''),
                'Summary': enrichment['description'],
                'AverageRating': enrichment.get('average_rating'),
                'RatingsCount': enrichment.get('ratings_count')
            })

    # Build query string for pagination (excluding page)
    query_string = f"genre={genre}&author={author}&search={search}&sort={sort_by}"

    return render_template_string(
        HTML_TEMPLATE,
        genres=GENRES,
        genre=genre,
        author=author,
        search=search,
        sort_by=sort_by,
        results=results,
        total_results=total_results,
        total_pages=total_pages,
        page=page,
        query_string=query_string,
        max=max,
        min=min,
        book_of_the_day=book_of_the_day,
        similar_books=similar_books,
        favorites_list=favorites_list
    )

@app.route('/favorite', methods=['POST'])
def favorite():
    isbn = request.form.get('isbn')
    genre = request.form.get('genre', '')
    author = request.form.get('author', '')
    search = request.form.get('search', '')
    sort = request.form.get('sort', '')
    page = request.form.get('page', '1')
    if not isbn:
        return redirect(url_for('home', genre=genre, author=author, search=search, sort=sort, page=page))
    favorites = session.get('favorites', set())
    # Use set for uniqueness
    if isinstance(favorites, list):
        favorites = set(favorites)
    favorites.add(isbn)
    session['favorites'] = list(favorites)
    return redirect(url_for('home', genre=genre, author=author, search=search, sort=sort, page=page))

def get_book_of_the_day():
    # Use a daily seed for consistent book of the day
    today = datetime.date.today().isoformat()
    seed = sum(ord(c) for c in today)
    book = df.sample(1, random_state=seed).iloc[0].to_dict()
    return book

@app.route('/unfavorite', methods=['POST'])
def unfavorite():
    isbn = request.form.get('isbn')
    genre = request.form.get('genre', '')
    author = request.form.get('author', '')
    search = request.form.get('search', '')
    sort = request.form.get('sort', '')
    page = request.form.get('page', '1')
    favorites = session.get('favorites', set())
    if isinstance(favorites, list):
        favorites = set(favorites)
    if isbn and isbn in favorites:
        favorites.remove(isbn)
    session['favorites'] = list(favorites)
    return redirect(url_for('home', genre=genre, author=author, search=search, sort=sort, page=page))

if __name__ == '__main__':
    app.run(debug=True)