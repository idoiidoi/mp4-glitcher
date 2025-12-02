#!/usr/bin/env python3
"""
YUV Luma Glitch
U/Vチャンネル（色）を保持して、Yチャンネル（輝度/輪郭）だけをグリッチ
"""

import os
import sys
import subprocess
import random
import argparse
from pathlib import Path


def get_video_info(video_path):
    """動画の情報を取得"""
    # 解像度取得
    cmd = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height',
        '-of', 'csv=p=0',
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    width, height = map(int, result.stdout.strip().split(','))

    # フレームレート取得
    cmd = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=r_frame_rate',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    fps = result.stdout.strip()

    # フレーム数取得
    cmd = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'v:0',
        '-count_frames',
        '-show_entries', 'stream=nb_read_frames',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    frame_count = int(result.stdout.strip())

    return width, height, fps, frame_count


def glitch_yuv_luma(yuv_data, width, height, intensity=0.5, method='random_bytes'):
    """
    YUV420PデータのY（輝度）チャンネルだけをグリッチ

    YUV420Pの構造:
    - Y: width * height bytes
    - U: (width/2) * (height/2) bytes
    - V: (width/2) * (height/2) bytes
    """
    y_size = width * height
    uv_size = (width // 2) * (height // 2)

    # Y, U, V の範囲を特定
    y_start = 0
    y_end = y_size
    u_start = y_end
    u_end = u_start + uv_size
    v_start = u_end
    v_end = v_start + uv_size

    data = bytearray(yuv_data)

    print(f"  Frame size: {len(data):,} bytes")
    print(f"  Y range: {y_start:,} - {y_end:,} ({y_size:,} bytes) - GLITCHING")
    print(f"  U range: {u_start:,} - {u_end:,} ({uv_size:,} bytes) - PROTECTED")
    print(f"  V range: {v_start:,} - {v_end:,} ({uv_size:,} bytes) - PROTECTED")

    # Yチャンネルだけをグリッチ
    if method == 'random_bytes':
        corruption_rate = intensity * 0.05  # 0-5%

        y_corruptions = int(y_size * corruption_rate)
        for _ in range(y_corruptions):
            pos = random.randint(y_start, y_end - 1)
            data[pos] = random.randint(0, 255)

        print(f"  Applied {y_corruptions:,} corruptions to Y channel ({corruption_rate*100:.1f}%)")

    elif method == 'bit_flip':
        flip_rate = intensity * 0.005  # 0-0.5%

        y_flips = int(y_size * 8 * flip_rate)
        for _ in range(y_flips):
            byte_pos = random.randint(y_start, y_end - 1)
            bit_pos = random.randint(0, 7)
            data[byte_pos] ^= (1 << bit_pos)

        print(f"  Applied {y_flips:,} bit flips to Y channel")

    elif method == 'block_swap':
        # ブロック単位でYをシャッフル
        block_size = max(64, int(256 * (1 - intensity)))  # intensity高いほど小ブロック
        num_swaps = int(intensity * y_size // block_size)

        for _ in range(num_swaps):
            if y_end - y_start > block_size * 2:
                pos1 = random.randint(y_start, y_end - block_size - 1)
                pos2 = random.randint(y_start, y_end - block_size - 1)
                block1 = data[pos1:pos1+block_size]
                block2 = data[pos2:pos2+block_size]
                data[pos1:pos1+block_size] = block2
                data[pos2:pos2+block_size] = block1

        print(f"  Swapped {num_swaps} blocks (size: {block_size} bytes) in Y channel")

    elif method == 'block_noise':
        # 大きなノイズブロックを挿入
        num_blocks = int(intensity * 30)  # 0-30ブロック
        block_size = int(y_size * 0.02)  # Yチャンネルの2%

        for _ in range(num_blocks):
            if y_end - y_start > block_size:
                pos = random.randint(y_start, y_end - block_size - 1)
                for i in range(block_size):
                    data[pos + i] = random.randint(0, 255)

        print(f"  Added {num_blocks} noise blocks ({block_size} bytes each) to Y channel")

    elif method == 'stripe_noise':
        # 水平/垂直ストライプノイズ
        num_stripes = int(intensity * 50)  # 0-50本

        for _ in range(num_stripes):
            if random.random() > 0.5:
                # 水平ストライプ
                y_pos = random.randint(0, height - 1)
                stripe_start = y_start + (y_pos * width)
                stripe_end = stripe_start + width
                for i in range(stripe_start, min(stripe_end, y_end)):
                    data[i] = random.randint(0, 255)
            else:
                # 垂直ストライプ
                x_pos = random.randint(0, width - 1)
                for y_pos in range(height):
                    pos = y_start + (y_pos * width) + x_pos
                    if pos < y_end:
                        data[pos] = random.randint(0, 255)

        print(f"  Added {num_stripes} stripe noises to Y channel")

    elif method == 'extreme_noise':
        # 非常に激しいノイズ
        corruption_rate = intensity * 0.3  # 0-30%!

        y_corruptions = int(y_size * corruption_rate)
        for _ in range(y_corruptions):
            pos = random.randint(y_start, y_end - 1)
            data[pos] = random.randint(0, 255)

        print(f"  EXTREME: Applied {y_corruptions:,} corruptions to Y channel ({corruption_rate*100:.1f}%)")

    return bytes(data)


def luma_glitch_video(input_video, output_video, intensity=0.5, method='random_bytes',
                       quality=23, frame_skip=1):
    """
    動画のY（輝度）だけをグリッチ

    Args:
        input_video: 入力動画
        output_video: 出力動画
        intensity: グリッチ強度 (0.0-1.0)
        method: 'random_bytes', 'bit_flip', 'block_swap', 'block_noise', 'stripe_noise', 'extreme_noise'
        quality: CRF値
        frame_skip: Nフレームごとにグリッチ（1=全フレーム）
    """
    import tempfile
    import shutil

    print(f"=== YUV Luma Glitch ===")
    print(f"Input: {input_video}")
    print(f"Output: {output_video}")
    print(f"Method: {method}, Intensity: {intensity}")
    print(f"Frame skip: {frame_skip}")
    print()

    # 動画情報取得
    print("Getting video info...")
    width, height, fps, total_frames = get_video_info(input_video)
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    print(f"  Total frames: {total_frames}")
    print()

    # 一時ディレクトリ
    temp_dir = tempfile.mkdtemp(prefix='yuv_luma_glitch_')
    raw_input = os.path.join(temp_dir, 'input.yuv')
    raw_output = os.path.join(temp_dir, 'output.yuv')

    try:
        # ステップ1: 動画をYUV rawに変換
        print("Step 1: Converting to YUV420P raw...")
        cmd = [
            'ffmpeg', '-i', input_video,
            '-f', 'rawvideo',
            '-pix_fmt', 'yuv420p',
            '-y', raw_input
        ]
        subprocess.run(cmd, check=True, capture_output=True)

        input_size = os.path.getsize(raw_input)
        print(f"  Raw YUV size: {input_size:,} bytes ({input_size/1024/1024:.1f} MB)")
        print()

        # ステップ2: フレームごとにグリッチ
        print("Step 2: Glitching luma channel...")

        frame_size = width * height * 3 // 2  # YUV420Pのフレームサイズ
        print(f"  Frame size: {frame_size:,} bytes")

        with open(raw_input, 'rb') as f_in, open(raw_output, 'wb') as f_out:
            frame_num = 0
            glitched_count = 0

            while True:
                yuv_data = f_in.read(frame_size)
                if not yuv_data or len(yuv_data) < frame_size:
                    break

                frame_num += 1

                # frame_skipに応じてグリッチを適用
                if (frame_num - 1) % frame_skip == 0:
                    if glitched_count == 0:
                        # 最初のフレームだけ詳細情報を表示
                        print(f"  Glitching frame {frame_num}...")
                        glitched_data = glitch_yuv_luma(yuv_data, width, height, intensity, method)
                    else:
                        glitched_data = glitch_yuv_luma(yuv_data, width, height, intensity, method)

                    f_out.write(glitched_data)
                    glitched_count += 1
                else:
                    f_out.write(yuv_data)

                if frame_num % 100 == 0:
                    print(f"  Progress: {frame_num}/{total_frames} frames ({glitched_count} glitched)")

        print(f"  Glitched {glitched_count}/{frame_num} frames")
        print()

        # ステップ3: YUV rawを動画に変換
        print("Step 3: Encoding to video...")
        cmd = [
            'ffmpeg',
            '-f', 'rawvideo',
            '-pix_fmt', 'yuv420p',
            '-s', f'{width}x{height}',
            '-r', fps,
            '-i', raw_output,
            '-i', input_video,  # 音声用
            '-map', '0:v:0',
            '-map', '1:a:0?',
            '-c:v', 'libx264',
            '-crf', str(quality),
            '-preset', 'medium',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-movflags', '+faststart',
            '-y', output_video
        ]
        subprocess.run(cmd, check=True, capture_output=True)

        output_size = os.path.getsize(output_video)
        print(f"  Output size: {output_size:,} bytes ({output_size/1024/1024:.1f} MB)")
        print()
        print("Done!")

    finally:
        # クリーンアップ
        print("Cleaning up...")
        shutil.rmtree(temp_dir)


def main():
    parser = argparse.ArgumentParser(
        description='YUV Luma Glitch - U/V保持、Yだけグリッチ',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('input', help='入力動画ファイル')
    parser.add_argument('-o', '--output', required=True, help='出力動画ファイル')
    parser.add_argument('-i', '--intensity', type=float, default=0.5,
                       help='グリッチ強度 0.0-1.0 (デフォルト: 0.5)')
    parser.add_argument('-m', '--method',
                       choices=['random_bytes', 'bit_flip', 'block_swap',
                               'block_noise', 'stripe_noise', 'extreme_noise'],
                       default='random_bytes',
                       help='グリッチ手法 (デフォルト: random_bytes)')
    parser.add_argument('-q', '--quality', type=int, default=23,
                       help='出力品質 CRF (デフォルト: 23)')
    parser.add_argument('-s', '--frame-skip', type=int, default=1,
                       help='Nフレームごとにグリッチ (デフォルト: 1=全フレーム)')

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)

    luma_glitch_video(
        args.input,
        args.output,
        intensity=args.intensity,
        method=args.method,
        quality=args.quality,
        frame_skip=args.frame_skip
    )


if __name__ == '__main__':
    main()
