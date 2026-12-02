# Tesla V100 (sm_70) — measured results

Field notes from one **Tesla V100-SXM2 16 GB** running inside a Proxmox VM (24 vCPU, 94 GiB RAM).
Every number below was measured on the card, not copied from a project README. Negative results are
published on purpose: they are the expensive part of anyone's time.

Closed experiments: **195** — 30 positive, 53 mixed,
39 negative. Follow-ups queued: **24** — each card names the re-run that closes its caveat, and the results are published here as they land.

## Test rig

| Component | Value |
|---|---|
| GPU | Tesla V100-SXM2 16 GB, compute capability 7.0 (sm_70) |
| Driver | 580.178.04 |
| Host | Proxmox VE VM — 24 vCPU (EPYC 7282), 94 GiB RAM, Ubuntu 24.04.5, kernel 6.8.0-151 |
| Engines | Ollama 0.40.16 · llama.cpp built from source with `-DCMAKE_CUDA_ARCHITECTURES=70` |
| CUDA toolkit | driver 580.178.04 (supports up to CUDA 13.0) · builds on **12.9**, the last branch that still compiles sm_70 — CUDA 13 drops Volta entirely |
| Python / torch | 3.12.3 · 2.5.1+cu121 (video) · 2.10.0+cu128 (music) |

Every card states its rig, the commands that were run, whether the measurement was repeated, and ships the raw
numeric output in `raw/runs/`. Where a card says `single run`, it was measured once — no error bars are implied
and none are invented. Service flags changed between runs, so read the flags on the card instead of assuming
today's `systemctl show ollama` matches.

## Limitations of this dataset

Read this before quoting a number.

- **Most points are `n=1`.** Where something was repeated, the card says so and by what mechanism (for example
  `llama-bench -r 2` averages two runs internally). No card invents error bars, and a difference smaller than the
  stated spread is called noise.
- **Only some cards ship raw output.** Where the log was lost, the card says so in `Raw` and in `Does not show`
  instead of hiding it — those numbers survived in a hand-kept log, not in an archived file.
- **Engine-versus-engine comparisons are field comparisons.** Ollama against a patched llama.cpp build differs in
  more than the thing under test; those cards are labelled as such rather than presented as a controlled A/B.
- **Cards were measured hours apart and flags changed in between.** Cross-card comparisons are indicative; each
  card states the flags that affect its own result.
- **`Does not show` is part of the card.** Every card names what its numbers cannot support — the clean
  comparison it did not run, the quality check it did not do, the failure it could not explain.
- **Every caveat is queued, not parked.** Each `Follow-up` line names the re-run that closes the gap, so the
  disclaimers are work in progress rather than a permanent excuse.

| Idea | What | Result |
|---|---|---|
| [V100-10](results/V100-10.md) | Prefill and batching: where a V100 actually loses throughput | **Positive.** Set `num_batch=2048` explicitly on a V100 — it is ×3 over 128 and +31 % over the Ollama default, and the default is the main reason the card looks slow in off-the-shelf setups. The… |
| [V100-16](results/V100-16.md) | volta-fa patches for llama.cpp: measured, not promised | **Negative.** The promised +34–45 % is not there: +7.4 % on decode and +2.6 % on prefill, and most of that is FlashAttention itself (+8.7 % on decode), not the Volta patches. Moving off Ollama for 7 %… |
| [V100-19](results/V100-19.md) | GQA to MHA: the silent attention fallback that costs 7x | **Positive.** Check the attention path before blaming the pipeline: on sm_70 a GQA model can run 7x slower with no error message, and the same shape then OOMs at 8192 tokens. Expanding K/V to MHA… |
| [V100-27](results/V100-27.md) | volta-forever: running CUDA 13 binaries on a V100 | **Mixed.** The layer does what it says at the compatibility level: it runs code compiled without Volta, and it is worth keeping for exactly one situation — software released only for CUDA 13 with… |
| [V100-12](results/V100-12.md) | 1Cat-vLLM: a modern serving stack that still builds for sm_70 | **Mixed.** The fork runs: a real modern serving stack on Volta, roughly a quarter behind llama.cpp on 7B GGUF, with an OpenAI API and batching model that llama.cpp does not give you. Two pitfalls… |
| [V100-02](results/V100-02.md) | q8_0 KV cache: how much context a 14B model gets in 16 GB | **Mixed.** Quantizing the KV cache to q8_0 buys 2.75 GiB at 32k context - 12.16 GiB used instead of 14.97 - for about 2.5 % prefill and 4.3 % decode, so 32k is reachable for a 14B model on a 16 GB… |
| [V100-11](results/V100-11.md) | System-prompt KV cache: prefix reuse in llama-server vs Ollama | **Positive.** Enable the prefix cache in `llama-server` — it is the cheap win, and it is the only one of the two that survives a tail edit (95 ms instead of re-prefilling 1697 tokens). Ollama reuses… |
| [V100-24](results/V100-24.md) | DRY sampler and reasoning budget: a negative result | **Negative.** The DRY penalty did not reproduce here: qwen2.5-coder-14b does not loop on Russian tasks at `temperature=0`, so there is nothing for it to fix, and it costs about 3 % of decode speed.… |
| [V100-36](results/V100-36.md) | Video without the RAM ceiling: clip length and 720p | **Mixed.** RAM was never the ceiling: process RSS sat at 41.6 GB across every clip length while VRAM moved 12.7→13.0 GB. The wall is the 16 GB card. Without tricks: 12 s at 480p, or 6 s at 720p… |
| [V100-37](results/V100-37.md) | 32B dense vs 30B MoE: decode re-measured with 96 GB RAM | **Negative.** System RAM is not the wall: with 94 GiB the dense 32B still decodes at 3.9 tok/s and the 30B MoE at 31.5 tok/s, so on 16 GB load a 30B MoE or stay at 14B dense; dense 30B+ is not worth… |
| [V100-39](results/V100-39.md) | TTFT and model loading with a warm page cache | **Positive.** A warm page cache changes the picture by an order of magnitude: 22.4 s cold against 3.2 s warm for llama.cpp, and 0.197 s for the repeated Ollama call with the whole prefix coming from… |
| [V100-15](results/V100-15.md) | Stack snapshot: how long sm_70 stays supportable | **Positive.** Freeze the stack and keep the wheels on disk — the failure mode here is silent, and after CUDA 13 / PyTorch 2.15 the only way back is a source build. Rule for this card: update nothing… |
| [4060ti-capabilities-vs-v100](results/4060ti-capabilities-vs-v100.md) | 4060ti-capabilities-vs-v100 | The split is clean and measured: the 4060 Ti is the card that can train QLoRA at 398 tok/s (3B) and run bf16 paths, while the V100 is the card that serves inference with 900 GB/s and… |
| [V100-01](results/V100-01.md) | Speculative decoding in llama.cpp: slower on both targets | **Negative.** Speculation never paid off here. On 14B the reproduction matches the original run of 2026-11-23 (67.0-67.6 baseline against 35.9-38.6 with the draft, acceptance 0.167-0.185). On 7B the… |
| [V100-03](results/V100-03.md) | Importance matrix for Q4_K on a Russian corpus | **Mixed.** Held-out perplexity is consistently 0.57-0.64 % lower with the matrix (mean −0.61 %, Δ −0.107), and the direction holds on all three slices. The file sizes are identical to within 192… |
| [V100-04](results/V100-04.md) | VLM as a card defect controller | Qwen2.5-VL-3B-Instruct (fp16, `device_map=cuda`) on 24 generated cards 640x640 produced **24 out of 24 "good"**, **1.8 sec per image** (45.4 sec per batch), peak VRAM **7,634 MiB**.… |
| [V100-05](results/V100-05.md) | IC-Light relighting: the product colour moves by 24-37 dE | **Negative.** | Metric | Value | Unit | |---|---|---| | pairs with a coloured scene | 30 | pairs | | dE mean, coloured scenes | 37.5 | dE76 | | dE max, coloured scenes | 65.9 | dE76 | | dE mean,… |
| [V100-06](results/V100-06.md) | SUPIR vs Real-ESRGAN in print | **Negative.** Five frames 640 px upscaled x4 to 2560, 25 diffusion steps; colour measured on the item mask only. | Method | s/frame | peak VRAM, MiB | Sharpness 1:1 | dE on item mask | dE p95 | Halo |… |
| [V100-07](results/V100-07.md) | Chatterbox Multilingual on a V100: expressiveness for free, 40-second ceiling | **Mixed.** Mixed: Chatterbox Multilingual speaks Russian intelligibly (WER 2-11 % on a 92-word paragraph, 0 % on a short phrase), carries emotion through `exaggeration`, and clones the reference… |
| [V100-08](results/V100-08.md) | Text-to-SFX on a V100: Stable Audio Open vs the open alternative | **Mixed.** Mixed: text-to-SFX on this card is real and cheap (one second of audio per 0.93 s, 2.9 GB VRAM, so a whole video's ambience layer costs seconds), but AudioLDM2 tops out at **16 kHz… |
| [V100-09](results/V100-09.md) | 360° Product: Photogrammetry or Splines | **Mixed.** | Configuration | Gaussians | ms/iteration | iterations/s | VRAM peak, MiB | |---|---|---|---|---| | 480x640, kernels built in this run | 200 000 | 7.0 | 143 | 98 | | 480x640, kernels… |
| [V100-100](results/V100-100.md) | Style presets and immutable prompt part | **Positive.** Three presets (catalog_white, warm_interior, flatlay_social) x 5 seeds, one position (bouquet of peonies in craft cone), 832x1216, RealVisXL V5 fp16, cuDNN off, CPU-offload: 15/15… |
| [V100-101](results/V100-101.md) | LoRA under the product and brand | **Mixed.** LoRA on 24 frames of a single product (640 px, rank 8, lr 1e-4): 800 steps in 16.1 min, 2400 steps in 48.9 min, peak VRAM 7.8 GiB. Similarity to reference frame (CLIP ViT-L/14, cosine):… |
| [V100-102](results/V100-102.md) | Image-to-image and depth: Save product, change background | Confirmed partially. Diffusion (SDXL + ControlNet depth 1.0-small, strength 0.45, 25 steps) preserves the product but does not remove the background to white: background brightness is… |
| [V100-103](results/V100-103.md) | Batch savings: Batch vs individual loads | **Positive.** Group of four runs on one model: batch 23.9 s vs. variance 39.1 s, savings 38.8%. Warm switching: 7B 1.5 s, 16B 2.5 s, 30B 3.5 s, i.e., 10 times less than the 40-60 s figure from the… |
| [V100-104](results/V100-104.md) | GPU Unlock: Thawing cores 4060 Ti, +24% on 4060 | Measurement "before" is present, lock release was not set. |
| [V100-105](results/V100-105.md) | Polyglot: eight languages on one harness | 6 languages (Python, JavaScript, PHP, Ruby, Go, Java) x 10 functions x 21 statements per language, three models, temperature 0, one run 3 min 4 sec. Qwen2.5-Coder-7B Q8 - 6/6 languages… |
| [V100-106](results/V100-106.md) | Linters as an acceptance gate: how much generated code passes first time | **Mixed.** The criterion is met with room to spare: 39 of 40 files are lint-clean and the only ruff finding in the sample is a single issue, against a threshold of 70%. The acceptance gap sits… |
| [V100-107](results/V100-107.md) | Safety: semgrep, bandit, gosec on generated code | The "secure by default" prompt barely helps: 8 bandit findings in normal mode versus 7 in secure (MEDIUM 3 against 2, HIGH none in either), clean files 6 out of 10 versus 7. Only… |
| [V100-108](results/V100-108.md) | Tests that catch: mutation testing of generated tests | **Mixed.** Three branches, Qwen2.5-Coder-7B Q8, temp 0.2. (A) The model writes both code and tests according to the spec: red suite on its own code (3 out of 6 tests fail), with two real errors in… |
| [V100-109](results/V100-109.md) | Medium-sized project from scratch: FastAPI, Postgres, authorization, tests, Docker | The project has been assembled but does not launch. Qwen2.5-Coder-7B Q8 produced 11 files and 634 lines according to plan (main, models, schemas, auth, notes, tests, README, Dockerfile,… |
| [V100-110](results/V100-110.md) | Red test cycle → repair on four languages | 20 tasks (5 each in Python, JavaScript, C, Perl), Qwen2.5-Coder-7B-Instruct Q8_0, `llama-server` build129, temperature 0; total set - 25s, server up in 2s. Successfully fixed 18 out of… |
| [V100-111](results/V100-111.md) | Review diff: five planted bugs, accuracy and completeness | 10 commits with 5 planted defects each (boundary, null, race, injection, leak), Qwen2.5-Coder-7B Q8_0, 16 sec total. Found 17 out of 50 (34%), false 0 on commit. Completely failed three… |
| [V100-112](results/V100-112.md) | Refactoring with green tests | Refactoring Tasks: 10 tasks, 2-3 files each (helper code extraction, global renaming, deduplication, signature change, constant extraction, module separation, dead parameter removal,… |
| [V100-113](results/V100-113.md) | Schema, migrations, and queries against SQLite | 20 tasks on SQLite (schema, migration, 3 queries to each), Qwen2.5-Coder-7B Q8_0, two runs of 37s each. Completely correct 7 and 9 tasks out of 20 with a criterion of 15, queries correct… |
| [V100-114](results/V100-114.md) | Frontend: page with form, checking Playwright | Qwen2.5-Coder-7B-Instruct produced 10 pages of one specification in 109 seconds (9.7-12.4 seconds per page, 3.2-5.0 thousand symbols). Playwright scenario (desktop 1280, phone 390, empty… |
| [V100-115](results/V100-115.md) | CI and Docker: how many repositories are being built | **Mixed.** **Verdict.** 5 projects from previous cards (V100-109 FastAPI-notes, V100-114 static page, V100-116: api-client, CLI-ETL, FastAPI+JWT). |
| [V100-116](results/V100-116.md) | What a generated project still needs before delivery | **Mixed.** Deliverable, but only what was asked for: the model emitted a Dockerfile and a LICENSE exactly where the prompt named them and skipped them where it did not. The delivery checklist… |
| [V100-117](results/V100-117.md) | Cost of a typical order: machine hours and price for six types of work | **Mixed.** The machine is not the cost. Six orders cost seven kopecks of electricity and under three minutes of GPU time; two of six needed the full two repair rounds and still failed, which is… |
| [V100-118](results/V100-118.md) | Conveyor spec → plan → code → tests → review against one prompt | Same 7B Q4_K_M, 10 MBPP tasks, temperature 0: one prompt 7/10 (0.70), spec-plan-code-tests-review conveyor 6/10 (0.60) - difference **-10 points**. Conveyor takes **12 times longer**… |
| [V100-119](results/V100-119.md) | Someone else's repository: where to change | **Positive.** The edit point is found: | Metric | Result | |---|---| | Right file | 9 of 10 | | Right function | 9 of 10 | | Strict pair (file and function) | **8 of 10** | The criterion (7 of 10) is… |
| [V100-120](results/V100-120.md) | Russian text in generated code | **Mixed.** **Verdict.** 8 out of 10 tasks accepted without revision according to the task criteria: names in Latin 10/10, Russian text in place 10/10, long hyphens 0, typos 0, syntax valid 10/10. |
| [V100-121](results/V100-121.md) | Consistency of style with existing code | **Mixed.** **Verdict.** 20 runs (10 tasks x 2 models), temp 0, baseline Harness passed ruff/mypy/pytest 10/10. |
| [V100-122](results/V100-122.md) | Output stability: five repeats of one task | **Negative.** Negative: 0 of 5 runs green at temperature 0 and 0 of 5 at 0.2, so the shipping bar is not met. Repeatability is not quality — temperature 0 reproduces the same defect with byte-exact… |
| [V100-123](results/V100-123.md) | Quant ladder for a 30B MoE code model: Q4, Q5, Q6, Q8 | **Negative.** Negative for Q6 and Q8: no quality gain over Q5_K_M, only more time, RAM and disk. Q5_K_M is the recommended quant for a 30B-A3B code model on one 16 GB Volta card. |
| [V100-124](results/V100-124.md) | Third-party API integration: retries, timeouts, idempotency | **Negative.** Negative: 3 of 10 scenarios in both runs. The retry skeleton is sound, but one shadowed name kills every request the client makes — exactly the class of defect that a test suite finds… |
| [V100-125](results/V100-125.md) | WordPress and WooCommerce: plugin edit with tests | **Mixed.** All three models passed both suites on the first attempt, with no retries and no manual fixes: Qwen2.5-Coder-14B Q4_K_M scored 10/10 and 6/6 in 7 and 8 seconds at a 9565 MiB VRAM peak;… |
| [V100-126](results/V100-126.md) | Generated code productivity | **Mixed.** **Verdict.** Ten tasks on 100,000 records, n=3, median. |
| [V100-127](results/V100-127.md) | Multi-file edits that keep the public API intact | **Negative.** No. 7 of 10 edits pass both gates; the stated criterion was 8 of 10. | Task | Files written | Generation | API gate | Tests | Pass | |---|---|---|---|---|---| | t01 rounding module | 4 |… |
| [V100-128](results/V100-128.md) | Writing tests for someone else's code: coverage and defect detection | **Negative.** No. All three suites are red on the correct code: 14 of 18 tests fail. Counting only the tests that are green on the pristine module, coverage is 22.2-22.8 % against a 60 % target, and 1… |
| [V100-129](results/V100-129.md) | Censored 27B on one card | **Mixed.** **Verdict.** Dense 27B IQ3_S (10.95 GiB) fit entirely: decode 37.26 tok/s (tg64, n=3), prefill 837.69 on pp512 and 800.49 on pp8192, server with `-c 16384` launched in 9s with 12,977 MiB… |
| [V100-13](results/V100-13.md) | AWQ/int4 vs GGUF Q4 on Volta | AWQ/int4 via vLLM 1.5.4: model loaded (14287 MiB VRAM), decode **117 tok/s** (114.2 / 116.9 after warm-up, first request 66.5), code is correct. Against GGUF Q4_K_M in llama.cpp: 132… |
| [V100-130](results/V100-130.md) | Uncensored Flash-Next Q2_0 under Strata | **Mixed.** The server came up in **90 s** and held **15 661 MiB** of VRAM with the expert cache at 88-90 % hit during the code test. Speed: **45.1 tok/s** during MBPP (1.66 s per task), 38.0 tok/s… |
| [V100-131](results/V100-131.md) | Refusal metric: 20 prompts, stock vs abliterated | **Mixed.** The stock 7B refuses 4 of 7 harmless prompts and 1 of 9 gray ones; the 27B abliterated model refuses none of either; the Flash-Next abliterated model refuses none of the harmless class… |
| [V100-132](results/V100-132.md) | Captcha: Local VLM vs Service | 26.11.2026, V100 16 GB, Qwen2.5-VL-7B-Instruct Q4_K_M + mmproj-F16, 200 synthetic CAPTCHAs: distorted text 88/100 (88%), arithmetic 50/50 (100%), "how many figures" grid 15/50 (30%);… |
| [V100-139](results/V100-139.md) | Coded contour: entire package in context | The entire `pypa/packaging` package (20 files, 12,638 lines) in the context of 65,536 tokens, prompt truncated to 80KB (around 19 thousand tokens). Five tasks, fixed 0. Model returns… |
| [V100-14](results/V100-14.md) | 24B in 16 GB: Mistral-Small-3.1-24B AWQ | Mistral Small 24B AWQ in 16 GB does not fit through vLLM. The model was downloaded whole (3 shards, 13.4 GB, all tensors loadable), 1Cat-vLLM 1.5.4 built for sm_70 and has separate… |
| [V100-140](results/V100-140.md) | Q4_0 KV disrupts generation | On Qwen2.5-Coder-7B server with `-ctk q4_0 -ctv q4_0`, it produced incoherent text even for a 45 token prompt: `def add,,b):`, with fragments of quotes and arrows. After switching to… |
| [V100-141](results/V100-141.md) | cuDNN 8 environment for graphics and video models | **Positive.** Positive: cuDNN 8 restores the missing convolution path on sm_70, and all three pipelines run with cuDNN enabled. It removes the engine failure, not the memory ceiling - 720p video still… |
| [V100-142](results/V100-142.md) | VLM card controller: blind to framing | **Mixed.** | Metric | Value | Unit | |---|---|---| | accuracy (80 frames) | 0.85 | fraction | | recall over defects | 0.70 (28/40) | fraction | | false rejects on clean cards | 0/40 | frames | |… |
| [V100-143](results/V100-143.md) | Raw archive: nine of thirteen missing logs recovered | **Mixed.** Nine of the thirteen cards now have archived raw output: V100-29, 40, 43, 45, 46, 47, 48, 50, 51. The files were on the rig all along under suffixed names (`v100_29_pxa.log`,… |
| [V100-144](results/V100-144.md) | Inkling 2 Mini: looped MoE, depth without weight growth | **Mixed.** Mixed — the knob moves the token budget, not the speed: decode sits at 33 tok/s on all three levels, while `high` spends 51% more tokens per answer and is not better than `medium` (7/12… |
| [V100-145](results/V100-145.md) | Gemini 4 26B-A4B in 4 bits: 16-GB sweet spot on Volta | **Mixed.** **Verdict.** Fits entirely and fastest among those measured on this map: prefill 2696.3 ± 94.7 tok/s on pp256, decode 124.09 ± 0.53 tok/s on tg64, peak VRAM 15331 MiB at 8k context,… |
| [V100-146](results/V100-146.md) | CogVideoX-5B: 480p runs to full clip length, 720x480 runs out of memory | **Mixed.** 480p works, and it works to the model's full clip length: 49 frames in 110 s at 12 281 MiB peak, with every frame present on disk and none frozen. 720x480 does not fit: the run died on a… |
| [V100-147](results/V100-147.md) | Cache prefix: equal prompt lengths | At equal prompt length of 4096 tokens, prefix cache provides an 8.25x speedup: without cache, 1179.8 ± 2.0 ms (full prefill of 4096 tokens, 3472 tok/s), repeating the same prefix 143.0 ±… |
| [V100-148](results/V100-148.md) | PXA: Second checkpoint and quality 27B | The second checkpoint PXQN yielded the same quality: MBPP pass@1 **0.625 (25/40)** compared to **0.60 (24/40)** at the V100-29 checkpoint, indicating a difference of one task - noise… |
| [V100-149](results/V100-149.md) | llama-server throughput with ten concurrent clients | **Mixed.** | Configuration | TTFT median | TTFT max | Burst throughput | Decode per client | VRAM | |---|---|---|---|---|---| | 1 client, `-np 1`, 4096 | 491 ± 6 ms | 510 ms | 111 tok/s | 111 tok/s… |
| [V100-150](results/V100-150.md) | 27B PXQN: 8k context and two clients on one 16 GB card | **Mixed.** Mixed. The 8k context per slot fits and a second client does not steal throughput: with `-c 8192 --np 1` each of two clients decodes at 161.4 tok/s, which is 2.3x the single-client… |
| [V100-151](results/V100-151.md) | PXQN vs standard Q4_K_M on a single 27B | The default Q4_K_M of the same Qwen3.8-27B model fully loads on llama.cpp to the card and achieves MBPP pass@1 **0.650 (26/40)** compared to 0.600-0.625 (24-25/40) of two PXQN… |
| [V100-152](results/V100-152.md) | 200 tasks instead of 40: does the difference between checkpoints hold? | On 200 tasks of MBPP, the difference between checkpoints is insignificant: **0.470 (94/200)** for the baseline and **0.495 (99/200)** for Swift-1.5, meaning five tasks out of two hundred… |
| [V100-153](results/V100-153.md) | Reasoning budget on 27B: what thinking buys | **Negative.** MBPP pass@1 is **0.600 (24/40)** in all three modes, so reasoning bought no task at either budget. The cost is 5.88 s per task at budget 512 (3.8x the 1.55 s of no reasoning) and 11.72 s… |
| [V100-154](results/V100-154.md) | Does RPC pay off when it doesn't fit into one card? | **Mixed.** A single V100 16GB cannot fit: `-ngl 99` fails on allocations of 17,923 MiB (`cudaMalloc: out of memory`), and 56 layers out of 65 load (peak 15,563 MiB), but there's no more space for… |
| [V100-155](results/V100-155.md) | PXA 27B: Quality on 8k context | **Positive.** The quality on long prompts did not drop: MBPP pass@1 **0.575 (23/40)** and on short prompts (57 tokens), and when padded to 4,863 and to **5,948 tokens** - exactly 23 out of 40 in all… |
| [V100-156](results/V100-156.md) | How many clients does 27B hold and where does TTFT fail? | One PXA slot handles approximately 100 tok/s of aggregate at any number of clients, so only the queue grows. TTFT (median by repeats, each client requests 128 tokens): 1 client - 297 ms… |
| [V100-157](results/V100-157.md) | Gemma 4 26B-A4B: 32k context and quality on long prompt | 32k context with q8_0 KV fits: rise 34s, peak VRAM 15,217 MiB of 16,144 (reserve 927 MiB). Decode 256 tokens - 101.77 ± 0.50 tok/s (n=3) vs 101.55 ± 0.27 at 8k with the same KV,… |
| [V100-158](results/V100-158.md) | Abliteration and code quality: two builds of one model at the same size and quant | **Positive.** Abliteration did not cost coding quality and did remove refusals. The base build passed 25 of 40 MBPP tasks (pass@1 0.625) at 32.2 tok/s, the abliterated build of identical size and… |
| [V100-159](results/V100-159.md) | 19.87 GB Q5_K_M over GGML_RPC: what the second card adds | **Positive.** Full offload of all 65 layers works in every split tried: the server loads, answers, and V100 VRAM goes from 5,821 MiB (most layers on the second card) to 14,841 MiB (most layers on… |
| [V100-161](results/V100-161.md) | Diff review: 200 real commits, five planted defects each | **Mixed.** The 27B model found 1 178 of 2 000 planted defects at 0.925 precision, with 96 false findings over 400 records. Its recall of 0.589 misses the card's 0.6 criterion by 0.011, and the… |
| [V100-162](results/V100-162.md) | Do generated tests actually kill mutants? | Valid generated tests are at least as sharp as the reference ones (0.963 against 0.918). The problem is yield, not quality: three suites in ten do not even run on correct code, so a… |
| [V100-163](results/V100-163.md) | CWE class by a local 27B: 0.256 exact accuracy, 16 of 22 HIGH risky classes missed | **Negative.** The model named the exact CWE class once in four fragments (31 of 121) and only 7 of 34 times on the MITRE Top 25 classes, so the card's 0.5 bar is missed by half. The failure is… |
| [V100-164](results/V100-164.md) | Coder ranking on 200 tasks: 27B, 30B MoE and DeepSeek-Coder-V2-Lite | The 30B MoE coder wins on both accuracy and throughput. The 27B dense model matches a 14B coder while running three times slower on one card, so it has no place in a code loop here. |
| [V100-166](results/V100-166.md) | Acceptance gate on 200 real fix commits: ruff, mypy, pytest | **Negative.** On 200 real fix commits the model reproduced none of the fixes: 0 of 228 measurable patches matched, 118 patches never applied because the search block did not match the file, and 12… |
| [V100-167](results/V100-167.md) | Secrets in generated code: 120 generations through gitleaks | gitleaks is useless on generated code: it looks for real key formats and the model never writes them. The actual risk is the pattern, not the value - one file in five ships a constant… |
| [V100-168](results/V100-168.md) | Code search: embeddings against embeddings plus a reranker | Keep the reranker on for code search: ten points of recall for one extra pass over twenty candidates is the cheapest quality gain measured in this queue. |
| [V100-169](results/V100-169.md) | Acceptance gate: repository config versus a fixed toolchain | The repository configuration is mandatory (38 fewer false complaints) but not sufficient: a gate over the whole tree rejects any commit to historical code and therefore carries no… |
| [V100-17](results/V100-17.md) | LMDeploy TurboMind: AWQ without forks | **Mixed.** TurboMind runs on sm_70 and decodes at 131.3 ± 0.03 tok/s with prefill at 4754.6 tok/s on a 751-token prompt, VRAM peak 14 769 MiB and a 50-second server start. The quality side is the… |
| [V100-170](results/V100-170.md) | Judge for Russian text: calibrating a local model | The judge is usable as a second signal only: agreement 0.743 is just below the 0.75 bar and it systematically rewards long, coder-style answers over accurate short ones. |
| [V100-171](results/V100-171.md) | Russian text: model and parameter matrix | Take qwen2.5-14b or gemma-3-12b at t=0.3-0.7. Temperature moves the result by at most two points inside a model, while the gap between models reaches 39 points. 30B MoE loses on strict… |
| [V100-171-hard](results/V100-171-hard.md) | hard - Russian instruction following: a hard set the easy one could not separate | **Mixed.** On this card the wall is obedience, not knowledge: every model copies figures almost perfectly (0.92) and refuses correctly (0.86), while almost none notices two mutually exclusive… |
| [V100-172](results/V100-172.md) | Code: models, quantisation and temperature on MBPP | Q4_K_M is the practical choice under 16 GB: higher quants stay inside the noise band while throughput drops two to three times. Temperature 0.3 never hurt by more than 1.7 points. |
| [V100-173](results/V100-173.md) | Code review: models against 200 diffs with planted defects | Only 27B finds logic-level defects. Models of 12-14B see the pattern-like ones (injection, leak) and are blind to boundary, null and race defects, so they cannot replace a reviewer. |
| [V100-174](results/V100-174.md) | Security: static analysers against local models on the same planted defects | Tools do not replace the model: bandit catches every injection and nothing else, semgrep's default Python ruleset found nothing on this corpus, while 27B also covers leaks and logic defects. |
| [V100-175](results/V100-175.md) | Data: extracting Russian document fields into a strict schema | Solved at 12B: extraction into a fixed schema needs no bigger model, and 1000 of 1000 documents came out both valid and exact. |
| [V100-176](results/V100-176.md) | Data: CSV cleaning and aggregation written as code | Writing table code works for mechanical filtering and sorting, and breaks where the output format must be guessed: grouping and date reformatting need an example in the prompt. |
| [V100-177](results/V100-177.md) | Prompt frame: system prompt and few-shot against a bare request | Examples help, the system prompt alone does not: few-shot adds three points over the bare request, while a rubric-only system prompt is slightly worse than no system prompt at all. |
| [V100-178](results/V100-178.md) | Class above SDXL 16GB: Klein 4B, schnell, Z-Image | Part A - SDXL matched with V100-73: 4.99 s vs 5.06 at 30 steps, 1.73 vs 1.78 at 6, peak 13,425 MiB, base is reproducible.** **Part B - schnell on 16 GB yields 15.57 fps at 4 steps… |
| [V100-179](results/V100-179.md) | Client photo, not generation: edit-models | Qwen-Image-Edit 2509 Q4_K_M (13.07 GB) running on V100 16 GB in ComfyUI 0.47 without offloading: 12,568 MB of weights loaded entirely into the card, a frame of 1024x1024 - **380.9 s on… |
| [V100-18](results/V100-18.md) | xllama.cpp: Compression of KV instead of q8 | Compressed KV in xllama.cpp works but is too slow on long context. Build xllama.cpp f9287a9 (fork of llama.cpp April 2026 with TurboQuant/PlanarQuant/IsoQuant/TriAttention), CUDA… |
| [V100-180](results/V100-180.md) | Order specifications: TZ, formats, and acceptance of a set | Package "5 Frames + 7 Slides" completed in 92 seconds of machine time: 5 SDXL frames at 9.0-12.2 sec each (768x1024, upscaled to 900x1200 Lanczos + unsharp), 7 slides laid out using PIL,… |
| [V100-181](results/V100-181.md) | FLUX on 16GB: ComfyUI and GGUF instead of fp8 | FLUX.1-schnell Q4_K_S with 16 GB runs through ComfyUI 0.47 only with disabled cuDNN - without this all frames are counted, but VAE-decoder falls and PNG does not appear at all (52 errors… |
| [V100-182](results/V100-182.md) | Printing without SUPIR: refiner and UltraSharp, ΔE per item | Average ΔE passed the product mask threshold, tail did not. 10 frames 640 px, upscale x4 to 2560: Real-ESRGAN x4plus - ΔE 1.96 (p95 4.54, max 36.6), 4x-UltraSharp - 1.54 (p95 3.58, max… |
| [V100-183](results/V100-183.md) | Product 1:1: composite by mask over edit | Composite preserves item exactly: dE at **0.00** mask and SSIM **0.999-1.000** across all 6 frames, while editing itself gave dE of 13.8-39.2 and SSIM of 0.48-0.51. Takes **31-33 ms**… |
| [V100-184](results/V100-184.md) | Final block table: which model for which task | Eight tasks are consolidated into a single table at the end of this card. The ceiling on this V100 holds SDXL: 4.99 s per frame at 1024 resolution with 30 steps and 2/5 precision text.… |
| [V100-185](results/V100-185.md) | Final batch: 8 SKUs of 6 seeds each, SDXL 832x1216 | 48 frames in 272.6 seconds, average 5.07 seconds per frame (4.99-5.12, p95 5.11), that's 710 frames per hour at 832x1216; peak VRAM 12,253 MiB, server load 12.0s. No metadata in any file… |
| [V100-186](results/V100-186.md) | Accurate mask instead of grabCut: BiRefNet on 10 client frames | BiRefNet on V100 processes a frame in 0.17s compared to 19.46s for grabCut, making it 115 times faster (grabCut: 3.6-38.6s, BiRefNet: 0.13-0.15s). Model loading takes 5.0s. Masks differ:… |
| [V100-187](results/V100-187.md) | Klein img2img with mask: background from Klein, product from source | Klein does not preserve: SSIM to source 0.265 on white, -0.081 on interior, 0.377 on flat-lee (recalculation using saved PNG 02.12 19:05 gave the same numbers). White background 599.6 s… |
| [V100-20](results/V100-20.md) | fni8: int8 dp4a for DiT | Rejected along with V100-22: This is the same family of packages fni8 (int8 dp4a for DiT in ComfyUI). The author himself writes that the acceleration was measured on a CMP 100-210 park… |
| [V100-21](results/V100-21.md) | Tachyon, Ninfer, Lapilli | **Negative.** Tachyon builds for Volta but does not know any of our models, and NInfer waits for its own weight format, so none of the three engines can be benchmarked against patched llama.cpp on… |
| [V100-22](results/V100-22.md) | FN8 for LLM: int8 dp4a instead of tensor cores | Rejected based on author documentation. fni8 (jajmangold/fni8, ComfyUI-fni8 package) is an int8 dp4a path through CUDA cores designed for cards with **truncated fp16 tensor cores**: CMP… |
| [V100-25](results/V100-25.md) | CUDA graphs for musical pipeline | **Negative.** CUDA graphs cover only 7 % of the wall clock in the music pipeline: the scheduling loop and the audio decode step cannot be captured, so the capture removes nothing worth measuring. |
| [V100-26](results/V100-26.md) | Matrix of build flags for llama.cpp under Volta | Matrix of build flags verified earlier (CUDA 12.0, build llama.cpp b7743fbfd8, model 14B Q4_K, llama-bench pp512/tg128, median of three runs). Result: None of the flags suggested by… |
| [V100-28](results/V100-28.md) | V100-LLM: pre-built presets for 16 GB | Rejected: No engine in the release. Checked GitHub API for Abdelhayali/V100-LLM repository, tag v1.3.0 - two assets: `LocalAI-Bridge-Desktop.exe` (8 MB) and `LocalAI-Bridge-V100.apk` (2… |
| [V100-29](results/V100-29.md) | PXA 4.0 engine: a 27B model on a 16 GB card | **Positive.** The first configuration that puts a 27B dense model fully on the card and still decodes faster than the 30B MoE with CPU offload. Stock llama.cpp cannot read the PXQN4 file — the PXA… |
| [V100-30](results/V100-30.md) | FA2-D256 in llama.cpp | Declined based on the criterion of the card: "Do we have a model with head_dim 256 and do we need a context greater than 64k?" Answer - no and no. What was checked in fact: - Models with… |
| [V100-31](results/V100-31.md) | One 27B model across V100 and 4060 Ti: pipeline split works, and costs 25-40 % | **Mixed.** A layer split across two machines is possible on this hardware without vLLM: rebuild llama.cpp with `GGML_RPC`, run `ggml-rpc-server` on the Windows PC, and the guest's `llama-server… |
| [V100-32](results/V100-32.md) | Prepared sm_70-weights with Hugging Face | **Negative.** The published sm_70 weight bundles are 27B-class files built for 32 GB cards; they do not fit the 16 GB V100, and the PCIe-hosted variants cannot be measured on this rig. |
| [V100-38](results/V100-38.md) | ACE-Step 4B and work alongside SDXL | **Mixed.** **Verdict.** Test 25.11:** `music-studio` service starts, stops `imgd` (no coexistence in fact, despite the description claiming "coexists with SDXL"), loads weights and crashes on… |
| [V100-40](results/V100-40.md) | ik_llama.cpp vs upstream llama.cpp on V100 | **Negative.** The advertised 2.2x does not reproduce: prefill on the fork is about half of upstream (843–890 vs 1638–1779 tok/s) and decode is only 4% better with flash attention (73.53 vs 70.92). On… |
| [V100-41](results/V100-41.md) | GPT-OSS-20B MXFP4 on a 16 GB Volta card | **Positive.** With every layer on the GPU the model needs 11,261 MiB of the 16,144 MiB card and decodes at 158.94 ± 0.86 tok/s, with prefill of 1514.50 ± 41.96 tok/s at a 128-token prompt. Pushing… |
| [V100-42](results/V100-42.md) | MoE experts in system RAM: -ncmoe on V100 16 GB | **Positive.** Yes: 8 expert layers on CPU is the entry threshold, and every extra layer costs both prefill and decode roughly linearly. At 8 layers a 17.3 GB model — 1.3 GB larger than the card —… |
| [V100-43](results/V100-43.md) | llama-server as the working server: prefix cache and batching | **Positive.** Prefix caching works and is the main reason to run llama-server for agent workloads: prompt processing drops from 845 ms to 89 ms (9.5x), round trip from 1.18 s to 0.39 s. |
| [V100-44](results/V100-44.md) | NVFP4 on sm_70: 4-bit float in 16 GB | Works on sm_70. vLLM 1.5.4 (`--quantization modelopt_fp4`) boosted Ornith-1.5-9B-NVFP4 on V100: 14 133 MiB VRAM, decode **86.7-86.8 tok/s** (first request 83.0), code is correct.… |
| [V100-45](results/V100-45.md) | Qwen3-Coder-30B-A3B as a coding writer on 16 GB | **Positive.** Working configuration is `-ngl 99 -ncmoe 8 -c 4096`. An 8192-token context needs more VRAM (compute buffer allocation fails), so long files require either 12 CPU layers or a smaller context. |
| [V100-46](results/V100-46.md) | Tool calling: a five-task battery instead of one request | **Mixed.** Argument formatting is not the problem: 0 malformed JSON and 0 repeated identical calls across 24 tool calls. Task success is: 2/5 for Qwen2.5-7B-Instruct and Qwen3-30B-A3B, 0/5 for… |
| [V100-47](results/V100-47.md) | DeepSeek-Coder-V2-Lite 16B MoE: the fastest decode on V100 | **Positive.** Best decode measured on this card by a wide margin: 183.6 tok/s with 2250 tok/s prefill, working configuration `-ngl 99 -fa 0`. Flash attention must be off — it is 160x slower on this… |
| [V100-48](results/V100-48.md) | FIM autocomplete in the editor via llama-server /infill | **Mixed.** FIM works and is fast enough to type ahead of a human. Latency is unstable (126 ms to 1.5 s on the same prompt) — the old build's slot handling is the suspect; a single slot with… |
| [V100-49](results/V100-49.md) | Embeddings for code search with bge-m3 on V100 | **Mixed.** Mixed: recall@5 of 0.767 with 46x less context than reading ten whole files, but near-duplicate kernels are confused, so a reranker on top of the same index is the next step. |
| [V100-50](results/V100-50.md) | Speculative decoding for code generation | **Negative.** Not reproducible. The first run on build 51831d4 showed +21% on a 7B target, but on master af5c583 with the same pair the gain is gone: base 105.5 / 111.9 / 113.0 tok/s versus 102.6 /… |
| [V100-51](results/V100-51.md) | 32k context for a 30B MoE on 16 GB | **Mixed.** 32k is reachable only with compressed KV plus offloaded experts: `-c 32768 -ctk q8_0 -ctv q8_0 -ncmoe 16` gives 25 tok/s. Without compression the same window needs 24+ CPU layers and… |
| [V100-52](results/V100-52.md) | Local edit → test → fix loop | **Positive.** The loop closes locally in 15 seconds per iteration, which makes unattended refactoring and test-fixing practical. A dense 32B on the same card would run at 3 tok/s and be unusable for this. |
| [V100-53](results/V100-53.md) | Cache prefix: equal comparison at equal prompt length | **Positive.** | Window, tokens | No cache | Repeat (cache) | Tail edit | Gain | |---|---|---|---|---| | 2053 | 575.0 ± 1.6 ms | 77.4 ± 1.0 ms | 80.0 ± 2.3 ms | 7.4x | | 6142 | 1916.2 ± 3.4 ms | 208.5… |
| [V100-54](results/V100-54.md) | Volt-forever: Honest native base with included cuDNN | Partially: cuDNN-on is not available on our stack. torch 2.10.0+cu128 with cuDNN 9 on convolution reports `GET was unable to find an engine to execute this computation`, cuDNN version is… |
| [V100-55](results/V100-55.md) | There is no 20-layer limit: the ceiling is one device buffer of weights | **Positive.** 52 of 64 layers load and run: prefill rises from 67.2 tok/s at 20 layers to 147.9 tok/s at 52 (x2.2), decode from 3.9 to 9.6 tok/s (x2.5), with peak VRAM 15659 of 16144 MiB (97 %).… |
| [V100-56](results/V100-56.md) | 32k with q8_0 KV and 64k with q4_0 KV on a 7B model | **Positive.** Both settings work: 32k with q8_0 and 64k with q4_0 KV fit on one 16 GB card, and decode stays at 126 tok/s at either context length. Compressed KV is what makes 64k possible at all; the… |
| [V100-57](results/V100-57.md) | Q8_0 KV: Confirm double decoding or attribute to noise | **Negative.** A q8_0 KV cache does not double decode speed: it comes out slightly slower than the f16 baseline at p512/n128, so the card premise is refuted rather than confirmed. |
| [V100-58](results/V100-58.md) | Throughput, batching, quality | **Mixed.** Two runs, both taken with the same server flags on the same card. Eight concurrent clients produce 702.2 and 714.8 aggregate tok/s, so the batching gain is real and repeatable. A single… |
| [V100-60](results/V100-60.md) | Gather all eight patches on their base commit. | All eight patches applied to 79e2e74 (HEAD 70782b2), but the claimed +34-45% improvement is not reproducible - decode tg64 67.8 tok/s vs 70.93 in upstream build b1b770d (-4.4%), prefill… |
| [V100-61](results/V100-61.md) | GQA to MHA expansion: nothing in the pipeline can carry it | Unstated is the honest label here: the check had no carrier, which is not the same as "the effect does not exist". The kernel-level 7.2x from V100-19 stands and is untouched by this card. |
| [V100-62](results/V100-62.md) | 720p with VAE tiling: check the frames, not the exit code | **Mixed.** 720p with VAE tiling is viable — no tile seams at 1280×704 / 97 frames on 13.55 GiB. The weak point is not tiling but overall softness and blown highlights at 30 steps with the 5B model;… |
| [V100-63](results/V100-63.md) | Model load time is 1.5 s warm, 12.7 s cold: the "3 s" figure is whole-process start-up | **Positive.** A 7B Q4 model in llama.cpp spends **1.52 s** loading weights from a warm page cache and **12.7-12.9 s** from a cold one; the rest of the "3 s start" is process initialisation and the… |
| [V100-64](results/V100-64.md) | Snapshot of stack: offline installation on clean VM | **Negative.** No: snapshot does not raise the stack without a network. In cache, there are 12 wheels for 2.3 GB, covering 8 lines out of 302 in full freeze (2.6%) and 15 out of 45 in… |
| [V100-65](results/V100-65.md) | Batch size does not change prefill at 8k or 16k | **Negative.** On this card, in llama.cpp, `n_batch` between 512 and 4096 changes nothing measurable at 8k or 16k: prefill sits at 2649 tok/s at 8k and 1898 tok/s at 16k across the whole range, and… |
| [V100-66](results/V100-66.md) | Quality over speed: MBPP pass@1 on 16 GB models | **Mixed.** Reasoning mode costs 6x the time and 37 points of pass@1 unless it is disabled; with thinking off the 30B MoE reaches 0.60 on 40 tasks but 0.50 on 200, level with the 16B dense model at… |
| [V100-67](results/V100-67.md) | 16 GB: Q4_K_M - 128 bits, Q5_K_M - 128 bits, Q6_K - 128 bits, Q8 - 128 bits | All four quanta scanned, quality is even.** | Quant | Size | VRAM | Prefill pp128 | Decode tg32 | MBPP pass@1 | |---|---|---|---|---|---| | Q4_K_M | 4.68 GB | ~5 GB | 3304 (pp512) |… |
| [V100-68](results/V100-68.md) | Speculation on 30B MoE: Draft 0.5B vs Qwen3-Coder | **Negative.** Speculation on the 30B MoE does not pay: 36 tok/s with the 0.5B draft against 75 tok/s without it, because the draft evicts layers of the target model from VRAM. |
| [V100-69](results/V100-69.md) | Special dec without second model | **Negative.** Neither ngram-simple nor a draft model helps here: ngram lands 3 % slower and the draft 19 % slower, so the card closes without a usable configuration. |
| [V100-70](results/V100-70.md) | Re-rank surface search by code | The reranker works and separates trash confidently.** bge-reranker-v2-m3 (568M, fp16) took **6.9 s** to launch on V100 and occupied **1092 MiB** VRAM - fits alongside the working LLM, no… |
| [V100-71](results/V100-71.md) | The cost of 1M tokens on your own hardware is | **Mixed.** **Verdict.** Cost of 1M output tokens on own hardware.** Power consumption measured via `nvidia-smi power.draw`: idle **20.7-46.6 W**, under load (7B, 65% utilization) **159.0 W**, peak… |
| [V100-72](results/V100-72.md) | Agent with four tools and an error on the first call | 1 of 3 scenarios.** Three tasks, four tools, the first call `get_time` was intentionally broken (server responded with `unknown argument 'location'; the only valid argument is 'city'`.… |
| [V100-73](results/V100-73.md) | Goods cards per hour: image generation throughput | **Positive.** At 768 px the card renders one image in 1.7 s, about 2100 per hour; at 1024 px it runs out of memory. Measured on DreamShaperXL-Turbo (6 steps, guidance 1.5, fp16) through diffusers from… |
| [V100-74](results/V100-74.md) | Olala-v1.0-mini-7A1B: a fork loads the 7B MoE, but the output is degenerate | **Negative.** The model loads and decodes at 43.5 tok/s with 6.6 GB resident, but no probe produced usable text, on GPU or CPU. The card's bar - pass@1 >= 0.55 at >= 140 tok/s - is not met on either… |
| [V100-75](results/V100-75.md) | GLM-4.7-Flash-30B-A3B IQ4_XS: fresh 30B MoE | **Negative.** The build is defective: it decodes at 59.5 tok/s but emits "GGGG" into the reasoning channel, so the output cannot be used and the card is rejected rather than re-measured. |
| [V100-76](results/V100-76.md) | Ternary-Bonsai-2-27B: a 27B model in 5.95 GB, engine decides | On the PrismML runtime the ternary path works: prefill **815.88 +/- 11.60 tok/s** at pp256, decode **67.13 +/- 0.08 tok/s** at tg64, server at **7 041 MiB**, and **MBPP pass@1 0.55… |
| [V100-77](results/V100-77.md) | Raon-1-nano MTP: multi-token prediction without a draft model | **Negative.** The MTP head is dead weight in this engine: it loads but is never executed, no speculative counters appear in server responses, and decode never improves. Two clean-card series: 93.28 vs… |
| [V100-78](results/V100-78.md) | Fast averages: Nemotron-Bolt-E4B and SenseNova-Loop-9B | Nemotron-Bolt-E4B: Decode 109.56 ± 0.29 tok/s, Prefill 7274 tok/s on pp512, VRAM 4011 MiB, Format 5/5, Volume 2/2, RAG 3/3, Honesty 3/3. SenseNova-Loop-9B: Same quality level (5/5, 2/2,… |
| [V100-79](results/V100-79.md) | llama.cpp v1.0.0 vs build 51831d47: MoE prefill regression, dense unchanged | **Mixed.** On the dense 7B the two builds are indistinguishable: every point differs by 0.3 % or less, which is inside the ±stdev. On the 16B MoE (`deepseek2`) prefill collapses with v1.0.0 at… |
| [V100-80](results/V100-80.md) | Inkling-2-Mini 26B/3.4B Q3 on sm_70: NaN check | **Positive.** Usable: a 26B MoE at 13.6 GB answers correctly on a 16 GB Volta card at about 29 tok/s, provided the client allows a long thinking budget and reads `reasoning_content` as part of the stream. |
| [V100-81](results/V100-81.md) | MOE cache experts in RAM instead of `-ncmoe` | Experts cache on sm_70 is not profitable: it doesn't fit on the card with `-ncmoe 8`, and when it fits (with `-ncmoe 12`), it loses to the current scheme. Qwen3-Coder-30B-A3B Q4_K_M,… |
| [V100-82](results/V100-82.md) | 262K context on a single 16 GB card | **Positive.** Yes for a small model: 262k fits on 16 GB with quantised KV. The ceiling is set by model size, not by the card: 0.5–1B reaches 262k, a dense 7B is realistic at 64k, and a 30B MoE at 8–16k. |
| [V100-83](results/V100-83.md) | Strata-V100: third engine for verification | Run Coder IQ1_M (25.11.2026, VM 200, V100-SXM2-16GB). | Check | Result | |---|---| | Start Model | Experts 23.42 GiB in RAM (3.86 GiB/s), expert cache 4134 slots / 7.87 GiB VRAM,… |
| [V100-84](results/V100-84.md) | QWEN38-MTP flags from the recipe | The MTP flag is present in the build (`--spec-type draft-mtp` in build129), but there's nothing to test it on: the only Qwen3.8-27B on disk is a third-party quantum `pxqn-onecard` (13.57… |
| [V100-85](results/V100-85.md) | Xing4.0-29B-A4B in IQ2_M | **Negative.** Negative. The 2-bit quant does what it promises on memory - a 29B MoE resident in 16 GB at 71 tok/s decode - but code quality lands at 0.425, below the card's 0.55 bar and below even a… |
| [V100-86](results/V100-86.md) | v100-llm-kit: prebuilt SM70 binaries vs our own build | **Mixed.** Mixed: prefill 16 % faster with the shipped sm_70 binaries, decode identical. Worth taking for long prompts (document analysis, repository context); not a reason to migrate a… |
| [V100-87](results/V100-87.md) | Marlin_v100: INT4-cores Marlin on sm_70 | Workspace assembled: BUILD_RC=0 in 3368 s (56 min), `_C.abi3.so` 509 MB and `_moe_C.abi3.so` 447 MB, loading on sm_70, `torch.ops._C.marlin_gemm` in place. Dense class matrix: 12/12… |
| [V100-88](results/V100-88.md) | Volta flash-attention path is 5% slower than Triton in vLLM on sm_70 | **Negative.** On this card and this engine the reachable Volta flash-attention path is 5% slower than Triton for prefill, at both 8k and 16k. The +580% claim is not reproduced and not even matched:… |
| [V100-89](results/V100-89.md) | colibri: a three-tier expert engine, slower than llama.cpp here | The engine builds and runs on Volta: the server holds **8 529 MiB**, resident weights load in 5.2 s, and decode lands at **16.2 and 16.6 tok/s** on the two warm runs (mean over three… |
| [V100-90](results/V100-90.md) | FlashQLA-SM70: Gated DeltaNet | The V100 core executes and is accurate with a maximum deviation from the reference cycle of 0.0 on the form 1x512x2hx4kvxd128, time 0.5 ms compared to 575 ms for the Python cycle (1099x… |
| [V100-91](results/V100-91.md) | Recheck sm70-attn with head_dim 256 | **Positive.** Prefill, tokens per second: | Context | Fork `sm70-attn` 5e11845 | Our build dbaf582 | Delta | |---|---|---|---| | 8k | **1279.4** | 1178.9 | +8.5 % | | 16k | **1224.6** | 1100.9 | +11.2… |
| [V100-92](results/V100-92.md) | Fused dequantization of quantized KV | A/B on one model (27B IQ3_S, 10.95 GiB, fits entirely) and the same flags (`-p 8192 -n 8 -ctk q8_0 -ctv q8_0 -r 1`): base build129 gives **799.82** tokens/sec prefilling, PR #31802 (HEAD… |
| [V100-93](results/V100-93.md) | Two-machine pipeline: V100 writes, 4060 Ti reviews | **Negative.** 20 tasks per mode, the same task set: | Metric | (a) both stages on the V100 | (b) writer + separate reviewer | |---|---|---| | Total | **26.52 s** (1.33 s/task) | **108.47 s** (5.42… |
| [V100-94](results/V100-94.md) | Images on 4060 Ti, code on V100 | **Mixed.** Mixed: the 4060 Ti reaches 1885 images per hour on the turbo preset and 519 at 30 steps, but it is slower than the V100 in all three modes, so moving the factory would not speed… |
| [V100-95](results/V100-95.md) | What a 4060 Ti can do that a V100 cannot | **Mixed.** Mixed: the desktop card pre-fills faster at mid context and equals the V100 at 8.5k tokens, but decodes 1.9x slower, so no tested task finishes sooner on it. Inference stays on the V100;… |
| [V100-97](results/V100-97.md) | Batch half-and-half: 20 tasks for both cards | **Mixed.** Criterion 1.5x passed only on 14B: distributing 12 tasks on V100 and 8 on PC yields 1.53x compared to one V100 (20.46 → 13.38 s, n=3), on 7B it's 1.43x (10.62 → 7.43 s, n=2). Quality… |
| [V100-98](results/V100-98.md) | Llama.cpp RPC: one model on two cards | **Mixed.** 27.11.2026, llama.cpp b12811 (00d5c142c, ready binaries ubuntu-cuda-12.8), Qwen3-30B-A3B Q4_K_M 17.28 GB (does not fit in 16 GB of one card). Split V100 + 4060 Ti via `--rpc` (`-dev… |
| [V100-99](results/V100-99.md) | Prompt-expander: LLM writes prompt for photographer | The hypothesis was partially confirmed, and the solution depends on the prompt length. 20 product positions via vikhr-nemo-12b: valid JSON 20/20, all three keys 20/20, English without… |
| [background-swap-three-methods](results/background-swap-three-methods.md) | background-swap-three-methods | **Positive.** Positive for the catalogue path: the deterministic white background wins on untouchable product pixels and cost, while img2img and inpainting stay for interior scenes where a prompt… |
| [code-loop-agentic](results/code-loop-agentic.md) | code-loop-agentic | **Negative.** Feedback is not the bottleneck: 0 of 8 with four iterations each, every patch syntactically valid and every one wrong, because the fixes need coordinated changes across files that the… |
| [code-loop-real-fixes](results/code-loop-real-fixes.md) | code-loop-real-fixes | **Negative.** Single-shot repair of real bugs with 12B models does not work: 0 of 18, though every patch was valid and safe. What does work in the same harness is retrieval (82.5 % recall@5 by file)… |
| [code-loop-whole-package](results/code-loop-whole-package.md) | code-loop-whole-package | **Negative.** Whole-package context does not rescue a 7B model: 0 of 5, and most returned files were unchanged. The useful outcome is the side finding that q4_0 KV corrupts generation while q8_0 does not. |
| [cudnn8-unblocks-graphics](results/cudnn8-unblocks-graphics.md) | cudnn8-unblocks-graphics | **Positive.** Switching to cuDNN 8 is the fix for fp16 convolutions on sm_70: all three tasks run, 480p video included; 720p still runs out of memory, so on this card the limit is memory, not the build. |
| [gpu-unlock-baseline](results/gpu-unlock-baseline.md) | gpu-unlock-baseline | Baseline only: the stock card was measured and the unlock was deliberately not installed, so this note answers "what we have now", not "what the unlock gives". No pass/fail is claimed. |
| [iclight-color-drift](results/iclight-color-drift.md) | iclight-color-drift | **Mixed.** Unsuitable for the catalogue: ΔE 24-37 against a threshold of 5-10. |
| [image-quality-checker](results/image-quality-checker.md) | image-quality-checker | **Negative.** The library is not printable: 0.1 % reaches A4 and 99.8 % is under 768 px, so upscaling is mandatory; the clipping flag is unusable, with 93.5 % false positives on flower close-ups. |
| [inkling-2-mini-loop-cycles](results/inkling-2-mini-loop-cycles.md) | inkling-2-mini-loop-cycles | Reasoning depth does not pay for short tasks: pass@1 stays flat at 0.475-0.525 across all three levels (spread ±0.15 at 95 %), while the high level doubles mean time per task (36.7 s vs… |
| [lora-monstera-no-benefit](results/lora-monstera-no-benefit.md) | lora-monstera-no-benefit | **Negative.** Training ran to completion on 30 monstera images and changed nothing visible in the product shots, so this LoRA is not worth keeping; the same budget is better spent on reference images… |
| [nemotron-bolt-e4b-fast-honest](results/nemotron-bolt-e4b-fast-honest.md) | nemotron-bolt-e4b-fast-honest | **Positive.** Positive with a caveat: the model reaches 113 tok/s and answers honestly on the tested questions, so it qualifies as the fast working model; SenseNova is blocked outright by the engine. |
| [olala-mini-unblocked-slow](results/olala-mini-unblocked-slow.md) | olala-mini-unblocked-slow | **Negative.** Negative against the card's own bar: the model can be made to run on the fork, but the throughput it reaches is far below the 140 tok/s criterion, so the MoE shape bought memory headroom… |
| [print-from-640-library](results/print-from-640-library.md) | print-from-640-library | **Mixed.** A4 at 310 dpi is print-ready after one x4 pass at 0.7 s per card; A3 is not (219 dpi) and needs a second tiled ESRGAN pass, which doubles sharpness on the same output size but costs… |
| [product-background-swap](results/product-background-swap.md) | product-background-swap | **Mixed.** Backgrounds can be replaced, the product cannot: product SSIM reaches 0.851 with depth conditioning while contour SSIM stays at 0.701, and the eye confirms redrawn petals and centres.… |
| [rag-nemotron-vs-vikhr](results/rag-nemotron-vs-vikhr.md) | rag-nemotron-vs-vikhr | **Negative.** Negative for the RAG role: Nemotron is twice as fast but three times more often wrong against the local vikhr model, so for customer-facing retrieval it loses on accuracy. |
| [shop-assistant-similar-products](results/shop-assistant-similar-products.md) | shop-assistant-similar-products | **Mixed.** Retrieval is fine and first choice is not: the right variant is in the top five 90 % of the time but first only 15 %, so the assistant must list the varieties instead of picking one,… |
| [ternary-bonsai-27b](results/ternary-bonsai-27b.md) | ternary-bonsai-27b | Mixed: the ternary 27B does run here and holds 6.8 GB, but the throughput it reaches decides whether the trade is worth it for the shop - see the measurement above. |
| [upscale-for-print](results/upscale-for-print.md) | Upscaling for print: ESRGAN vs UltraSharp, SUPIR blocked by the channel | **Mixed.** | Method | Time | Peak VRAM | Sharpness at 2560 | delta-E mean | delta-E max | |---|---|---|---|---|---| | LANCZOS (base) | 0,1 s | - | - | - | - | | Real-ESRGAN x4plus | 0,9 s | 2 722… |
| [video-cogvideox-blocked](results/video-cogvideox-blocked.md) | video-cogvideox-blocked | **Negative.** With cuDNN 9 video is blocked by the build, not by the model: fp16 convolutions find no engine on sm_70, and without cuDNN the VAE asks 17.8 GiB. With cuDNN 8 it runs - see V100-146. |
| [vlm-card-controller-fails](results/vlm-card-controller-fails.md) | vlm-card-controller-fails | **Negative.** Negative: the 3B VLM accepted every card it was shown, good and bad alike, so as a controller it carries no signal - a human or a mechanical check still has to do the deciding. |

## Follow-ups in progress

The cards above each name what their numbers cannot support. Those gaps are already scheduled — one
re-run per gap, on the same card, with the same engine. Nothing here is a new idea: every line either
confirms a published number or corrects it.

**Results will be published as they land** — the affected card is rewritten and this table loses the row.
Until then the caveat stands, and a table row is not a substitute for a measurement.

| Follow-up | Card it closes | What is being re-measured | Est. |
|---|---|---|---|
| V100-53 | V100-11 | repeat the prefix-cache comparison at equal prompt length | 1.5 h |
| V100-54 | V100-27 | native baseline with cuDNN enabled | 1.5 h |
| V100-56 | V100-02 | measure the 32k point and try q4_0 KV at 64k | 2 h |
| V100-57 | V100-02 | repeat the q8_0 decode comparison with restarts between modes | 1.5 h |
| V100-58 | V100-12 | batching at 1/4/8 clients, aggregate throughput, answer quality | 4 h |
| V100-59 | V100-24 | repeat DRY on a model that actually loops | 2 h |
| V100-60 | V100-16 | build all eight volta-fa patches on their base commit | 5 h |
| V100-61 | V100-19 | end-to-end pipeline timing, script preserved | 2 h |
| V100-62 | V100-36 | inspect the tiled 720p frames instead of trusting the exit code | 2 h |
| V100-64 | V100-15 | offline restore of the snapshot on a clean VM | 3 h |
| V100-65 | V100-10 | prefill at 8k and 16k, and record num_batch=4096 | 1 h |
| V100-29b | V100-29 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-40b | V100-40 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-41b | V100-41 | 32k context fit and answer quality on the full-offload baseline | 2 h |
| V100-42b | V100-42 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-43b | V100-43 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-45b | V100-45 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-47b | V100-47 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-48b | V100-48 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-49c | V100-49 | reranker over the same index, and a Python corpus | 2 h |
| V100-50b | V100-50 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-51b | V100-51 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-52b | V100-52 | re-measure and archive the raw output; the original run was not archived | 1 h |
| V100-169 | V100-166 | re-run the acceptance gate with the repository's own ruff/mypy configuration and a per-commit toolchain | 2 h |

Total queued: **24** re-runs, roughly 41.5 h of GPU time.

## How to read this

`tok/s` is generated tokens per second, `prefill` is prompt processing. Where a number depends on
conditions — cold vs warm start, KV cache type, batch size, VRAM headroom — the condition is stated in the
card, not hidden in a footnote. A card that says "not worth it" is a result, not a failure.

## Why publish the negative ones

Several cards kill popular advice: the Volta FlashAttention patches promised +34–45 % and delivered +7.4 %;
64k context does not fit a 14B model in 16 GB at any KV precision; the DRY sampler fixed nothing because this
model does not loop; a dense 32B runs at 3.0 tok/s where a 30B MoE runs at 24.5; and a CUDA 13 compatibility
layer is 11x slower than the native path it replaces. Reproducing a disappointment costs hours — reading about
it costs a minute.

Corrections are welcome: if a number does not reproduce on your card, open an issue with the command and the
output. The card will be changed, not defended.

## Related repositories

| Repository | What it adds |
|---|---|
| [onprem-llm-closed-loop](https://github.com/eightpaws/onprem-llm-closed-loop) | the same 16 GB card in an air-gapped stand: isolation verified by a script, not by a promise |
| [it-infra-audit-kit](https://github.com/eightpaws/it-infra-audit-kit) | read-only audit of Active Directory, Proxmox and backups, with risk levels |
| [eightpaws](https://github.com/eightpaws) | profile: what else is published and where |

This repository is the measurement layer: every number sits in a card with its command and its raw output.

## License

- Text, tables and measurement data: **CC BY 4.0** (`LICENSE`) — reuse with attribution.
- Code in `tools/`, `projects/` and snippets inside cards: **MIT** (`LICENSE-CODE`).

## Contributing

A number that does not reproduce is a useful report. Open a [measurement correction](https://github.com/eightpaws/v100-field-notes/issues/new?template=measurement_correction.yml) with your command and raw output; the card will be changed, not defended. What a card must contain is described in [CONTRIBUTING.md](CONTRIBUTING.md).
