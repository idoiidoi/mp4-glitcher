# mp4-glitcher

Binary-level MP4 glitch art tool for creating datamosh-style video effects.

MP4ファイルをバイナリレベルで破壊してグリッチアートを生成するツール。

## Features

- 5 glitch effects: `random_bytes`, `bit_flip`, `block_shuffle`, `repeat_echo`, `data_loss`
- Safe mode: Protects MP4 header structure for playable output
- FFmpeg re-encoding for QuickTime compatibility
- Batch processing scripts

## Quick Start

```bash
# Basic glitch
python3 video_glitcher.py input.mp4 output.mp4 block_shuffle 0.3

# Re-encode for QuickTime compatibility
./reencode_glitched.sh input_dir output_dir 23
```

## Effects

| Effect | Description |
|--------|-------------|
| `random_bytes` | Random byte replacement |
| `bit_flip` | Random bit flipping |
| `block_shuffle` | Shuffle data blocks (recommended) |
| `repeat_echo` | Repeat/echo data sections |
| `data_loss` | Delete random data chunks |

## Requirements

- Python 3
- FFmpeg (for re-encoding)

## Usage

```bash
python3 video_glitcher.py <input> <output> <effect> <intensity> [options]

# Options
--no-safe-mode    Disable header protection (more destructive)
--seed N          Set random seed for reproducibility
```

## Batch Processing

```bash
# Apply all effects
./batch_glitch_all_effects.sh input_dir output_dir 0.5

# Test different intensities
./batch_glitch_intensity_range.sh input.mp4 output_dir

# Generate many variations
./batch_glitch_mass_variations.sh input.mp4 output_dir 20
```

## License

MIT
