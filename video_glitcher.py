#!/usr/bin/env python3
"""
Video Glitch Art Generator
動画ファイルをrawバイナリデータとして操作してグリッチエフェクトを生成
"""

import os
import sys
import random
import argparse
from pathlib import Path
import struct
import numpy as np


class VideoGlitcher:
    """動画ファイルにグリッチエフェクトを適用するクラス"""

    def __init__(self, input_path, intensity=0.5, seed=None, safe_mode=True):
        """
        Args:
            input_path: 入力動画ファイルのパス
            intensity: エフェクトの強度 (0.0-1.0)
            seed: ランダムシード（再現性のため）
            safe_mode: 安全モード（MP4構造を保護）
        """
        self.input_path = Path(input_path)
        self.intensity = max(0.0, min(1.0, intensity))
        self.safe_mode = safe_mode

        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # 動画ファイルのヘッダー部分は保護（最初の数KBは変更しない）
        # safe_modeではさらに大きく保護
        self.header_size = 65536 if safe_mode else 8192  # 64KB or 8KB

    def find_mp4_mdat_range(self, data):
        """
        MP4ファイルのmdat atom（動画データ）の範囲を検出

        Returns:
            (start, end) tuple or None
        """
        if len(data) < 8:
            return None

        # MP4のatom構造を簡易的に解析
        # ftyp, moov, mdat などのatomを探す
        mdat_start = None
        pos = 0

        while pos < len(data) - 8:
            # atomのサイズを読み取り（big-endian 32-bit）
            try:
                atom_size = struct.unpack('>I', data[pos:pos+4])[0]
                atom_type = data[pos+4:pos+8].decode('ascii', errors='ignore')

                if atom_type == 'mdat':
                    mdat_start = pos + 8  # ヘッダーの後
                    mdat_end = pos + atom_size
                    return (mdat_start, min(mdat_end, len(data)))

                # 次のatomへ
                if atom_size > 0 and atom_size < len(data):
                    pos += atom_size
                else:
                    break
            except:
                break

        return None

    def get_safe_range(self, data):
        """
        グリッチを適用しても安全な範囲を取得

        Returns:
            (start, end) tuple
        """
        data_len = len(data)

        if self.safe_mode:
            # MP4のmdat atomを検出
            mdat_range = self.find_mp4_mdat_range(data)
            if mdat_range:
                start, end = mdat_range
                # mdatの最初と最後も少し保護
                start += int((end - start) * 0.1)  # 最初の10%は保護
                end -= int((end - start) * 0.1)    # 最後の10%は保護
                return (start, end)

            # mdat検出できない場合は、ファイルの中央部分のみ
            start = max(self.header_size, int(data_len * 0.2))
            end = int(data_len * 0.8)
        else:
            start = self.header_size
            end = data_len

        return (start, end)

    def read_video_data(self):
        """動画ファイルをバイナリデータとして読み込む"""
        with open(self.input_path, 'rb') as f:
            return bytearray(f.read())

    def write_video_data(self, data, output_path):
        """バイナリデータを動画ファイルとして書き出す"""
        with open(output_path, 'wb') as f:
            f.write(data)

    def glitch_random_bytes(self, data, corruption_rate=None):
        """
        ランダムにバイトを置換するグリッチ

        Args:
            data: バイナリデータ
            corruption_rate: データ破損率（Noneの場合はintensityを使用）
        """
        if corruption_rate is None:
            corruption_rate = self.intensity * 0.01  # 0-1%程度

        data_copy = bytearray(data)

        # 安全な範囲を取得
        start_pos, end_pos = self.get_safe_range(data_copy)

        # ランダムな位置のバイトを変更
        num_corruptions = int((end_pos - start_pos) * corruption_rate)

        for _ in range(num_corruptions):
            pos = random.randint(start_pos, end_pos - 1)
            data_copy[pos] = random.randint(0, 255)

        return data_copy

    def glitch_block_shuffle(self, data, block_size=None, shuffle_rate=None):
        """
        データブロックをシャッフルするグリッチ

        Args:
            data: バイナリデータ
            block_size: ブロックサイズ（バイト）
            shuffle_rate: シャッフル率
        """
        if block_size is None:
            block_size = int(1024 * (1 + self.intensity * 10))  # 1KB-11KB

        if shuffle_rate is None:
            shuffle_rate = self.intensity * 0.3  # 最大30%

        data_copy = bytearray(data)

        # 安全な範囲を取得
        start_pos, end_pos = self.get_safe_range(data_copy)

        # ブロックに分割
        blocks = []
        for i in range(start_pos, end_pos, block_size):
            blocks.append((i, min(i + block_size, end_pos)))

        # ランダムにブロックをシャッフル
        num_shuffles = int(len(blocks) * shuffle_rate)

        for _ in range(num_shuffles):
            if len(blocks) < 2:
                break
            idx1 = random.randint(0, len(blocks) - 1)
            idx2 = random.randint(0, len(blocks) - 1)

            if idx1 != idx2:
                start1, end1 = blocks[idx1]
                start2, end2 = blocks[idx2]

                # ブロックサイズが同じ場合のみスワップ
                if (end1 - start1) == (end2 - start2):
                    # データをスワップ
                    block1 = data_copy[start1:end1]
                    block2 = data_copy[start2:end2]
                    data_copy[start1:end1] = block2
                    data_copy[start2:end2] = block1

        return data_copy

    def glitch_bit_flip(self, data, flip_rate=None):
        """
        ランダムにビットを反転させるグリッチ

        Args:
            data: バイナリデータ
            flip_rate: ビット反転率
        """
        if flip_rate is None:
            flip_rate = self.intensity * 0.001  # 0-0.1%

        data_copy = bytearray(data)

        # 安全な範囲を取得
        start_pos, end_pos = self.get_safe_range(data_copy)

        # ランダムな位置のビットを反転
        num_flips = int((end_pos - start_pos) * 8 * flip_rate)

        for _ in range(num_flips):
            byte_pos = random.randint(start_pos, end_pos - 1)
            bit_pos = random.randint(0, 7)

            # ビット反転
            data_copy[byte_pos] ^= (1 << bit_pos)

        return data_copy

    def glitch_repeat_echo(self, data, echo_length=None, num_echoes=None):
        """
        データのセクションを繰り返してエコー/リピートエフェクト

        Args:
            data: バイナリデータ
            echo_length: エコーの長さ（バイト）
            num_echoes: エコーの数
        """
        if echo_length is None:
            echo_length = int(2048 * (1 + self.intensity * 5))  # 2KB-12KB

        if num_echoes is None:
            num_echoes = int(3 + self.intensity * 7)  # 3-10回

        data_copy = bytearray(data)

        # 安全な範囲を取得
        start_pos, end_pos = self.get_safe_range(data_copy)

        # ランダムな位置からデータを繰り返す
        insert_positions = []
        for _ in range(num_echoes):
            source_pos = random.randint(start_pos, max(start_pos, end_pos - echo_length - 1))
            insert_pos = random.randint(start_pos, end_pos - 1)

            # データをコピー
            echo_data = data_copy[source_pos:source_pos + echo_length]

            # 挿入位置とデータを記録
            insert_positions.append((insert_pos, echo_data))

        # 後ろから挿入（インデックスがずれないように）
        insert_positions.sort(reverse=True)
        for pos, echo_data in insert_positions:
            data_copy[pos:pos] = echo_data

        return data_copy

    def glitch_data_loss(self, data, loss_rate=None, chunk_size=None):
        """
        データの一部を削除して欠損させるグリッチ

        Args:
            data: バイナリデータ
            loss_rate: データ欠損率
            chunk_size: 削除するチャンクサイズ
        """
        if loss_rate is None:
            loss_rate = self.intensity * 0.05  # 最大5%

        if chunk_size is None:
            chunk_size = int(512 * (1 + self.intensity * 4))  # 512B-2.5KB

        data_copy = bytearray(data)

        # 安全な範囲を取得
        start_pos, end_pos = self.get_safe_range(data_copy)

        # ランダムな位置のデータを削除
        num_deletions = int((end_pos - start_pos) / chunk_size * loss_rate)

        # 削除位置を記録（後ろから削除するため）
        delete_positions = []
        for _ in range(num_deletions):
            pos = random.randint(start_pos, max(start_pos, end_pos - chunk_size - 1))
            delete_positions.append((pos, min(pos + chunk_size, end_pos)))

        # 後ろから削除
        delete_positions.sort(reverse=True)
        for start, end in delete_positions:
            del data_copy[start:end]

        return data_copy

    def apply_effect(self, effect_name, **kwargs):
        """
        指定されたエフェクトを適用

        Args:
            effect_name: エフェクト名
            **kwargs: エフェクト固有のパラメータ

        Returns:
            処理後のバイナリデータ
        """
        print(f"Reading video file: {self.input_path}")
        data = self.read_video_data()
        original_size = len(data)
        print(f"Original size: {original_size:,} bytes")

        # 安全範囲を表示
        safe_start, safe_end = self.get_safe_range(data)
        safe_range_size = safe_end - safe_start
        safe_percent = (safe_range_size / original_size) * 100
        print(f"Safe mode: {'ON' if self.safe_mode else 'OFF'}")
        print(f"Glitch range: {safe_start:,} - {safe_end:,} bytes ({safe_percent:.1f}% of file)")

        effects = {
            'random_bytes': self.glitch_random_bytes,
            'block_shuffle': self.glitch_block_shuffle,
            'bit_flip': self.glitch_bit_flip,
            'repeat_echo': self.glitch_repeat_echo,
            'data_loss': self.glitch_data_loss,
        }

        if effect_name not in effects:
            raise ValueError(f"Unknown effect: {effect_name}. Available: {list(effects.keys())}")

        print(f"Applying effect: {effect_name} (intensity: {self.intensity})")
        glitched_data = effects[effect_name](data, **kwargs)

        new_size = len(glitched_data)
        print(f"Glitched size: {new_size:,} bytes ({new_size-original_size:+,} bytes)")

        return glitched_data

    def process(self, output_path, effect_name='random_bytes', **kwargs):
        """
        グリッチ処理を実行して出力

        Args:
            output_path: 出力ファイルパス
            effect_name: エフェクト名
            **kwargs: エフェクト固有のパラメータ
        """
        glitched_data = self.apply_effect(effect_name, **kwargs)

        print(f"Writing glitched video: {output_path}")
        self.write_video_data(glitched_data, output_path)
        print("Done!")


def batch_process(input_dir, output_dir, effect_name='random_bytes',
                  intensity=0.5, num_variations=3, safe_mode=True, **effect_params):
    """
    ディレクトリ内の全動画をバッチ処理

    Args:
        input_dir: 入力ディレクトリ
        output_dir: 出力ディレクトリ
        effect_name: エフェクト名
        intensity: エフェクト強度
        num_variations: 1つの動画から生成するバリエーション数
        safe_mode: 安全モード（MP4構造を保護）
        **effect_params: エフェクト固有のパラメータ
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)

    # 出力ディレクトリを作成
    output_path.mkdir(parents=True, exist_ok=True)

    # 動画ファイルを検索
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
    video_files = []
    for ext in video_extensions:
        video_files.extend(input_path.glob(f'*{ext}'))

    if not video_files:
        print(f"No video files found in {input_dir}")
        return

    print(f"Found {len(video_files)} video file(s)")
    print(f"Effect: {effect_name}, Intensity: {intensity}")
    print(f"Generating {num_variations} variation(s) per video")
    print("-" * 60)

    for i, video_file in enumerate(video_files, 1):
        print(f"\n[{i}/{len(video_files)}] Processing: {video_file.name}")

        for variation in range(1, num_variations + 1):
            # 出力ファイル名を生成
            stem = video_file.stem
            ext = video_file.suffix
            output_name = f"{stem}_glitch_{effect_name}_v{variation}{ext}"
            output_file = output_path / output_name

            # シードを設定して再現性を持たせつつ、バリエーションを作る
            seed = hash(str(video_file) + str(variation)) % (2**32)

            print(f"  Variation {variation}/{num_variations}")
            glitcher = VideoGlitcher(video_file, intensity=intensity, seed=seed, safe_mode=safe_mode)
            glitcher.process(output_file, effect_name=effect_name, **effect_params)

        print("-" * 60)

    print(f"\nAll done! Output files saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Video Glitch Art Generator - 動画をグリッチアートに変換',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 単一ファイルをランダムバイト置換でグリッチ
  %(prog)s input.mp4 -o output.mp4 -e random_bytes -i 0.5

  # ブロックシャッフルエフェクト
  %(prog)s input.mp4 -o output.mp4 -e block_shuffle -i 0.7

  # ディレクトリ内の全動画をバッチ処理（3バリエーション）
  %(prog)s -b . -o ./glitched -e bit_flip -i 0.3 -n 3

Available Effects:
  - random_bytes: ランダムバイト置換
  - block_shuffle: データブロックシャッフル
  - bit_flip: ビット反転
  - repeat_echo: リピート/エコーエフェクト
  - data_loss: データ欠損
        """
    )

    parser.add_argument('input', nargs='?', help='入力動画ファイル（バッチモードでは不要）')
    parser.add_argument('-o', '--output', help='出力ファイルパス')
    parser.add_argument('-b', '--batch', help='バッチモード: 入力ディレクトリ')
    parser.add_argument('-d', '--output-dir', default='./glitched',
                       help='バッチモード: 出力ディレクトリ（デフォルト: ./glitched）')
    parser.add_argument('-e', '--effect', default='random_bytes',
                       choices=['random_bytes', 'block_shuffle', 'bit_flip',
                               'repeat_echo', 'data_loss'],
                       help='エフェクト種類（デフォルト: random_bytes）')
    parser.add_argument('-i', '--intensity', type=float, default=0.5,
                       help='エフェクト強度 0.0-1.0（デフォルト: 0.5）')
    parser.add_argument('-n', '--num-variations', type=int, default=1,
                       help='バッチモード: 1ファイルあたりのバリエーション数（デフォルト: 1）')
    parser.add_argument('-s', '--seed', type=int, help='ランダムシード（再現性のため）')
    parser.add_argument('--no-safe-mode', action='store_true',
                       help='安全モードを無効化（より激しいグリッチ、再生不可の可能性あり）')

    args = parser.parse_args()

    # 安全モードの設定（デフォルトはON）
    safe_mode = not args.no_safe_mode

    # バッチモードとシングルファイルモードの判定
    if args.batch:
        # バッチモード
        batch_process(
            input_dir=args.batch,
            output_dir=args.output_dir,
            effect_name=args.effect,
            intensity=args.intensity,
            num_variations=args.num_variations,
            safe_mode=safe_mode
        )
    else:
        # シングルファイルモード
        if not args.input:
            parser.error("input file is required (or use --batch for batch mode)")

        if not args.output:
            # 出力ファイル名を自動生成
            input_path = Path(args.input)
            output = input_path.parent / f"{input_path.stem}_glitch{input_path.suffix}"
        else:
            output = args.output

        glitcher = VideoGlitcher(args.input, intensity=args.intensity, seed=args.seed, safe_mode=safe_mode)
        glitcher.process(output, effect_name=args.effect)


if __name__ == '__main__':
    main()
