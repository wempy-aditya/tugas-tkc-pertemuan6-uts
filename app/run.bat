@echo off
echo ============================================================
echo      BATIK IMAGE RETRIEVAL SYSTEM - QUICK START
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [1/4] Creating virtual environment...
    python -m venv venv
    echo       Virtual environment created!
    echo.
) else (
    echo [1/4] Virtual environment already exists. Skipping...
    echo.
)

REM Activate virtual environment
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
echo       Virtual environment activated!
echo.

REM Install dependencies
echo [3/4] Installing dependencies...
pip install -r requirements.txt
echo       Dependencies installed!
echo.

REM Check if model files exist
echo [4/4] Checking for required files...
if not exist "models\mobilenetv2_feature_extractor.h5" (
    echo       WARNING: Model file not found!
    echo       Please copy from: ..\outputs\models\
    echo.
)

if not exist "index\hnsw_index.bin" (
    echo       WARNING: Index file not found!
    echo       Please copy from: ..\outputs\indices\
    echo.
)

if not exist "data\train_meta.csv" (
    echo       WARNING: Metadata file not found!
    echo       Please copy from: ..\outputs\
    echo.
)

echo.
echo ============================================================
echo Starting Flask application...
echo ============================================================
echo.

REM Run the app
python app.py

pause
