#!/bin/bash
# グリッチ動画をFFmpegで再エンコードしてQuick Time互換にする

INPUT_DIR="${1:-./glitched}"
OUTPUT_DIR="${2:-./glitched_reencoded}"
QUALITY="${3:-23}"  # CRF値（18-28推奨、低いほど高品質）

echo "=========================================="
echo "FFmpeg Re-encoding for Quick Time"
echo "=========================================="
echo "Input directory: $INPUT_DIR"
echo "Output directory: $OUTPUT_DIR"
echo "Quality (CRF): $QUALITY"
echo "=========================================="

# 出力ディレクトリを作成
mkdir -p "$OUTPUT_DIR"

# MP4ファイルを検索
count=0
total=$(find "$INPUT_DIR" -maxdepth 1 -name "*.mp4" | wc -l | tr -d ' ')

if [ "$total" -eq 0 ]; then
    echo "No MP4 files found in $INPUT_DIR"
    exit 1
fi

echo "Found $total video file(s)"
echo ""

for input_file in "$INPUT_DIR"/*.mp4; do
    # ファイルが存在するか確認
    if [ ! -f "$input_file" ]; then
        continue
    fi

    count=$((count + 1))
    filename=$(basename "$input_file")
    filename_noext="${filename%.*}"
    output_file="${OUTPUT_DIR}/${filename_noext}_reencoded.mp4"

    echo "[$count/$total] Processing: $filename"
    echo "  Input:  $input_file"
    echo "  Output: $output_file"

    # FFmpegで再エンコード
    # -err_detect ignore_err: エラーを無視して続行
    # -c:v libx264: H.264コーデック（Quick Time互換）
    # -crf $QUALITY: 品質設定
    # -preset slow: エンコード速度（slow=高品質）
    # -c:a aac: AACオーディオ（Quick Time互換）
    # -movflags +faststart: ストリーミング最適化

    ffmpeg -err_detect ignore_err -i "$input_file" \
        -c:v libx264 -crf "$QUALITY" -preset medium \
        -c:a aac -b:a 128k \
        -movflags +faststart \
        -y \
        "$output_file" 2>&1 | grep -E "(Duration|frame=|error|Invalid)" | tail -5

    if [ $? -eq 0 ] && [ -f "$output_file" ]; then
        original_size=$(stat -f%z "$input_file" 2>/dev/null || stat -c%s "$input_file" 2>/dev/null)
        new_size=$(stat -f%z "$output_file" 2>/dev/null || stat -c%s "$output_file" 2>/dev/null)

        original_mb=$(echo "scale=1; $original_size / 1048576" | bc)
        new_mb=$(echo "scale=1; $new_size / 1048576" | bc)

        echo "  ✓ Success! ${original_mb}MB → ${new_mb}MB"
    else
        echo "  ✗ Failed"
    fi

    echo ""
done

echo "=========================================="
echo "Re-encoding completed!"
echo "Output files saved to: $OUTPUT_DIR"
echo "=========================================="
echo ""
echo "Tips:"
echo "  - Lower CRF = Higher quality (try: 18-23)"
echo "  - Higher CRF = Smaller file size (try: 24-28)"
echo "  - Default CRF is 23 (good balance)"
echo ""
echo "Usage: $0 [input_dir] [output_dir] [crf_quality]"
echo "Example: $0 ./glitched ./reencoded 20"
