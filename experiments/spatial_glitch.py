#!/usr/bin/env python3
"""
Spatial-only Video Glitch
時間方向を保持して、空間方向（画像内容）のみをグリッチさせる
"""

import os
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path
import random
import argparse


def glitch_image_data(image_path, intensity=0.5, method='random_bytes'):
    """
    画像ファイルをグリッチさせる（ヘッダーは保護）
    """
    with open(image_path, 'rb') as f:
        data = bytearray(f.read())

    # 画像ヘッダーとフッターを保護
    # JPEGの場合、最初の数百バイトがヘッダー、最後の数バイトがフッター
    header_size = min(2048, len(data) // 5)  # 2KBまたはファイルの20%
    footer_size = 100  # 最後の100バイトも保護

    if len(data) <= header_size + footer_size:
        return

    # グリッチ可能な範囲
    glitch_start = header_size
    glitch_end = len(data) - footer_size

    if method == 'random_bytes':
        # ランダムバイト置換
        corruption_rate = intensity * 0.01
        glitch_range = glitch_end - glitch_start
        num_corruptions = int(glitch_range * corruption_rate)

        for _ in range(num_corruptions):
            pos = random.randint(glitch_start, glitch_end - 1)
            data[pos] = random.randint(0, 255)

    elif method == 'bit_flip':
        # ビット反転
        flip_rate = intensity * 0.001
        glitch_range = glitch_end - glitch_start
        num_flips = int(glitch_range * 8 * flip_rate)

        for _ in range(num_flips):
            byte_pos = random.randint(glitch_start, glitch_end - 1)
            bit_pos = random.randint(0, 7)
            data[byte_pos] ^= (1 << bit_pos)

    # 書き戻し
    with open(image_path, 'wb') as f:
        f.write(data)


def spatial_glitch_video(input_video, output_video, intensity=0.5, method='random_bytes',
                         quality=23, frame_skip=1):
    """
    動画を空間方向のみグリッチさせる

    Args:
        input_video: 入力動画パス
        output_video: 出力動画パス
        intensity: グリッチ強度 (0.0-1.0)
        method: グリッチ手法 ('random_bytes' or 'bit_flip')
        quality: 出力品質 (CRF値、低いほど高品質)
        frame_skip: N フレームに1回グリッチを適用 (1=全フレーム)
    """

    # 一時ディレクトリ作成
    temp_dir = tempfile.mkdtemp(prefix='spatial_glitch_')
    frames_dir = os.path.join(temp_dir, 'frames')
    os.makedirs(frames_dir)

    try:
        print(f"Input: {input_video}")
        print(f"Output: {output_video}")
        print(f"Method: {method}, Intensity: {intensity}")
        print(f"Frame skip: {frame_skip} (every {frame_skip} frame(s) will be glitched)")
        print(f"Temp directory: {temp_dir}")
        print()

        # ステップ1: 動画をフレームに分解（JPEGで出力）
        print("Step 1: Extracting frames...")
        frame_pattern = os.path.join(frames_dir, 'frame_%06d.jpg')
        extract_cmd = [
            'ffmpeg', '-i', input_video,
            '-vsync', '0',  # フレームレートを保持
            '-q:v', '2',    # 高品質JPEG
            frame_pattern,
            '-y'
        ]
        subprocess.run(extract_cmd, check=True, capture_output=True)

        # フレーム数を確認
        frame_files = sorted(Path(frames_dir).glob('frame_*.jpg'))
        total_frames = len(frame_files)
        print(f"  Extracted {total_frames} frames")
        print()

        # ステップ2: 各フレームをグリッチ
        print("Step 2: Glitching frames...")
        glitched_count = 0
        for i, frame_path in enumerate(frame_files, 1):
            # frame_skipに応じてグリッチを適用
            if (i - 1) % frame_skip == 0:
                glitch_image_data(frame_path, intensity=intensity, method=method)
                glitched_count += 1

            if i % 100 == 0:
                print(f"  Progress: {i}/{total_frames} frames ({glitched_count} glitched)")

        print(f"  Glitched {glitched_count}/{total_frames} frames")
        print()

        # ステップ3: フレームを動画に再結合
        print("Step 3: Encoding video...")

        # 元動画のフレームレートを取得
        probe_cmd = [
            'ffprobe', '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=r_frame_rate',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            input_video
        ]
        result = subprocess.run(probe_cmd, capture_output=True, text=True)
        fps = result.stdout.strip()
        print(f"  Frame rate: {fps}")

        # 動画に結合
        encode_cmd = [
            'ffmpeg',
            '-framerate', fps,
            '-i', frame_pattern,
            '-i', input_video,  # 音声トラック用
            '-map', '0:v:0',    # グリッチされたビデオ
            '-map', '1:a:0?',   # 元の音声（存在すれば）
            '-c:v', 'libx264',
            '-crf', str(quality),
            '-preset', 'medium',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-movflags', '+faststart',
            '-y',
            output_video
        ]
        result = subprocess.run(encode_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print("  Encoding failed!")
            print(f"  Error: {result.stderr[-500:]}")  # 最後の500文字
            raise subprocess.CalledProcessError(result.returncode, encode_cmd)

        print(f"  Encoded successfully")
        print()

        # ファイルサイズ比較
        input_size = os.path.getsize(input_video)
        output_size = os.path.getsize(output_video)
        print(f"Input size:  {input_size:,} bytes ({input_size/1024/1024:.1f} MB)")
        print(f"Output size: {output_size:,} bytes ({output_size/1024/1024:.1f} MB)")
        print()
        print("Done!")

    finally:
        # 一時ディレクトリを削除
        print(f"Cleaning up temp directory...")
        shutil.rmtree(temp_dir)


def main():
    parser = argparse.ArgumentParser(
        description='Spatial-only Video Glitch - 時間方向を保持してグリッチ化',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('input', help='入力動画ファイル')
    parser.add_argument('-o', '--output', required=True, help='出力動画ファイル')
    parser.add_argument('-i', '--intensity', type=float, default=0.5,
                       help='グリッチ強度 0.0-1.0 (デフォルト: 0.5)')
    parser.add_argument('-m', '--method', choices=['random_bytes', 'bit_flip'],
                       default='random_bytes', help='グリッチ手法 (デフォルト: random_bytes)')
    parser.add_argument('-q', '--quality', type=int, default=23,
                       help='出力品質 CRF値 (デフォルト: 23, 18-28推奨)')
    parser.add_argument('-s', '--frame-skip', type=int, default=1,
                       help='Nフレームごとにグリッチ適用 (デフォルト: 1=全フレーム)')

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)

    spatial_glitch_video(
        args.input,
        args.output,
        intensity=args.intensity,
        method=args.method,
        quality=args.quality,
        frame_skip=args.frame_skip
    )


if __name__ == '__main__':
    main()
