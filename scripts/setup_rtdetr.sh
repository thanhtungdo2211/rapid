#!/bin/bash
# Quick setup script for RT-DETR integration

echo "🚀 Setting up RT-DETR for RAPID..."
echo ""

# Activate virtual environment
source /home/mqs/disk2/tungdt/venv/bin/activate

# Install ultralytics
echo "📦 Installing ultralytics..."
pip install -q ultralytics

echo ""
echo "✅ Installation complete!"
echo ""
echo "📚 Next steps:"
echo "   1. Load RT-DETR model:"
echo "      python scripts/load_rtdetr.py"
echo ""
echo "   2. Or integrate manually in your code:"
echo "      from ultralytics import RTDETR"
echo "      from rapid.core.models.rtdetr import RTDETRDetector"
echo "      from rapid.api.container import container"
echo ""
echo "      rtdetr_base = RTDETR('rtdetr-l.pt')"
echo "      detector = RTDETRDetector(rtdetr_base)"
echo "      container.initialize(model=detector)"
echo ""
echo "   3. Start API server:"
echo "      python -m rapid.api.main"
echo ""
echo "   4. Access Swagger UI:"
echo "      http://localhost:8000/docs"
echo ""
