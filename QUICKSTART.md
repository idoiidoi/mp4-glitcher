# Video Glitch Art - クイックスタートガイド

## セットアップ

```bash
# 必要なライブラリをインストール
pip install numpy

# スクリプトを実行可能にする
chmod +x video_glitcher.py batch_glitch_*.sh
```

## 基本的な使い方

### 1. 単一ファイルをグリッチ化

```bash
# デフォルト設定（random_bytes、強度0.5）
python3 video_glitcher.py input.mp4 -o output.mp4

# エフェクトと強度を指定
python3 video_glitcher.py input.mp4 -o output.mp4 -e block_shuffle -i 0.7
```

### 2. ディレクトリ内の全動画をバッチ処理

```bash
# カレントディレクトリの全動画を処理
python3 video_glitcher.py -b . -d ./glitched -e random_bytes -i 0.5

# 1ファイルから3つのバリエーション生成
python3 video_glitcher.py -b . -d ./glitched -e bit_flip -i 0.3 -n 3
```

## 便利なバッチスクリプト

### 全エフェクトを試す

```bash
# カレントディレクトリの全動画を、5種類のエフェクトで処理
./batch_glitch_all_effects.sh . ./glitched_all 0.5 2

# 引数の説明:
# 1. 入力ディレクトリ（デフォルト: .）
# 2. 出力ディレクトリ（デフォルト: ./glitched_all_effects）
# 3. 強度（デフォルト: 0.5）
# 4. バリエーション数（デフォルト: 2）
```

### 強度を変えて実験

```bash
# 強度0.1から1.0まで0.1刻みで処理
./batch_glitch_intensity_range.sh . ./intensity_test random_bytes 0.1 1.0 0.1

# 引数の説明:
# 1. 入力ディレクトリ
# 2. 出力ディレクトリ
# 3. エフェクト名（デフォルト: random_bytes）
# 4. 開始強度（デフォルト: 0.1）
# 5. 終了強度（デフォルト: 1.0）
# 6. ステップ（デフォルト: 0.1）
```

### 大量のランダムバリエーション生成

```bash
# 1つの動画から100個のランダムなバリエーション生成
./batch_glitch_mass_variations.sh input.mp4 ./variations 100

# 引数の説明:
# 1. 入力ファイル（必須）
# 2. 出力ディレクトリ（デフォルト: ./mass_variations）
# 3. バリエーション数（デフォルト: 50）
```

## おすすめの設定

### 微細なグリッチ（サブトル）

```bash
python3 video_glitcher.py input.mp4 -o output.mp4 -e bit_flip -i 0.2
```

### 中程度のグリッチ（バランス）

```bash
python3 video_glitcher.py input.mp4 -o output.mp4 -e random_bytes -i 0.5
```

### 激しいグリッチ（ドラマティック）

```bash
python3 video_glitcher.py input.mp4 -o output.mp4 -e block_shuffle -i 0.8
```

### 時間的グリッチ（エコー/リピート）

```bash
python3 video_glitcher.py input.mp4 -o output.mp4 -e repeat_echo -i 0.6
```

### 欠損グリッチ（フレームドロップ）

```bash
python3 video_glitcher.py input.mp4 -o output.mp4 -e data_loss -i 0.4
```

## アーティスティックなワークフロー

### ワークフロー1: エフェクトの重ね掛け

```bash
# 1回目: 微細なビット反転
python3 video_glitcher.py input.mp4 -o temp1.mp4 -e bit_flip -i 0.2

# 2回目: ブロックシャッフル
python3 video_glitcher.py temp1.mp4 -o temp2.mp4 -e block_shuffle -i 0.5

# 3回目: さらにランダムバイト
python3 video_glitcher.py temp2.mp4 -o final.mp4 -e random_bytes -i 0.3
```

### ワークフロー2: コンタクトシート生成

```bash
# 強度を変えて10個のバリエーション生成
for i in {1..10}; do
  intensity=$(echo "scale=1; $i/10" | bc)
  python3 video_glitcher.py input.mp4 -o "var_${i}.mp4" -e random_bytes -i $intensity
done
```

### ワークフロー3: ランダムセレクション

```bash
# 100個のバリエーションから選ぶ
./batch_glitch_mass_variations.sh input.mp4 ./selection 100

# 結果を確認して、気に入ったものを選択
```

## トラブルシューティング

### 動画が再生できない

```bash
# 強度を下げる
python3 video_glitcher.py input.mp4 -o output.mp4 -e random_bytes -i 0.2

# より安定したエフェクトを使う
python3 video_glitcher.py input.mp4 -o output.mp4 -e bit_flip -i 0.3
```

### エフェクトが見えない

```bash
# 強度を上げる
python3 video_glitcher.py input.mp4 -o output.mp4 -e block_shuffle -i 0.9

# より目立つエフェクトを使う
python3 video_glitcher.py input.mp4 -o output.mp4 -e repeat_echo -i 0.7
```

### 再現可能な結果が欲しい

```bash
# シード値を指定
python3 video_glitcher.py input.mp4 -o output.mp4 -e random_bytes -i 0.5 -s 12345
```

## 次のステップ

詳細な使い方は `GLITCH_README.md` を参照してください。

```bash
# ヘルプを表示
python3 video_glitcher.py --help
```
