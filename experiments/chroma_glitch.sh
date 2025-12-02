#!/bin/bash
# YUV Chroma-only Glitch - 輪郭を保持して色だけをグリッチ

INPUT="$1"
OUTPUT="$2"
INTENSITY="${3:-0.5}"
METHOD="${4:-random_bytes}"

if [ -z "$INPUT" ] || [ -z "$OUTPUT" ]; then
    echo "Usage: $0 <input.mp4> <output.mp4> [intensity] [method]"
    echo ""
    echo "Arguments:"
    echo "  intensity: 0.0-1.0 (デフォルト: 0.5)"
    echo "  method: random_bytes or bit_flip (デフォルト: random_bytes)"
    echo ""
    echo "Examples:"
    echo "  $0 input.mp4 output.mp4 0.5 random_bytes"
    echo "  $0 input.mp4 output.mp4 1.0 bit_flip"
    exit 1
fi

echo "=== YUV Chroma Glitch ==="
echo "Input: $INPUT"
echo "Output: $OUTPUT"
echo "Intensity: $INTENSITY"
echo "Method: $METHOD"
echo ""

python3 yuv_chroma_glitch.py "$INPUT" -o "$OUTPUT" -i "$INTENSITY" -m "$METHOD"

if [ $? -eq 0 ]; then
    echo ""
    echo "=== Complete! ==="
    ls -lh "$OUTPUT"
fi
