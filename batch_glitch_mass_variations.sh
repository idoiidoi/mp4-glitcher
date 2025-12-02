#!/bin/bash
# 大量のランダムバリエーションを生成するスクリプト

INPUT_FILE="$1"  # 入力ファイル
OUTPUT_DIR="${2:-./mass_variations}"  # 出力ディレクトリ
NUM_VARIATIONS="${3:-50}"  # バリエーション数（デフォルト: 50）

if [ -z "$INPUT_FILE" ]; then
    echo "Usage: $0 <input_video> [output_dir] [num_variations]"
    echo ""
    echo "Example: $0 input.mp4 ./variations 100"
    exit 1
fi

if [ ! -f "$INPUT_FILE" ]; then
    echo "Error: Input file not found: $INPUT_FILE"
    exit 1
fi

echo "=========================================="
echo "Video Glitch Art - Mass Variations"
echo "=========================================="
echo "Input file: $INPUT_FILE"
echo "Output directory: $OUTPUT_DIR"
echo "Number of variations: $NUM_VARIATIONS"
echo "=========================================="

# 出力ディレクトリを作成
mkdir -p "$OUTPUT_DIR"

# ファイル名を取得（拡張子なし）
filename=$(basename "$INPUT_FILE")
filename_noext="${filename%.*}"
extension="${filename##*.}"

# エフェクトリスト
effects=("random_bytes" "block_shuffle" "bit_flip" "repeat_echo" "data_loss")

for i in $(seq 1 $NUM_VARIATIONS); do
    echo ""
    echo ">>> Generating variation $i/$NUM_VARIATIONS"

    # ランダムなエフェクトを選択
    effect_idx=$((RANDOM % ${#effects[@]}))
    effect="${effects[$effect_idx]}"

    # ランダムな強度（0.2 - 0.8）
    intensity=$(echo "scale=2; 0.2 + ($RANDOM % 61) / 100" | bc -l)

    # 出力ファイル名
    output_file="${OUTPUT_DIR}/${filename_noext}_var_${i}_${effect}.${extension}"

    echo "  Effect: $effect, Intensity: $intensity"

    python3 video_glitcher.py \
        "$INPUT_FILE" \
        -o "$output_file" \
        -e "$effect" \
        -i "$intensity"

    if [ $? -eq 0 ]; then
        echo "  ✓ Variation $i completed"
    else
        echo "  ✗ Variation $i failed"
    fi
done

echo ""
echo "=========================================="
echo "Mass variation generation completed!"
echo "$NUM_VARIATIONS variations saved to: $OUTPUT_DIR"
echo "=========================================="
