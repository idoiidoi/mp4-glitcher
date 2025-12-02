#!/usr/bin/env python3
"""
YUV Chroma Glitch
Yチャンネル（輝度/輪郭）を保持して、U/Vチャンネル（色）だけをグリッチ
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


def glitch_yuv_chroma(yuv_data, width, height, intensity=0.5, method='random_bytes'):
    """
    YUV420Pデータのクロマ（U/V）チャンネルだけをグリッチ

    YUV420Pの構造:
    - Y: width * height bytes
    - U: (width/2) * (height/2) bytes
    - V: (width/2) * (height/2) bytes
    """
    y_size = width * height
    uv_size = (width // 2) * (height // 2)
    uv_width = width // 2
    uv_height = height // 2

    # Y, U, V の範囲を特定
    y_start = 0
    y_end = y_size
    u_start = y_end
    u_end = u_start + uv_size
    v_start = u_end
    v_end = v_start + uv_size

    data = bytearray(yuv_data)

    print(f"  Frame size: {len(data):,} bytes")
    print(f"  Y range: {y_start:,} - {y_end:,} ({y_size:,} bytes) - PROTECTED")
    print(f"  U range: {u_start:,} - {u_end:,} ({uv_size:,} bytes) - GLITCHING")
    print(f"  V range: {v_start:,} - {v_end:,} ({uv_size:,} bytes) - GLITCHING")

    # U/Vチャンネルだけをグリッチ
    if method == 'random_bytes':
        corruption_rate = intensity * 0.02  # 0-2%

        # Uチャンネルをグリッチ
        u_corruptions = int(uv_size * corruption_rate)
        for _ in range(u_corruptions):
            pos = random.randint(u_start, u_end - 1)
            data[pos] = random.randint(0, 255)

        # Vチャンネルをグリッチ
        v_corruptions = int(uv_size * corruption_rate)
        for _ in range(v_corruptions):
            pos = random.randint(v_start, v_end - 1)
            data[pos] = random.randint(0, 255)

        print(f"  Applied {u_corruptions:,} corruptions to U channel")
        print(f"  Applied {v_corruptions:,} corruptions to V channel")

    elif method == 'bit_flip':
        flip_rate = intensity * 0.002  # 0-0.2%

        # Uチャンネルをグリッチ
        u_flips = int(uv_size * 8 * flip_rate)
        for _ in range(u_flips):
            byte_pos = random.randint(u_start, u_end - 1)
            bit_pos = random.randint(0, 7)
            data[byte_pos] ^= (1 << bit_pos)

        # Vチャンネルをグリッチ
        v_flips = int(uv_size * 8 * flip_rate)
        for _ in range(v_flips):
            byte_pos = random.randint(v_start, v_end - 1)
            bit_pos = random.randint(0, 7)
            data[byte_pos] ^= (1 << bit_pos)

        print(f"  Applied {u_flips:,} bit flips to U channel")
        print(f"  Applied {v_flips:,} bit flips to V channel")

    elif method == 'block_swap':
        # ブロック単位でU/Vをシャッフル
        block_size = max(8, int(16 * (1 - intensity)))  # intensity高いほど小ブロック
        num_swaps = int(intensity * uv_size // block_size * 2)

        for _ in range(num_swaps):
            # U channel
            if u_end - u_start > block_size * 2:
                pos1 = random.randint(u_start, u_end - block_size - 1)
                pos2 = random.randint(u_start, u_end - block_size - 1)
                block1 = data[pos1:pos1+block_size]
                block2 = data[pos2:pos2+block_size]
                data[pos1:pos1+block_size] = block2
                data[pos2:pos2+block_size] = block1

            # V channel
            if v_end - v_start > block_size * 2:
                pos1 = random.randint(v_start, v_end - block_size - 1)
                pos2 = random.randint(v_start, v_end - block_size - 1)
                block1 = data[pos1:pos1+block_size]
                block2 = data[pos2:pos2+block_size]
                data[pos1:pos1+block_size] = block2
                data[pos2:pos2+block_size] = block1

        print(f"  Swapped {num_swaps} blocks (size: {block_size} bytes) in U/V channels")

    elif method == 'block_noise':
        # 大きなノイズブロックを挿入
        num_blocks = int(intensity * 20)  # 0-20ブロック
        block_size = int(uv_size * 0.05)  # 各チャンネルの5%

        for _ in range(num_blocks):
            # U channel
            if u_end - u_start > block_size:
                pos = random.randint(u_start, u_end - block_size - 1)
                for i in range(block_size):
                    data[pos + i] = random.randint(0, 255)

            # V channel
            if v_end - v_start > block_size:
                pos = random.randint(v_start, v_end - block_size - 1)
                for i in range(block_size):
                    data[pos + i] = random.randint(0, 255)

        print(f"  Added {num_blocks} noise blocks ({block_size} bytes each) to U/V channels")

    elif method == 'channel_swap':
        # UとVチャンネルを完全に入れ替え（一部または全部）
        swap_ratio = intensity  # 0.0-1.0
        swap_size = int(uv_size * swap_ratio)

        if swap_size > 0:
            # ランダムな開始位置から入れ替え
            start_offset = random.randint(0, uv_size - swap_size)

            u_section = data[u_start + start_offset:u_start + start_offset + swap_size]
            v_section = data[v_start + start_offset:v_start + start_offset + swap_size]

            data[u_start + start_offset:u_start + start_offset + swap_size] = v_section
            data[v_start + start_offset:v_start + start_offset + swap_size] = u_section

        print(f"  Swapped U/V channels: {swap_size:,} bytes ({swap_ratio*100:.1f}%)")

    elif method == 'extreme_noise':
        # 非常に激しいノイズ
        corruption_rate = intensity * 0.5  # 0-50%!

        u_corruptions = int(uv_size * corruption_rate)
        for _ in range(u_corruptions):
            pos = random.randint(u_start, u_end - 1)
            data[pos] = random.randint(0, 255)

        v_corruptions = int(uv_size * corruption_rate)
        for _ in range(v_corruptions):
            pos = random.randint(v_start, v_end - 1)
            data[pos] = random.randint(0, 255)

        print(f"  EXTREME: Applied {u_corruptions:,} corruptions to U channel ({corruption_rate*100:.1f}%)")
        print(f"  EXTREME: Applied {v_corruptions:,} corruptions to V channel ({corruption_rate*100:.1f}%)")

    return bytes(data)


def chroma_glitch_video(input_video, output_video, intensity=0.5, method='random_bytes',
                        quality=23, frame_skip=1):
    """
    動画のクロマ（色情報）だけをグリッチ

    Args:
        input_video: 入力動画
        output_video: 出力動画
        intensity: グリッチ強度 (0.0-1.0)
        method: 'random_bytes' or 'bit_flip'
        quality: CRF値
        frame_skip: Nフレームごとにグリッチ（1=全フレーム）
    """
    import tempfile
    import shutil

    print(f"=== YUV Chroma Glitch ===")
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
    temp_dir = tempfile.mkdtemp(prefix='yuv_glitch_')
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
        print("Step 2: Glitching chroma channels...")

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
                        glitched_data = glitch_yuv_chroma(yuv_data, width, height, intensity, method)
                    else:
                        glitched_data = glitch_yuv_chroma(yuv_data, width, height, intensity, method)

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
        description='YUV Chroma Glitch - Yチャンネル保持、U/Vだけグリッチ',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('input', help='入力動画ファイル')
    parser.add_argument('-o', '--output', required=True, help='出力動画ファイル')
    parser.add_argument('-i', '--intensity', type=float, default=0.5,
                       help='グリッチ強度 0.0-1.0 (デフォルト: 0.5)')
    parser.add_argument('-m', '--method',
                       choices=['random_bytes', 'bit_flip', 'block_swap',
                               'block_noise', 'channel_swap', 'extreme_noise'],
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

    chroma_glitch_video(
        args.input,
        args.output,
        intensity=args.intensity,
        method=args.method,
        quality=args.quality,
        frame_skip=args.frame_skip
    )


if __name__ == '__main__':
    main()
