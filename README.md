![simplescreenrecorder-2025-11-05_22 58 59-ezgif com-video-to-gif-converter](https://github.com/user-attachments/assets/6ed7b1fc-3315-402e-9792-18169e56c5dd)
# 📚 genre-based-book-recommender

A production-ready genre-based book recommendation system with instant enrichment, favorites, and a modern web UI. Built using Python, Flask, pandas, and SQLite.

---

## 🚀 Interactive Demo!

[Uploading simplescreenrecorder-2025-11-05_22.58.59-ezgif.com-video-to-gif-converter.gif…]()

> ![Demo GIF]

Try the live demo interface to explore book recommendations by genre, author, and search. Add favorites and view enrichment details instantly.

---

## 🎯 Problem Statement

In today's world of endless book choices, readers need smart systems to:
- Discover books by genre, author, or keyword
- Instantly view summaries, ratings, and cover images
- Save favorites for quick access
- Enjoy a fast, interactive experience

---

## 💡 Solution

This system provides:
- Genre, author, and keyword filtering
- Instant enrichment (summary, ratings, images) via Google Books API
- Persistent caching for fast loads
- Favorites sidebar
- Accordion UI for details
- Background enrichment fetching

---

## 🛠️ Tech Stack
- Python 3.8+
- Flask
- pandas
- SQLite
- requests
- HTML/CSS/JS (frontend)

---

## 📊 Results & Achievements
- Instant page loads for all users
- Enrichment details fetched and cached
- Interactive accordion UI
- Favorites management
- Scalable to large datasets

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
$ git clone https://github.com/ashwin-rajakannan/genre-based-book-recommender.git
$ cd genre-based-book-recommender

# Create virtual environment
$ python3 -m venv venv
$ source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
$ pip install -r requirements.txt
```

### Usage

```bash
# Run the Flask app
$ python3 app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

---

## 📁 Project Structure
```
genre-based-book-recommender/
│
├── src/                  # Backend code (Flask, enrichment, etc.)
├── demo/                 # Frontend demo & screenshots
├── data/                 # Datasets (book32-listing.csv)
├── notebooks/            # Jupyter notebooks (optional)
├── tests/                # Unit tests
├── requirements.txt      # Python dependencies
├── SETUP_GUIDE.md        # Step-by-step setup guide
├── LICENSE
├── README.md
└── app.py                # Main Flask app
```

---

## 📖 Documentation
- Enrichment via Google Books API
- Persistent SQLite caching
- Favorites management
- UI/UX with accordion details
- Background enrichment fetching

---

## 🧪 Testing

```bash
pytest tests/
```

---

## 🔬 Notebooks
Explore Jupyter notebooks in the `notebooks/` directory for data exploration and demos.

---

## 🎓 Learning Resources
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Google Books API](https://developers.google.com/books/)
- [pandas Documentation](https://pandas.pydata.org/)

---

## 🤝 Contributing
Contributions are welcome! Please submit a Pull Request.

---

## 📝 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author
Ashwin Rajakannan
- Medium: [@aswinraja98](https://medium.com/@aswinraja98)
- LinkedIn: [Ashwin Rajakannan](https://www.linkedin.com/in/ashwin-rajakannan)
- Email: [aswinraja98@gmail.com](mailto:aswinraja98@gmail.com)

---

## 🙏 Acknowledgments
- Hugging Face for Transformers
- Google Books API
- The open-source Python community

⭐ Star this repo if you find it helpful!
