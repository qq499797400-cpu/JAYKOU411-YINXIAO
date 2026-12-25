# JAYKOU411-YINXIAO

视频片头 / 高潮点音效成品集，全部由 [earshot](https://github.com/Leonxlnx/earshot) 的内置音效库渲染，再用本仓库的脚本做尾音延展与分层混音。

- 48 kHz / 24-bit WAV，单声道，峰值 -1 dBFS
- 每个文件都过了 earshot 的 `sfx render` 自检（`checks: clean`）与 `measure` 客观测量

## 目录

```
audio_out/
├─ sub_drop_3s.wav            片头 sub drop（F1 落点，44 → 31.7 Hz 持续 3.000 s）
├─ sub_drop_3s_deep.wav       更深的 sub drop（D1 落点，37 → 26.6 Hz）
├─ sub_drop_preview.png       两个 sub drop 的波形 + 频谱预览
└─ climax_kit/                进入高潮音效组（5 分轨 + 预览混音 + 对齐图）
   ├─ 00_climax_stack_preview.wav   叠好的 6.5 s 预览，高潮点在 3.5 s
   ├─ 01_build_riser_3s.wav         攀升层，尾部对齐高潮点
   ├─ 02_wing_whoosh_1.4s.wav       吸入式 whoosh，尾部对齐高潮点（峰值在切点前 0.24 s）
   ├─ 03_impact_body_1.3s.wav       重击主体，头部对齐高潮点（最响的一层）
   ├─ 04_impact_air_0.85s.wav       高频脆裂层，头部对齐高潮点
   ├─ 05_sub_drop_3s.wav            低频下坠尾巴，头部对齐高潮点
   └─ alignment.png                 五层对齐示意（红线 = 高潮点）
scripts/
├─ make_subdrop.py           把 earshot 渲染的 sub drop 尾音延展到整 3 s（去掉补位静音）
├─ build_climax.py           按目标峰值把 5 层叠成预览混音
└─ make_previews.py          生成两张预览图
```

## 用法

- **sub drop**：拖到片头 0:00 起播即可，3.000 s 整，结尾收干净无静音。
- **climax kit**：高潮点放在 N 秒，则
  - `01` 起点 = N − 3.0 s，`02` 起点 = N − 1.4 s
  - `03` / `04` / `05` 起点 = N
- 各层相对电平以预览混音为准（见 `alignment.png`）。和 BGM 同播时建议给音乐挂侧链压缩，让落点有 2–4 dB 避让。

## 实测参数（earshot measure）

| 文件 | 时长 | 峰值 / 真峰值 | 响度 | 亮度 | 备注 |
|---|---|---|---|---|---|
| sub_drop_3s.wav | 3.000 s | -1.0 / -1.0 dBTP | -11.9 LUFS | 87 Hz | sub 频段 -1.0 dB，低中仅 -25.5 dB |
| sub_drop_3s_deep.wav | 3.000 s | -1.0 / -1.0 dBTP | -12.1 LUFS | 62 Hz | 更暗，适合大音箱/耳机 |
| 00_climax_stack_preview.wav | 6.500 s | -1.0 / -1.0 dBTP | -13.3 LUFS（LRA 6.6 LU） | 1.7 kHz | 0.5 s 起 build，3.5 s 落点 |
| 01_build_riser_3s.wav | 3.000 s | -1.0 / -0.6 dBTP | -10.9 LUFS | 2.4 kHz | 持续攀升，无衰减 |
| 02_wing_whoosh_1.4s.wav | 1.400 s | -1.0 dBFS | -16.4 LUFS | 1.2 kHz | 峰值 1.159 s |
| 03_impact_body_1.3s.wav | 1.300 s | -1.0 dBFS | -16.5 LUFS | 1.3 kHz | 起音 113 ms，衰减 1.1 s |
| 04_impact_air_0.85s.wav | 0.848 s | -1.0 dBFS | -14.2 LUFS | 1.2 kHz | 带宽 16 kHz，负责脆感 |

## 复现

```bash
git clone --depth 1 https://github.com/Leonxlnx/earshot earshot_work
cd earshot_work
python -m venv .venv
# 逐包安装，不要 pip install -e ".[mcp,llm,dev]"：依赖回溯会退到很旧的 transformers/numpy
.venv/Scripts/python -m pip install numpy scipy soundfile soxr librosa pyloudnorm \
    scikit-learn pillow matplotlib requests mcp
.venv/Scripts/python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/Scripts/python -m pip install -e . --no-deps

# 渲染
.venv/Scripts/earshot sfx render pro_sub_drop/ref --dur 3.0 -o sfx_out/subdrop_ref.wav
.venv/Scripts/earshot sfx render pro_sub_drop/low --dur 3.0 -o sfx_out/subdrop_low.wav
.venv/Scripts/earshot sfx render riser/tension      --dur 3.0        -o audio_out/climax_kit/01_build_riser_3s.wav
.venv/Scripts/earshot sfx render whoosh_big/reverse --dur 1.4 --apex 1.16 -o audio_out/climax_kit/02_wing_whoosh_1.4s.wav
.venv/Scripts/earshot sfx render impact/classic     --dur 1.3        -o audio_out/climax_kit/03_impact_body_1.3s.wav
.venv/Scripts/earshot sfx render pro_impact/air     -o audio_out/climax_kit/04_impact_air_0.85s.wav

# 后处理与混音（在项目根目录）
python scripts/make_subdrop.py sfx_out/subdrop_ref.wav audio_out/sub_drop_3s.wav 3.0
python scripts/make_subdrop.py sfx_out/subdrop_low.wav audio_out/sub_drop_3s_deep.wav 3.0
python scripts/build_climax.py
python scripts/make_previews.py
```

说明：

- `measure` / `sfx` / `kit` 不需要模型；只有 `describe` / `find` / `match` 这类语义命令才要下载 CLAP + AudioSet 模型（约 1.1 GB）。国内可用 `HF_ENDPOINT=https://hf-mirror.com` 配合 `earshot doctor --fetch`。
- earshot 的 `--dur` 对 `pro_sub_drop` 只是把尾音补成静音垫，所以 `make_subdrop.py` 用原音高（从频谱测得落点 44.0 Hz / 37.0 Hz）把低频延续到 3 秒整。
- 混音里每层按「目标峰值 dBFS」定位：riser -7 / whoosh -10 / impact -1 / air -15 / sub drop -3，最后整体归一到 -1 dBFS。

## 调参

- 换落点音高、时长、衰减曲线：改 `make_subdrop.py` 里的 `target` / `decay`（当前 16 dB）/ `glide`（0.015）。
- 换 build 长度或高潮点：改 `build_climax.py` 顶部 `CLIMAX` / `TOTAL`，并重渲染 riser 时长。
- 想加层：earshot 音效库里还有 `impact/punch`、`pro_impact/deep`、`riser/shepard`、`downlifter/*` 等可用。

## 上游与许可

- 音效配方与渲染引擎：[earshot](https://github.com/Leonxlnx/earshot) © 2026 Leon Lin，MIT License。
- 本仓库的脚本与成品：MIT。
