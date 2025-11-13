from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import os
import shutil
from datetime import datetime
from services.excel_processor import ExcelProcessor
from services.openai_service import OpenAIService
import json

app = FastAPI(title="SmartBPML Tool API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
excel_processor = ExcelProcessor()
openai_service = OpenAIService()

# Create uploads directory if it doesn't exist
UPLOAD_DIR = "../uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.get("/")
async def root():
    return {
        "message": "SmartBPML Tool API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/upload",
            "analyze": "/api/analyze",
            "process": "/api/process",
            "download": "/api/download/{filename}"
        }
    }


@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Upload multiple Excel files for processing

    Returns:
        JSON with file metadata and basic statistics
    """
    try:
        if not files:
            raise HTTPException(status_code=400, detail="No files uploaded")

        # Save uploaded files
        file_paths = []
        for file in files:
            if not file.filename.endswith(('.xlsx', '.xls')):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type: {file.filename}. Only Excel files are allowed."
                )

            file_path = os.path.join(UPLOAD_DIR, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            file_paths.append(file_path)

        # Process files
        consolidated_df = excel_processor.read_excel_files(file_paths)

        # Get statistics
        stats = excel_processor.get_statistics()

        return JSONResponse(content={
            "success": True,
            "message": f"Successfully uploaded and processed {len(files)} files",
            "statistics": stats
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze")
async def analyze_data(conditions: str = Form(None)):
    """
    Analyze consolidated data using OpenAI

    Args:
        conditions: Optional user-provided segregation conditions

    Returns:
        JSON with AI-generated analysis and suggestions
    """
    try:
        # Get sample data
        sample_data = excel_processor.get_sample_data(num_rows=10)

        if not sample_data:
            raise HTTPException(status_code=400, detail="No data available. Please upload files first.")

        # Analyze with OpenAI
        analysis = openai_service.analyze_data_for_segregation(sample_data, conditions)

        return JSONResponse(content={
            "success": True,
            "analysis": analysis,
            "sample_data": sample_data
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/process")
async def process_data(
    segregation_rules: str = Form(None),
    column_groups: str = Form(None)
):
    """
    Process the consolidated data with segregation rules and create output Excel file

    Args:
        segregation_rules: JSON string containing segregation rules
        column_groups: JSON string containing column grouping definitions

    Returns:
        JSON with download link
    """
    try:
        # Generate output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"consolidated_output_{timestamp}.xlsx"
        output_path = os.path.join(UPLOAD_DIR, output_filename)

        # Parse inputs
        rules = json.loads(segregation_rules) if segregation_rules else None
        groups = json.loads(column_groups) if column_groups else None

        # Apply segregation if rules provided
        segregated_data = None
        if rules:
            segregated_data = excel_processor.apply_segregation_rules(rules)

        # Create output Excel file
        excel_processor.create_output_excel(
            output_path,
            segregated_data=segregated_data,
            column_groups=groups
        )

        return JSONResponse(content={
            "success": True,
            "message": "Data processed successfully",
            "download_url": f"/api/download/{output_filename}",
            "filename": output_filename
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{filename}")
async def download_file(filename: str):
    """
    Download the processed Excel file

    Args:
        filename: Name of the file to download

    Returns:
        Excel file
    """
    file_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.get("/api/columns")
async def get_columns():
    """
    Get all columns from consolidated data

    Returns:
        JSON with column list
    """
    try:
        columns = excel_processor.get_all_columns()
        return JSONResponse(content={
            "success": True,
            "columns": columns
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/suggest-mapping")
async def suggest_column_mapping():
    """
    Use OpenAI to suggest intelligent column mapping

    Returns:
        JSON with suggested column mapping
    """
    try:
        stats = excel_processor.get_statistics()

        if not stats or 'files' not in stats:
            raise HTTPException(status_code=400, detail="No data available. Please upload files first.")

        # Get all column names from different files
        columns_list = [file_info['columns'] for file_info in stats['files']]

        # Get AI suggestions
        mapping = openai_service.generate_column_mapping(columns_list)

        return JSONResponse(content={
            "success": True,
            "mapping": mapping
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
