# Hacker News Search Tool

A command-line tool for searching Hacker News using the Algolia Search API. Search stories by topics, keywords, points (upvotes), comments, authors, and dates with both human-readable table output and machine-readable JSON.

## Features

- **Topic & Keyword Search**: Find stories by any topic or keyword
- **Points Filtering**: Filter by minimum/maximum upvotes
- **Comments Filtering**: Filter by comment count thresholds
- **Author Search**: Find stories by specific authors
- **Date Range Search**: Search within specific date ranges
- **Multiple Output Formats**: Clean table view or full JSON response
- **Sorting Options**: Sort by points or date
- **No API Key Required**: Uses public Hacker News Algolia API

## Quick Start

1. **Setup Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Search Stories**:
   ```bash
   # Search Python AI stories with >50 points
   ./venv/bin/python main.py --q "python AI" --min-points 50 --count 5 --table

   # Search startup stories with many comments
   ./venv/bin/python main.py --q "startup" --min-comments 100 --table

   # Get JSON output for parsing
   ./venv/bin/python main.py --q "machine learning" --json
   ```

## Usage

```bash
python main.py [OPTIONS]
```

### Search Options
- `--q QUERY`: Search query (keywords, topics, etc.)
- `--count N`: Number of results per page (default: 20)
- `--page N`: Page number (default: 0)
- `--tags TYPE`: Filter by content type (default: "story", also: "comment", "poll")

### Filtering Options
- `--min-points N`: Minimum points/upvotes required
- `--max-points N`: Maximum points/upvotes
- `--min-comments N`: Minimum number of comments
- `--max-comments N`: Maximum number of comments
- `--author USERNAME`: Filter by specific author
- `--since YYYY-MM-DD`: Show posts since date
- `--until YYYY-MM-DD`: Show posts until date

### Output Options
- `--table`: Display results in readable table format
- `--json`: Output full JSON response
- `--sort-by-points`: Sort by points (highest first)
- `--sort-by-date`: Sort by date (newest first)
- `--save PATH`: Save raw JSON response to file
- `--timeout SECONDS`: HTTP timeout (default: 15.0)

## Search Examples

### Topic & Keyword Searches
```bash
# Python and AI related stories
./venv/bin/python main.py --q "python AI" --table

# Machine learning posts
./venv/bin/python main.py --q "machine learning" --count 10 --table

# Startup stories
./venv/bin/python main.py --q "startup" --table

# Programming languages
./venv/bin/python main.py --q "rust OR golang OR python" --table
```

### Filter by Points (Upvotes)
```bash
# Popular stories with >500 points
./venv/bin/python main.py --min-points 500 --table

# Stories with 100-200 points about JavaScript
./venv/bin/python main.py --q "javascript" --min-points 100 --max-points 200 --table

# Highly upvoted AI discussions
./venv/bin/python main.py --q "artificial intelligence" --min-points 200 --sort-by-points --table
```

### Filter by Comments
```bash
# Stories with lots of discussion (>100 comments)
./venv/bin/python main.py --min-comments 100 --table

# Controversial topics (many comments, moderate points)
./venv/bin/python main.py --q "privacy" --min-comments 50 --max-points 200 --table

# Active discussions about startups
./venv/bin/python main.py --q "startup" --min-comments 50 --table
```

### Author-Specific Searches
```bash
# Posts by specific author
./venv/bin/python main.py --author "pg" --table

# Combine author with topic
./venv/bin/python main.py --q "startup" --author "sama" --table
```

### Date Range Searches
```bash
# Recent posts (last week)
./venv/bin/python main.py --since "2025-09-18" --table

# Posts from specific time period
./venv/bin/python main.py --q "AI" --since "2025-01-01" --until "2025-09-01" --table

# Popular posts from this year
./venv/bin/python main.py --since "2025-01-01" --min-points 200 --table
```

### Complex Queries
```bash
# Popular Python posts with active discussions
./venv/bin/python main.py --q "python" --min-points 100 --min-comments 50 --table

# Recent AI breakthrough stories
./venv/bin/python main.py --q "AI breakthrough OR ChatGPT OR GPT" --since "2025-01-01" --min-points 200 --table

# Startup acquisition stories with discussion
./venv/bin/python main.py --q "acquisition OR acquired" --min-points 50 --min-comments 30 --table
```

## Output Formats

### Table Format (`--table`)
```
Found 193 stories (showing 5)
Filters: Query: 'python AI' | Min points: 50
================================================================================
 1. How I Eat for Free in NYC Using Python, Automation, AI, and Instagram
    👤 dlgeek | ⭐ 227 | 💬 141 | 📅 2019-04-02
    https://medium.com/@chrisbuetti/how-i-eat-for-free-in-nyc-using-python-automation-artificial-intelligence-and-instagram-a5ed8a1e2a10

 2. Show HN: Quadratic – Open-Source Spreadsheet with Python, AI (WASM and WebGL)
    👤 davidkircos | ⭐ 224 | 💬 68 | 📅 2023-04-05
    https://www.quadratichq.com/
```

### JSON Format (`--json`)
Returns the full Algolia API response with detailed metadata:
- **Story Details**: title, url, author, points, num_comments
- **Timestamps**: created_at, updated_at, created_at_i (Unix timestamp)
- **Identifiers**: objectID, story_id
- **Metadata**: _tags, _highlightResult
- **Search Info**: nbHits, nbPages, processingTimeMS

## Popular Use Cases

### Finding Trending Topics
```bash
# See what's trending with high engagement
./venv/bin/python main.py --min-points 200 --min-comments 50 --sort-by-points --table
```

### Research & Learning
```bash
# Find educational content about specific technologies
./venv/bin/python main.py --q "tutorial OR guide OR learn" --min-points 50 --table

# Discover new tools and libraries
./venv/bin/python main.py --q "Show HN" --min-points 100 --table
```

### Market & Startup Research
```bash
# Track startup news and acquisitions
./venv/bin/python main.py --q "startup OR funding OR acquisition" --min-points 100 --table

# Monitor specific companies
./venv/bin/python main.py --q "Google OR Apple OR Microsoft" --min-comments 30 --table
```

### Technical Discussions
```bash
# Find in-depth technical discussions
./venv/bin/python main.py --q "programming OR software engineering" --min-comments 100 --table

# Track technology debates
./venv/bin/python main.py --q "vs OR comparison OR debate" --min-comments 50 --table
```

## API Details

- **Endpoint**: `https://hn.algolia.com/api/v1/search`
- **No Authentication**: Public API, no keys required
- **Rate Limits**: Generous limits for reasonable usage
- **Real-time**: Nearly real-time search of Hacker News content

### Search Syntax
The tool supports Algolia's search syntax:
- **AND/OR Logic**: `python OR javascript`
- **Phrases**: `"machine learning"`
- **Negation**: `python -django` (python but not django)
- **Wildcards**: `pythoni*` (pythonic, pythonista, etc.)

## Data Fields Available

Each story includes:
- `title`: Story headline
- `author`: Username who submitted
- `points`: Number of upvotes
- `num_comments`: Total comment count
- `created_at`: ISO timestamp when posted
- `url`: Original article URL (if external link)
- `objectID`/`story_id`: Unique Hacker News identifier

## Installation & Requirements

- Python 3.7+
- `requests` library (see requirements.txt)

```bash
git clone <repository>
cd hackernews_search
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Performance Tips

1. **Use Specific Queries**: More specific searches return faster and more relevant results
2. **Combine Filters**: Use points and comments filters together for quality content
3. **Pagination**: Use `--page` for browsing large result sets
4. **JSON for Processing**: Use `--json` when you need to process results programmatically

## Examples with JSON Processing

```bash
# Extract just titles and points
./venv/bin/python main.py --q "AI" --json | jq '.hits[] | {title, points}'

# Find average points for Python stories
./venv/bin/python main.py --q "python" --json | jq '[.hits[].points] | add/length'

# Get URLs for bookmarking
./venv/bin/python main.py --q "programming" --min-points 200 --json | jq -r '.hits[].url'
```

## Contributing

This tool follows the same patterns as other search tools in this workspace. When adding features:

1. Maintain compatibility with existing command-line arguments
2. Follow the existing output format patterns
3. Add appropriate error handling
4. Update this README with new examples