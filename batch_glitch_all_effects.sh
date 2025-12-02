#!/bin/bash
# 全エフェクトタイプで動画をグリッチ化するスクリプト

INPUT_DIR="${1:-.}"  # 第1引数がなければカレントディレクトリ
OUTPUT_BASE="${2:-./glitched_all_effects}"  # 第2引数がなければ ./glitched_all_effects
INTENSITY="${3:-0.5}"  # 第3引数がなければ 0.5
NUM_VARIATIONS="${4:-2}"  # 第4引数がなければ 2

echo "=========================================="
echo "Video Glitch Art - All Effects Batch"
echo "=========================================="
echo "Input directory: $INPUT_DIR"
echo "Output base: $OUTPUT_BASE"
echo "Intensity: $INTENSITY"
echo "Variations per effect: $NUM_VARIATIONS"
echo "=========================================="

# 全エフェクトタイプ
effects=("random_bytes" "block_shuffle" "bit_flip" "repeat_echo" "data_loss")

for effect in "${effects[@]}"; do
    echo ""
    echo ">>> Processing with effect: $effect"
    output_dir="${OUTPUT_BASE}/${effect}"

    python3 video_glitcher.py \
        -b "$INPUT_DIR" \
        -d "$output_dir" \
        -e "$effect" \
        -i "$INTENSITY" \
        -n "$NUM_VARIATIONS"

    if [ $? -eq 0 ]; then
        echo "✓ $effect completed"
    else
        echo "✗ $effect failed"
    fi
done

echo ""
echo "=========================================="
echo "All effects processed!"
echo "Output saved to: $OUTPUT_BASE"
echo "=========================================="
