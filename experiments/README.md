# 実験記録

このディレクトリには、効果が弱かった実験的なグリッチツールが保存されています。

## 実験内容

### YUVチャンネル分離アプローチ

H.264ビデオはYUV色空間を使用しており、以下のように分離されています：
- **Y (Luma)**: 輝度・明るさ・エッジ・輪郭情報
- **U/V (Chroma)**: 色情報（4:2:0サブサンプリング）

この構造を利用して、特定のチャンネルだけをグリッチさせることを試みました。

## 実験ツール

### 1. yuv_chroma_glitch.py
**目的**: 色情報（U/V）だけをグリッチして、輪郭（Y）を保持

**メソッド**:
- `random_bytes` - ランダムバイト置換
- `bit_flip` - ビット反転
- `block_swap` - ブロック単位シャッフル
- `block_noise` - 大きなノイズブロック
- `channel_swap` - U/Vチャンネル入れ替え
- `extreme_noise` - 激しいノイズ（最大50%破壊）

**結果**: ✗ 効果が弱い
- H.264デコーダーがエラー訂正で補正してしまう
- エンコード時にスムージングされる
- 視覚的なグリッチ感が弱い

### 2. yuv_luma_glitch.py
**目的**: 輪郭情報（Y）だけをグリッチして、色（U/V）を保持

**メソッド**:
- `random_bytes` - ランダムバイト置換
- `bit_flip` - ビット反転
- `block_swap` - ブロック単位シャッフル
- `block_noise` - 大きなノイズブロック
- `stripe_noise` - 水平/垂直ストライプ
- `extreme_noise` - 激しいノイズ（最大30%破壊）

**結果**: △ chroma_glitchよりはマシだが、まだ弱い
- Yチャンネルの破壊は視覚的に目立つ
- しかし、元の`video_glitcher.py`ほどの効果はない

### 3. spatial_glitch.py
**目的**: フレーム単位でJPEG化してグリッチ（時間方向を保持）

**結果**: ✗ 効果が弱い
- JPEG圧縮・展開の過程でグリッチが減衰
- ユーザーフィードバック: "あんまりよくなかったな"

### 4. chroma_glitch.sh
**目的**: ffmpegでY/U/Vプレーンを抽出してグリッチ

**結果**: ✗ 失敗
- PNG/JPEGが脆弱すぎて破損エラー
- "inflate returned error -3" (PNG)
- "error dc" (JPEG)

## テスト結果ディレクトリ

### chroma_test/
U/Vチャンネルグリッチのテスト結果:
- channel_swap.mp4 (9MB)
- block_swap.mp4 (21MB)
- block_noise.mp4 (36MB)
- extreme_noise.mp4 (43MB)
- extreme_noise_every_frame.mp4 (363MB)

### luma_test/
Yチャンネルグリッチのテスト結果:
- stripe_noise.mp4 (23MB)
- block_swap.mp4 (52MB)
- block_noise.mp4 (69MB)
- extreme_noise.mp4 (110MB)

## 結論

**最良の手法**: 元の`video_glitcher.py` + `reencode_glitched.sh`

**理由**:
1. MP4全体の構造を破壊するため、予測不可能で面白いグリッチになる
2. H.264デコーダーのエラー訂正を超えて破壊できる
3. `block_shuffle`や`random_bytes`が視覚的に強い効果

**教訓**:
- チャンネル分離アプローチは理論的には面白いが、実用的ではない
- エンコーダー/デコーダーの自動補正機能が強力すぎる
- 構造レベルの破壊の方が、データレベルの破壊より効果的

## 参考: 成功した手法

```bash
# メインツール
python3 video_glitcher.py input.mp4 output.mp4 block_shuffle 0.3

# 再エンコード（QuickTime互換に）
./reencode_glitched.sh glitched glitched_reencoded 23
```

---

*これらの実験ツールは参考・アーカイブ目的で保存されています。*
