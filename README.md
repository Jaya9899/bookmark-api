## Smart Bookmark API

A FastAPI-based bookmark management system with full-text search, automatic metadata extraction, and tag suggestions.

## Features

- **CRUD Operations** - Create, read, update, delete bookmarks
- **Full-Text Search** - PostgreSQL `TSVECTOR` + GIN indexing for fast bookmark search
- **Auto Metadata** - Scrapes titles, descriptions, and favicons from URLs
- **Smart Tags** - Automatic tagging using KeyBERT NLP model or manual tagging with suggestions
- **Tag Filtering** - Filter bookmarks by tags
## Tech Stack

- **Backend**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Full-Text Search**: PostgreSQL `TSVECTOR`
- **NLP**: KeyBERT
- **Web Scraping**: BeautifulSoup + httpx
- **Validation**: Pydantic