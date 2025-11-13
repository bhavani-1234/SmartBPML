# SmartBPML Tool - AI Powered

An intelligent Excel file consolidation tool that uses OpenAI to analyze and segregate data based on custom conditions.

## Features

- **Multiple File Upload**: Upload multiple Excel files (.xlsx, .xls)
- **Automatic Consolidation**: Combines all data into a single dataset
- **AI-Powered Analysis**: Uses OpenAI to analyze data and suggest segregation strategies
- **Custom Segregation**: Apply custom conditions to segregate data into different sheets/columns
- **Interactive UI**: Modern, responsive interface with Tailwind CSS and hover effects
- **Excel Download**: Export processed data as an Excel file

## Tech Stack

### Backend
- **FastAPI**: High-performance Python web framework
- **Pandas**: Data manipulation and analysis
- **OpenAI API**: AI-powered data analysis
- **openpyxl**: Excel file processing

### Frontend
- **HTML5**: Structure
- **Tailwind CSS**: Styling with interactive hover effects
- **Vanilla JavaScript**: Client-side logic

## Setup Instructions

### Prerequisites
- Python 3.8+
- OpenAI API Key

### Backend Setup

1. Navigate to the backend directory:
```bash
cd SmartBPML-Tool/backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
- **macOS/Linux**:
  ```bash
  source venv/bin/activate
  ```
- **Windows**:
  ```bash
  venv\Scripts\activate
  ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create a `.env` file:
```bash
cp .env.example .env
```

6. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=your_actual_api_key_here
```

7. Run the FastAPI server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd SmartBPML-Tool/frontend
```

2. Open `index.html` in a web browser, or serve it using a simple HTTP server:
```bash
# Using Python
python -m http.server 3000

# Using Node.js (if you have it installed)
npx serve
```

3. Open your browser and go to `http://localhost:3000` (or the port shown)

## Usage

### Step 1: Upload Files
- Drag and drop Excel files onto the upload zone, or click "Browse Files"
- Multiple files can be selected at once
- Supported formats: .xlsx, .xls

### Step 2: View Statistics
- After upload, view consolidated data statistics
- See total rows, columns, and file details

### Step 3: Define Segregation Conditions
- Enter natural language conditions (e.g., "Separate by region and status")
- Click "Analyze with AI" to get AI-powered suggestions
- Or click "Process & Download" to consolidate without AI analysis

### Step 4: Download
- Click "Process & Download" to generate the output Excel file
- File will download automatically with segregated data

## API Endpoints

### `POST /api/upload`
Upload multiple Excel files for processing
- **Input**: Multiple file upload (multipart/form-data)
- **Output**: File statistics and metadata

### `POST /api/analyze`
Analyze data using OpenAI
- **Input**: Optional segregation conditions
- **Output**: AI analysis and suggestions

### `POST /api/process`
Process data and create output Excel file
- **Input**: Segregation rules (JSON)
- **Output**: Download URL for processed file

### `GET /api/download/{filename}`
Download processed Excel file
- **Input**: Filename
- **Output**: Excel file

### `GET /api/columns`
Get all columns from consolidated data
- **Output**: List of column names

### `POST /api/suggest-mapping`
Get AI-suggested column mapping
- **Output**: Intelligent column mapping suggestions

## Project Structure

```
SmartBPML-Tool/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── services/
│   │   ├── excel_processor.py  # Excel processing logic
│   │   └── openai_service.py   # OpenAI integration
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   └── .gitignore
├── frontend/
│   └── index.html             # Interactive UI
├── uploads/                   # Temporary file storage
└── README.md
```

## OpenAI Integration

The application uses OpenAI's GPT-4 model to:
1. **Analyze Data Structure**: Understand column types and patterns
2. **Suggest Segregation**: Recommend ways to organize data
3. **Column Mapping**: Identify similar columns across files
4. **Data Validation**: Detect quality issues

## Customization

### Adding Custom Segregation Rules

You can modify the segregation logic in `backend/services/excel_processor.py`:

```python
def apply_segregation_rules(self, rules: Dict):
    # Add your custom logic here
    pass
```

### Modifying AI Prompts

Edit prompts in `backend/services/openai_service.py` to customize AI behavior:

```python
def analyze_data_for_segregation(self, sample_data: dict, user_conditions: str):
    prompt = f"""
    Your custom prompt here...
    """
```

## Troubleshooting

### API Connection Error
- Ensure the backend server is running on port 8000
- Check CORS settings in `main.py`

### OpenAI API Error
- Verify your API key in `.env`
- Check your OpenAI account has available credits
- Ensure you have access to GPT-4 model

### File Upload Issues
- Check file permissions in the `uploads/` directory
- Ensure files are valid Excel format (.xlsx, .xls)
- Verify file size limits (default is 10MB per file)

## Future Enhancements

- [ ] Support for CSV files
- [ ] Advanced filtering and sorting
- [ ] Data visualization dashboard
- [ ] Scheduled/batch processing
- [ ] User authentication
- [ ] Database storage for processed files
- [ ] Real-time collaboration

## License

MIT License

## Support

For issues or questions, please open an issue on the GitHub repository.
