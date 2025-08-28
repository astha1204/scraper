# Web Scraper with FastAPI Backend

A web scraping application with a FastAPI backend and HTML frontend that can crawl websites, extract data, and search through the scraped content.

## Features

- **Web Crawling**: Crawl websites with configurable depth and domain restrictions
- **Data Extraction**: Extract titles, headings, paragraphs, links, images, tables, and forms
- **Multiple Output Formats**: Save data as JSON, CSV, TXT, and PDF
- **Search Functionality**: Search through scraped content using keywords
- **RESTful API**: FastAPI backend with async job processing
- **Modern Frontend**: Clean HTML/CSS/JS interface
- **Real-time Status**: Monitor crawl job progress

## Project Structure

```
webscraping/
├── backend/
│   ├── api.py              # FastAPI application
│   ├── scraper.py          # Web scraping logic
│   ├── requirements.txt    # Python dependencies
│   └── main.py            # CLI interface (legacy)
├── frontend/
│   ├── index.html         # Main interface
│   ├── app.js            # Frontend JavaScript
│   └── styles.css        # Styling
├── scraped_data/         # Output directory (auto-generated)
├── .gitignore           # Git ignore rules
└── README.md           # This file
```

## Setup

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the FastAPI server:
   ```bash
   python api.py
   ```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Start a simple HTTP server:
   ```bash
   python -m http.server 5173
   ```

The frontend will be available at `http://localhost:5173`

## Usage

### API Endpoints

- `GET /health` - Check backend status
- `POST /crawl/start` - Start a new crawl job
- `GET /crawl/status/{job_id}` - Check crawl job status
- `POST /search` - Search through scraped data
- `GET /jobs` - List all crawl jobs

### Frontend Interface

1. **Health Check**: Verify the backend is running
2. **Start Crawl**: 
   - Enter seed URLs (comma-separated)
   - Set max depth (0-3)
   - Configure domain restrictions and delays
3. **Check Status**: Monitor crawl progress using job ID
4. **Search**: Search through completed crawl data

## Configuration

### Crawl Parameters

- **Seed URLs**: Starting points for crawling
- **Max Depth**: How deep to crawl (0 = single page, 1+ = follow links)
- **Same Domain**: Whether to stay within the same domain
- **Delay**: Time between requests (seconds)

### Output Formats

The scraper can save data in multiple formats:
- **JSON**: Full structured data
- **CSV**: Tabular format with key fields
- **TXT**: Human-readable text format
- **PDF**: Formatted report with all extracted data

## Development

### Adding New Features

1. **Backend**: Modify `backend/api.py` for new endpoints
2. **Scraping Logic**: Update `backend/scraper.py` for new data extraction
3. **Frontend**: Edit `frontend/app.js` for new UI interactions

### Testing

- Backend API: Visit `http://localhost:8000/docs` for interactive API documentation
- Frontend: Use browser developer tools to debug JavaScript

## Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure the backend is running and CORS is enabled
2. **Port Conflicts**: Change ports in the respective startup commands
3. **File Permissions**: Ensure write permissions for the `scraped_data` directory

### Logs

- Backend logs appear in the terminal where `api.py` is running
- Frontend errors can be viewed in browser developer tools

## License

This project is open source and available under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
