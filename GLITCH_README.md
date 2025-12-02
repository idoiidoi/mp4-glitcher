# Video Glitch Art Generator

動画ファイルのバイナリデータを直接操作してグリッチアート作品を生成するツール

## 概要

このツールは、動画ファイルをrawバイナリデータとして読み込み、様々なデータ破壊/変換処理を適用することで、グリッチエフェクトを生成します。Audacityなどのオーディオ編集ソフトで行う「動画をrawファイルとして読み込んで編集する」手法をPythonで自動化したものです。

## 必要なライブラリ

```bash
pip install numpy
```

## 使い方

### 基本的な使い方

```bash
# 単一ファイルをグリッチ化（デフォルトエフェクト）
python video_glitcher.py input.mp4 -o output.mp4

# エフェクトと強度を指定
python video_glitcher.py input.mp4 -o output.mp4 -e block_shuffle -i 0.7
```

### バッチ処理

```bash
# カレントディレクトリの全動画をグリッチ化（./glitchedに出力）
python video_glitcher.py -b . -o ./glitched -e random_bytes -i 0.5

# 1ファイルから3つのバリエーションを生成
python video_glitcher.py -b . -o ./glitched -e bit_flip -i 0.3 -n 3

# 別のディレクトリを処理
python video_glitcher.py -b /path/to/videos -o /path/to/output -e repeat_echo -i 0.6 -n 5
```

## エフェクトの種類

### 1. `random_bytes` - ランダムバイト置換
ランダムな位置のバイトを別の値に置き換えます。
- **効果**: 細かいノイズ、色の破損、フレームの乱れ
- **強度**: 0.1（微細なグリッチ）〜 1.0（激しい破損）
- **推奨値**: 0.3 - 0.7

```bash
python video_glitcher.py input.mp4 -o output.mp4 -e random_bytes -i 0.5
```

### 2. `block_shuffle` - ブロックシャッフル
データを一定サイズのブロックに分割し、ブロック同士を入れ替えます。
- **効果**: フレーム順序の乱れ、大きな視覚的ジャンプ
- **強度**: 0.1（わずかな入れ替え）〜 1.0（大胆なシャッフル）
- **推奨値**: 0.4 - 0.8

```bash
python video_glitcher.py input.mp4 -o output.mp4 -e block_shuffle -i 0.6
```

### 3. `bit_flip` - ビット反転
ランダムな位置のビットを反転させます。
- **効果**: 微細な色変化、繊細なノイズ、サブトルなグリッチ
- **強度**: 0.1（ほぼ見えない）〜 1.0（激しいノイズ）
- **推奨値**: 0.2 - 0.5

```bash
python video_glitcher.py input.mp4 -o output.mp4 -e bit_flip -i 0.3
```

### 4. `repeat_echo` - リピート/エコー
データの一部を複製して別の位置に挿入します。
- **効果**: フレームの繰り返し、エコー、時間の歪み
- **強度**: 0.1（少ない繰り返し）〜 1.0（多数の繰り返し）
- **推奨値**: 0.3 - 0.7

```bash
python video_glitcher.py input.mp4 -o output.mp4 -e repeat_echo -i 0.5
```

### 5. `data_loss` - データ欠損
データの一部を削除します。
- **効果**: フレームドロップ、スキップ、時間の飛び
- **強度**: 0.1（わずかな欠損）〜 1.0（大幅な欠損）
- **推奨値**: 0.2 - 0.6
- **注意**: ファイルサイズが小さくなります

```bash
python video_glitcher.py input.mp4 -o output.mp4 -e data_loss -i 0.4
```

## コマンドラインオプション

```
usage: video_glitcher.py [-h] [-o OUTPUT] [-b BATCH] [-d OUTPUT_DIR]
                         [-e {random_bytes,block_shuffle,bit_flip,repeat_echo,data_loss}]
                         [-i INTENSITY] [-n NUM_VARIATIONS] [-s SEED]
                         [input]

オプション:
  input                 入力動画ファイル
  -o, --output          出力ファイルパス
  -b, --batch           バッチモード: 入力ディレクトリ
  -d, --output-dir      バッチモード: 出力ディレクトリ（デフォルト: ./glitched）
  -e, --effect          エフェクト種類
  -i, --intensity       エフェクト強度 0.0-1.0（デフォルト: 0.5）
  -n, --num-variations  バッチモード: 1ファイルあたりのバリエーション数
  -s, --seed            ランダムシード（再現性のため）
```

## 実用例

### 実験的なバリエーション生成

```bash
# 1つの動画から異なる強度で10個のバリエーションを生成
for i in {1..10}; do
  intensity=$(echo "scale=1; $i/10" | bc)
  python video_glitcher.py input.mp4 -o "output_${i}.mp4" -e random_bytes -i $intensity
done
```

### 複数のエフェクトを適用

```bash
# 全エフェクトを試す
for effect in random_bytes block_shuffle bit_flip repeat_echo data_loss; do
  python video_glitcher.py input.mp4 -o "output_${effect}.mp4" -e $effect -i 0.5
done
```

### アーティスティックな組み合わせ

```bash
# 微細なビット反転 + 中程度のブロックシャッフル
python video_glitcher.py input.mp4 -o temp.mp4 -e bit_flip -i 0.2
python video_glitcher.py temp.mp4 -o output.mp4 -e block_shuffle -i 0.5
```

## 技術的な詳細

### ヘッダー保護

動画ファイルの最初の8KB（ヘッダー領域）は変更されません。これにより：
- ファイルが再生可能な状態を維持
- メタデータの保護
- 動画コーデック情報の保持

### データ処理の安全性

- 元のファイルは変更されません
- バッチ処理では各ファイルに異なるランダムシードを使用
- 再現可能な結果のために `-s` オプションでシードを指定可能

### パフォーマンス

- 大きなファイル（>100MB）の処理には時間がかかる場合があります
- `repeat_echo` エフェクトはファイルサイズを増加させます
- `data_loss` エフェクトはファイルサイズを減少させます

## トラブルシューティング

### 動画が再生できない

- 強度を下げてみてください（0.1-0.3程度）
- エフェクトを変えてみてください
- `data_loss` エフェクトは特に不安定になりやすいです

### エフェクトが見えない

- 強度を上げてみてください（0.7-1.0程度）
- エフェクトの種類を変えてみてください
- 動画の種類によって効果が異なります

### エラーが出る

- numpyがインストールされているか確認
- ファイルパスにスペースや特殊文字が含まれていないか確認
- ディスクの空き容量を確認

## アーティスティックなヒント

1. **微細なグリッチ**: `bit_flip` (0.1-0.3) で繊細なノイズ
2. **ダイナミックなグリッチ**: `block_shuffle` (0.6-0.8) で大胆な視覚効果
3. **時間的グリッチ**: `repeat_echo` (0.4-0.7) + `data_loss` (0.3) の組み合わせ
4. **重層的グリッチ**: 複数のエフェクトを順番に適用
5. **バリエーション**: 同じ設定でもシード値を変えると異なる結果が得られます

## ライセンス

このツールは土井樹のアート制作のために作成されました。
