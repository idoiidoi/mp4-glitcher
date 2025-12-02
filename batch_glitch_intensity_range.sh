#!/bin/bash
# 強度を変えながら動画をグリッチ化するスクリプト

INPUT_DIR="${1:-.}"  # 第1引数がなければカレントディレクトリ
OUTPUT_DIR="${2:-./glitched_intensity_range}"  # 第2引数がなければ ./glitched_intensity_range
EFFECT="${3:-random_bytes}"  # 第3引数がなければ random_bytes
START_INTENSITY="${4:-0.1}"  # 開始強度
END_INTENSITY="${5:-1.0}"  # 終了強度
STEP="${6:-0.1}"  # ステップ

echo "=========================================="
echo "Video Glitch Art - Intensity Range Batch"
echo "=========================================="
echo "Input directory: $INPUT_DIR"
echo "Output directory: $OUTPUT_DIR"
echo "Effect: $EFFECT"
echo "Intensity range: $START_INTENSITY to $END_INTENSITY (step: $STEP)"
echo "=========================================="

# 出力ディレクトリを作成
mkdir -p "$OUTPUT_DIR"

# bc を使って浮動小数点演算
current=$START_INTENSITY
counter=1

while (( $(echo "$current <= $END_INTENSITY" | bc -l) )); do
    echo ""
    echo ">>> Processing with intensity: $current (iteration $counter)"

    # サブディレクトリ名に強度を含める
    intensity_formatted=$(printf "%.2f" $current)
    output_subdir="${OUTPUT_DIR}/intensity_${intensity_formatted}"

    python3 video_glitcher.py \
        -b "$INPUT_DIR" \
        -d "$output_subdir" \
        -e "$EFFECT" \
        -i "$current" \
        -n 1

    if [ $? -eq 0 ]; then
        echo "✓ Intensity $current completed"
    else
        echo "✗ Intensity $current failed"
    fi

    # 次の強度
    current=$(echo "$current + $STEP" | bc -l)
    counter=$((counter + 1))
done

echo ""
echo "=========================================="
echo "Intensity range processing completed!"
echo "Output saved to: $OUTPUT_DIR"
echo "=========================================="
