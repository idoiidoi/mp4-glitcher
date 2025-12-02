#!/bin/bash
# Reencode premiere sample glitches

for file in glitched/premiere*.mp4; do
  filename=$(basename "$file")
  echo "Processing: $filename"
  ffmpeg -err_detect ignore_err -i "$file" \
    -c:v libx264 -crf 23 -preset medium \
    -c:a aac -b:a 128k \
    -movflags +faststart \
    -y "premiere_reencoded/${filename%.mp4}_reencoded.mp4" 2>&1 | tail -5
  echo ""
done

echo "All premiere samples reencoded!"
ls -lh premiere_reencoded/
