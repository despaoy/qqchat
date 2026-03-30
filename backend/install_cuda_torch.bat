@echo off
echo ========================================
echo 安装支持CUDA的PyTorch版本
echo ========================================
echo.

cd /d "%~dp0"
call venv\Scripts\activate

echo [1/3] 卸载当前的CPU版本PyTorch...
pip uninstall -y torch torchvision torchaudio

echo.
echo [2/3] 安装支持CUDA的PyTorch版本...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124

echo.
echo [3/3] 验证安装...
python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('GPU count:', torch.cuda.device_count() if torch.cuda.is_available() else 0)"

echo.
echo ========================================
echo 完成！
echo ========================================
pause
