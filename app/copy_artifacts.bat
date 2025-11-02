@echo off
echo ============================================================
echo   COPY ARTIFACTS FROM NOTEBOOK TO FLASK APP
echo ============================================================
echo.

set SOURCE_DIR=..\outputs
set DEST_DIR=.

echo Checking source directory: %SOURCE_DIR%
if not exist "%SOURCE_DIR%" (
    echo ERROR: Source directory not found!
    echo Please run the notebook first to generate outputs.
    pause
    exit /b 1
)

echo.
echo [1/3] Copying model file...
if exist "%SOURCE_DIR%\models\mobilenetv2_feature_extractor.h5" (
    xcopy "%SOURCE_DIR%\models\mobilenetv2_feature_extractor.h5" "%DEST_DIR%\models\" /Y /I
    echo       Model copied successfully!
) else (
    echo       WARNING: Model file not found!
)

echo.
echo [2/3] Copying HNSW index...
if exist "%SOURCE_DIR%\indices\hnsw_index.bin" (
    xcopy "%SOURCE_DIR%\indices\hnsw_index.bin" "%DEST_DIR%\index\" /Y /I
    echo       Index copied successfully!
) else (
    echo       WARNING: Index file not found!
)

echo.
echo [3/3] Copying metadata...
if exist "%SOURCE_DIR%\train_meta.csv" (
    xcopy "%SOURCE_DIR%\train_meta.csv" "%DEST_DIR%\data\" /Y /I
    echo       Metadata copied successfully!
) else (
    echo       WARNING: Metadata file not found!
)

echo.
echo ============================================================
echo COPY COMPLETE!
echo ============================================================
echo.
echo Files copied to:
echo   - models\mobilenetv2_feature_extractor.h5
echo   - index\hnsw_index.bin
echo   - data\train_meta.csv
echo.
echo You can now run the Flask app with: python app.py
echo Or use: run.bat
echo.

pause
