import sqlite3

DB_PATH = 'enrichment_cache.db'

# Create table if not exists
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS enrichment (
    cache_key TEXT PRIMARY KEY,
    description TEXT,
    image_url TEXT,
    average_rating REAL,
    ratings_count INTEGER
)''')
conn.commit()
conn.close()

def get_enrichment_from_db(cache_key):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT description, image_url, average_rating, ratings_count FROM enrichment WHERE cache_key=?', (cache_key,))
    row = c.fetchone()
    conn.close()
    if row:
        return {
            'description': row[0],
            'image_url': row[1],
            'average_rating': row[2],
            'ratings_count': row[3]
        }
    return None

def save_enrichment_to_db(cache_key, enrichment):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('REPLACE INTO enrichment (cache_key, description, image_url, average_rating, ratings_count) VALUES (?, ?, ?, ?, ?)',
              (cache_key, enrichment.get('description'), enrichment.get('image_url'), enrichment.get('average_rating'), enrichment.get('ratings_count')))
    conn.commit()
    conn.close()
