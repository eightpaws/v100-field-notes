# Tesla V100 (sm_70) — measured results

Field notes from one **Tesla V100-SXM2 16 GB** running inside a Proxmox VM (24 vCPU, 94 GiB RAM).
Every number below was measured on the card, not copied from a project README. Negative results are
published on purpose: they are the expensive part of anyone's time.

Closed experiments: **206** - 44 positive, 72 mixed, 57 negative, 33 without a stated type. Follow-ups queued: **24** - each card names the re-run that closes its caveat, and the results are published here as they land.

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
| [V100-10](results/V100-10.md) | <!-- curated: hand-polished, do not overwrite --> | **Set num_batch=2048 explicitly on a V100 — it is ×3 over 128 and +31 % over the Ollama default, and the default is the main reason the card looks slow in off-the-shelf setups. The penalty…** |
| [V100-16](results/V100-16.md) | <!-- curated: hand-polished, do not overwrite --> | **The promised +34–45 % is not there: +7.4 % on decode and +2.6 % on prefill, and most of that is FlashAttention itself (+8.7 % on decode), not the Volta patches. Moving off Ollama for 7 %…** |
| [V100-19](results/V100-19.md) | <!-- curated: hand-polished, do not overwrite --> | **Check the attention path before blaming the pipeline: on sm_70 a GQA model can run 7x slower with no error message, and the same shape then OOMs at 8192 tokens. Expanding K/V to MHA…** |
| [V100-27](results/V100-27.md) | <!-- curated: hand-polished, do not overwrite --> | **The layer does what it says at the compatibility level: it runs code compiled without Volta, and it is worth keeping for exactly one situation — software released only for CUDA 13 with…** |
| [V100-12](results/V100-12.md) | <!-- curated: hand-polished, do not overwrite --> | **The fork runs: a real modern serving stack on Volta, roughly a quarter behind llama.cpp on 7B GGUF, with an OpenAI API and batching model that llama.cpp does not give you. Two pitfalls…** |
| [V100-02](results/V100-02.md) | <!-- curated: hand-polished, do not overwrite --> | **Quantizing the KV cache to q8_0 buys 2.75 GiB at 32k context - 12.16 GiB used instead of 14.97 - for about 2.5 % prefill and 4.3 % decode, so 32k is reachable for a 14B model on a 16 GB…** |
| [V100-11](results/V100-11.md) | <!-- curated: hand-polished, do not overwrite --> | **Enable the prefix cache in llama-server — it is the cheap win, and it is the only one of the two that survives a tail edit (95 ms instead of re-prefilling 1697 tokens). Ollama reuses the…** |
| [V100-24](results/V100-24.md) | <!-- curated: hand-polished, do not overwrite --> | **The DRY penalty did not reproduce here: qwen2.5-coder-14b does not loop on Russian tasks at temperature=0, so there is nothing for it to fix, and it costs about 3 % of decode speed. Keep…** |
| [V100-36](results/V100-36.md) | <!-- curated: hand-polished, do not overwrite --> | **RAM was never the ceiling: process RSS sat at 41.6 GB across every clip length while VRAM moved 12.7→13.0 GB. The wall is the 16 GB card. Without tricks: 12 s at 480p, or 6 s at 720p…** |
| [V100-37](results/V100-37.md) | <!-- curated: hand-polished, do not overwrite --> | **System RAM is not the wall: with 94 GiB the dense 32B still decodes at 3.9 tok/s and the 30B MoE at 31.5 tok/s, so on 16 GB load a 30B MoE or stay at 14B dense; dense 30B+ is not worth…** |
| [V100-39](results/V100-39.md) | <!-- curated: hand-polished, do not overwrite --> | **A warm page cache changes the picture by an order of magnitude: 22.4 s cold against 3.2 s warm for llama.cpp, and 0.197 s for the repeated Ollama call with the whole prefix coming from…** |
| [V100-15](results/V100-15.md) | <!-- curated: hand-polished, do not overwrite --> | **Freeze the stack and keep the wheels on disk — the failure mode here is silent, and after CUDA 13 / PyTorch 2.15 the only way back is a source build. Rule for this card: update nothing…** |
| [4060ti-capabilities-vs-v100](results/4060ti-capabilities-vs-v100.md) | <!-- curated: do not overwrite --> | **The split is clean and measured: the 4060 Ti is the card that can train QLoRA at 398 tok/s (3B) and run bf16 paths, while the V100 is the card that serves inference with 900 GB/s and…** |
| [V100-01](results/V100-01.md) | <!-- curated: do not overwrite --> | **A 0.5B Q8 draft under --spec-type draft-simple makes decoding slower on this card for both a 7B and a 14B Q4 target, and the earlier +21% on 7B does not reproduce.** |
| [V100-03](results/V100-03.md) | <!-- curated: do not overwrite --> | **Mixed: 0.61 % lower held-out perplexity at an identical file size, but no measurable change in cloze accuracy — cheap to produce, not a quality lever for Russian answers.** |
| [V100-04](results/V100-04.md) | VLM as a card defect controller | **Qwen2.5-VL-3B-Instruct (fp16, device_map=cuda) on 24 generated cards 640x640 produced 24 out of 24 "good", 1.8 sec per image (45.4 sec per batch), peak VRAM 7,634 MiB. Strict prompt "one…** |
| [V100-05](results/V100-05.md) | <!-- curated: do not overwrite --> | **Not usable for a product card: the product itself changes colour 8 to 22 times beyond tolerance under any light, so the only honest use is repainting the scene behind a masked, untouched…** |
| [V100-06](results/V100-06.md) | <!-- curated: do not overwrite --> | **No: SUPIR is 188x slower than Real-ESRGAN and is neither sharper (19.4 vs 20.7) nor closer in color (dE 2.04 vs 1.92); printing stays on ESRGAN, SUPIR is only for a single hero frame…** |
| [V100-07](results/V100-07.md) | <!-- curated: do not overwrite --> | **Mixed: Chatterbox Multilingual speaks Russian intelligibly (WER 2-11 % on a 92-word paragraph, 0 % on a short phrase), carries emotion through exaggeration, and clones the reference…** |
| [V100-08](results/V100-08.md) | <!-- curated: do not overwrite --> | **Mixed: text-to-SFX on this card is real and cheap (one second of audio per 0.93 s, 2.9 GB VRAM, so a whole video's ambience layer costs seconds), but AudioLDM2 tops out at 16 kHz mono…** |
| [V100-09](results/V100-09.md) | <!-- curated: do not overwrite --> | **3DGS kernels do compile and run on sm_70 (7.0 ms/iteration for 200k Gaussians at 480x640, 98 MiB VRAM), while GPU dense photogrammetry is not available from the pip wheel.** |
| [V100-100](results/V100-100.md) | <!-- curated: do not overwrite --> | **Positive: three presets from one config file keep background and light within 4-9 RGB points across five seeds each, cost 10-11.5 s per frame on one 16 GB V100, and switch without code…** |
| [V100-101](results/V100-101.md) | <!-- curated: do not overwrite --> | **Mixed: LoRA moves generations toward the target product (CLIP similarity to the reference frame 0.6750 base → 0.6943 at 1600 steps) and the packaging is recognizable in 4-5 of 10 frames…** |
| [V100-102](results/V100-102.md) | Image-to-image and depth: Save product, change background | **Confirmed partially. Diffusion (SDXL + ControlNet depth 1.0-small, strength 0.45, 25 steps) preserves the product but does not remove the background to white: background brightness is…** |
| [V100-103](results/V100-103.md) | <!-- curated: do not overwrite --> | **Batching pays: four runs on one model take 23.9 s back to back versus 39.1 s as separate loads, a 38.8 % saving, because every model switch costs a reload - 3-4 s for a 7B, about 10 s…** |
| [V100-104](results/V100-104.md) | GPU Unlock: Thawing cores 4060 Ti, +24% on 4060 | **Measurement "before" is present, lock release was not set.** |
| [V100-105](results/V100-105.md) | Polyglot: eight languages on one harness | **6 languages (Python, JavaScript, PHP, Ruby, Go, Java) x 10 functions x 21 statements per language, three models, temperature 0, one run 3 min 4 sec. Qwen2.5-Coder-7B Q8 - 6/6 languages…** |
| [V100-106](results/V100-106.md) | <!-- curated: do not overwrite --> | **Static checks are not the bottleneck: lint cleanliness is nearly free for this model (39/40), while the behaviour of the same code passes tests only 24/40, so tests must be the…** |
| [V100-107](results/V100-107.md) | Safety: semgrep, bandit, gosec on generated code | **The "secure by default" prompt barely helps: 8 bandit findings in normal mode versus 7 in secure (MEDIUM 3 against 2, HIGH none in either), clean files 6 out of 10 versus 7. Only pickle…** |
| [V100-108](results/V100-108.md) | <!-- curated: do not overwrite --> | **Three branches, Qwen2.5-Coder-7B Q8, temp 0.2.** |
| [V100-109](results/V100-109.md) | Medium-sized project from scratch: FastAPI, Postgres, authorization, tests, Docker | **The project has been assembled but does not launch. Qwen2.5-Coder-7B Q8 produced 11 files and 634 lines according to plan (main, models, schemas, auth, notes, tests, README, Dockerfile,…** |
| [V100-110](results/V100-110.md) | Red test cycle → repair on four languages | **20 tasks (5 each in Python, JavaScript, C, Perl), Qwen2.5-Coder-7B-Instruct Q8_0, llama-server build129, temperature 0; total set - 25s, server up in 2s. Successfully fixed 18 out of 20…** |
| [V100-111](results/V100-111.md) | Review diff: five planted bugs, accuracy and completeness | **10 commits with 5 planted defects each (boundary, null, race, injection, leak), Qwen2.5-Coder-7B Q8_0, 16 sec total. Found 17 out of 50 (34%), false 0 on commit. Completely failed three…** |
| [V100-112](results/V100-112.md) | Refactoring with green tests | **Refactoring Tasks: 10 tasks, 2-3 files each (helper code extraction, global renaming, deduplication, signature change, constant extraction, module separation, dead parameter removal,…** |
| [V100-113](results/V100-113.md) | Schema, migrations, and queries against SQLite | **20 tasks on SQLite (schema, migration, 3 queries to each), Qwen2.5-Coder-7B Q8_0, two runs of 37s each. Completely correct 7 and 9 tasks out of 20 with a criterion of 15, queries correct…** |
| [V100-114](results/V100-114.md) | Frontend: page with form, checking Playwright | **Qwen2.5-Coder-7B-Instruct produced 10 pages of one specification in 109 seconds (9.7-12.4 seconds per page, 3.2-5.0 thousand symbols). Playwright scenario (desktop 1280, phone 390, empty…** |
| [V100-115](results/V100-115.md) | <!-- curated: do not overwrite --> | **5 projects from previous cards (V100-109 FastAPI-notes, V100-114 static page, V100-116: api-client, CLI-ETL, FastAPI+JWT).** |
| [V100-116](results/V100-116.md) | <!-- curated: do not overwrite --> | **Deliverable, but only what was asked for: the model emitted a Dockerfile and a LICENSE exactly where the prompt named them and skipped them where it did not. The delivery checklist…** |
| [V100-117](results/V100-117.md) | <!-- curated: do not overwrite --> | **The machine is not the cost. Six orders cost seven kopecks of electricity and under three minutes of GPU time; two of six needed the full two repair rounds and still failed, which is…** |
| [V100-118](results/V100-118.md) | Conveyor spec → plan → code → tests → review against one prompt | **Same 7B Q4_K_M, 10 MBPP tasks, temperature 0: one prompt 7/10 (0.70), spec-plan-code-tests-review conveyor 6/10 (0.60) - difference -10 points. Conveyor takes 12 times longer (6.1s vs…** |
| [V100-119](results/V100-119.md) | <!-- curated: do not overwrite --> | **Positive against the stated criterion, with a caveat worth reading before selling it: the 8 of 10 is a strict string match, so the true hit rate is closer to 9 of 10 once a reviewer…** |
| [V100-120](results/V100-120.md) | <!-- curated: do not overwrite --> | **8 out of 10 tasks accepted without revision according to the task criteria: names in Latin 10/10, Russian text in place 10/10, long hyphens 0, typos 0, syntax valid 10/10.** |
| [V100-121](results/V100-121.md) | <!-- curated: do not overwrite --> | **20 runs (10 tasks x 2 models), temp 0, baseline Harness passed ruff/mypy/pytest 10/10.** |
| [V100-122](results/V100-122.md) | <!-- curated: do not overwrite --> | **Negative: 0 of 5 runs green at temperature 0 and 0 of 5 at 0.2, so the shipping bar is not met. Repeatability is not quality — temperature 0 reproduces the same defect with byte-exact…** |
| [V100-123](results/V100-123.md) | <!-- curated: do not overwrite --> | **Negative for Q6 and Q8: no quality gain over Q5_K_M, only more time, RAM and disk. Q5_K_M is the recommended quant for a 30B-A3B code model on one 16 GB Volta card.** |
| [V100-124](results/V100-124.md) | <!-- curated: do not overwrite --> | **Negative: 3 of 10 scenarios in both runs. The retry skeleton is sound, but one shadowed name kills every request the client makes — exactly the class of defect that a test suite finds…** |
| [V100-125](results/V100-125.md) | <!-- curated: do not overwrite --> | **Yes for the edit itself, not for the integration: all three local coders wrote both functions correctly on the first attempt (10/10 and 6/6, no fixes), so a 14B Q4 at 9.6 GB and 7 s…** |
| [V100-126](results/V100-126.md) | <!-- curated: do not overwrite --> | **Ten tasks on 100,000 records, n=3, median.** |
| [V100-127](results/V100-127.md) | <!-- curated: do not overwrite --> | **A 7B coder handles a multi-file edit about seven times out of ten, and the failures are not random: one wrong unit, one changed return type, one inserted dataclass field. Signatures…** |
| [V100-128](results/V100-128.md) | <!-- curated: do not overwrite --> | **A single-shot 7B coder writes tests that do not even run against the code it was given (14 of 18 fail, mostly on missing exception imports), and the subset that is green covers 22 % and…** |
| [V100-129](results/V100-129.md) | <!-- curated: do not overwrite --> | **Dense 27B IQ3_S (10.95 GiB) fit entirely: decode 37.26 tok/s (tg64, n=3), prefill 837.69 on pp512 and 800.49 on pp8192, server with -c 16384 launched in 9s with 12,977 MiB VRAM, peak…** |
| [V100-13](results/V100-13.md) | AWQ/int4 vs GGUF Q4 on Volta | **AWQ/int4 via vLLM 1.5.4: model loaded (14287 MiB VRAM), decode 117 tok/s (114.2 / 116.9 after warm-up, first request 66.5), code is correct. Against GGUF Q4_K_M in llama.cpp: 132 tok/s…** |
| [V100-130](results/V100-130.md) | <!-- curated: do not overwrite --> | **The uncensored Q2_0 is a drop-in replacement for the censored coder: same code score within noise, slightly faster, tool calling works. It answers refused topics and therefore belongs to…** |
| [V100-131](results/V100-131.md) | <!-- curated: do not overwrite --> | **Abliteration removes refusals on harmless prompts entirely in both abliterated builds, but Flash-Next still refuses 2 of 9 gray prompts where the 27B refuses none, and no quality-loss…** |
| [V100-132](results/V100-132.md) | Captcha: Local VLM vs Service | **26.11.2026, V100 16 GB, Qwen2.5-VL-7B-Instruct Q4_K_M + mmproj-F16, 200 synthetic CAPTCHAs: distorted text 88/100 (88%), arithmetic 50/50 (100%), "how many figures" grid 15/50 (30%);…** |
| [V100-139](results/V100-139.md) | Coded contour: entire package in context | **The entire pypa/packaging package (20 files, 12,638 lines) in the context of 65,536 tokens, prompt truncated to 80KB (around 19 thousand tokens). Five tasks, fixed 0. Model returns files…** |
| [V100-14](results/V100-14.md) | 24B in 16 GB: Mistral-Small-3.1-24B AWQ | **Mistral Small 24B AWQ in 16 GB does not fit through vLLM. The model was downloaded whole (3 shards, 13.4 GB, all tensors loadable), 1Cat-vLLM 1.5.4 built for sm_70 and has separate…** |
| [V100-140](results/V100-140.md) | <!-- curated: do not overwrite --> | **The damage comes from the quantized key cache: -ctk q4_0 corrupts output already at 45 tokens while -ctv q4_0 alone is clean and saves 448 MiB in a 6657 MiB long-context setup, so…** |
| [V100-141](results/V100-141.md) | <!-- curated: do not overwrite --> | **Positive: cuDNN 8 restores the missing convolution path on sm_70, and all three pipelines run with cuDNN enabled. It removes the engine failure, not the memory ceiling - 720p video still…** |
| [V100-142](results/V100-142.md) | <!-- curated: do not overwrite --> | **Usable as a filter for blur, darkness and pixelisation (24 of 24, zero false rejects), unusable as the only controller: framing crops are missed entirely, and framing is exactly where…** |
| [V100-143](results/V100-143.md) | <!-- curated: do not overwrite --> | **Mixed, and the useful half is positive: for nine cards the "missing raw" was a naming and search problem, not a lost run. For four it is a genuine loss and the caveat stands until they…** |
| [V100-144](results/V100-144.md) | <!-- curated: do not overwrite --> | **Mixed — the knob moves the token budget, not the speed: decode sits at 33 tok/s on all three levels, while high spends 51% more tokens per answer and is not better than medium (7/12…** |
| [V100-145](results/V100-145.md) | <!-- curated: do not overwrite --> | **Fits entirely and is the fastest model measured on this card: 2.4x the decode of the RAM-offloaded Flash-Next MoE (V100-130) at equal or better code quality, because the whole model sits…** |
| [V100-146](results/V100-146.md) | <!-- curated: do not overwrite --> | **480p works to the model's full 49 frames in 110 s at 12 281 MiB peak, 720x480 runs out of memory on 16 GB; the earlier blocked verdict was the cuDNN 9 build, not the GPU.** |
| [V100-147](results/V100-147.md) | Cache prefix: equal prompt lengths | **At equal prompt length of 4096 tokens, prefix cache provides an 8.25x speedup: without cache, 1179.8 ± 2.0 ms (full prefill of 4096 tokens, 3472 tok/s), repeating the same prefix 143.0 ±…** |
| [V100-148](results/V100-148.md) | PXA: Second checkpoint and quality 27B | **The second checkpoint PXQN yielded the same quality: MBPP pass@1 0.625 (25/40) compared to 0.60 (24/40) at the V100-29 checkpoint, indicating a difference of one task - noise from a…** |
| [V100-149](results/V100-149.md) | <!-- curated: do not overwrite --> | **Mixed: the cache does not collapse under ten different prompts — on the second pass every client is served with prompt_n = 1 — but extra slots do not make the card faster: total…** |
| [V100-150](results/V100-150.md) | <!-- curated: do not overwrite --> | **Mixed. The 8k context per slot fits and a second client does not steal throughput: with -c 8192 --np 1 each of two clients decodes at 161.4 tok/s, which is 2.3x the single-client decode,…** |
| [V100-151](results/V100-151.md) | PXQN vs standard Q4_K_M on a single 27B | **The default Q4_K_M of the same Qwen3.8-27B model fully loads on llama.cpp to the card and achieves MBPP pass@1 0.650 (26/40) compared to 0.600-0.625 (24-25/40) of two PXQN checkpoints,…** |
| [V100-152](results/V100-152.md) | 200 tasks instead of 40: does the difference between checkpoints hold? | **On 200 tasks of MBPP, the difference between checkpoints is insignificant: 0.470 (94/200) for the baseline and 0.495 (99/200) for Swift-1.5, meaning five tasks out of two hundred with…** |
| [V100-153](results/V100-153.md) | <!-- curated: do not overwrite --> | **Thinking does not pay on MBPP-sized tasks: the score is unchanged and the run costs 3.8x to 7.6x more wall time, so it stays off by default.** |
| [V100-154](results/V100-154.md) | <!-- curated: do not overwrite --> | **One 16 GB V100 cannot hold this quantization: the ceiling is 48 of 65 layers at 7.4 tok/s against 35.3 tok/s for IQ3_S on the same card, so the two-machine pool remains the only way to…** |
| [V100-155](results/V100-155.md) | <!-- curated: do not overwrite --> | **Long context costs speed, not accuracy here: pass@1 held at 0.575 from a 57-token prompt to 5,948 tokens, while end-to-end throughput fell 1.8x.** |
| [V100-156](results/V100-156.md) | How many clients does 27B hold and where does TTFT fail? | **Negative.** One PXA slot is not a serving configuration for 27B on this card: aggregate throughput is flat at about 100 tok/s, so a second client already pushes median TTFT past 0.8 s and p95 past 2.. |
| [V100-157](results/V100-157.md) | Gemma 4 26B-A4B: 32k context and quality on long prompt | **32k context with q8_0 KV fits: rise 34s, peak VRAM 15,217 MiB of 16,144 (reserve 927 MiB). Decode 256 tokens - 101.77 ± 0.50 tok/s (n=3) vs 101.55 ± 0.27 at 8k with the same KV,…** |
| [V100-158](results/V100-158.md) | <!-- curated: do not overwrite --> | **Same model, same size, same quant: the abliterated build kept every task the base build solved and added two, while refusals on harmful prompts fell from 2 of 20 to zero.** |
| [V100-159](results/V100-159.md) | <!-- curated: do not overwrite --> | **Splitting a 27B Q5_K_M across both cards over RPC does what a single card cannot - 19.6 tok/s against 7.43 at partial offload, with pass@1 unchanged at 0.65.** |
| [V100-161](results/V100-161.md) | <!-- curated: do not overwrite --> | **A 27B model finds 0.589 of planted defects in real diffs at 0.925 precision but stays blind to races and weak on missing null checks; the 30B MoE coder is twice as fast and half as…** |
| [V100-162](results/V100-162.md) | <!-- curated: do not overwrite --> | **Valid generated tests are at least as sharp as the reference ones (0.963 against 0.918). The problem is yield, not quality: three suites in ten do not even run on correct code, so a…** |
| [V100-163](results/V100-163.md) | <!-- curated: do not overwrite --> | **A local 27B names the exact CWE class in 0.256 of labelled fragments and misses 16 of 22 HIGH-risk ones, so it is a triage assistant at best and cannot gate a release.** |
| [V100-164](results/V100-164.md) | <!-- curated: do not overwrite --> | **The 30B MoE coder wins on both accuracy and throughput. The 27B dense model matches a 14B coder while running three times slower on one card, so it has no place in a code loop here.** |
| [V100-165](results/V100-165.md) | Self-review: a 27B model checks its own code, 200 tasks in two passes | **Mixed.** A self-review pass is worth its 1.7x time on a 27B model, but it buys 8 points, not the 10 the criterion asked for, and the rate of repaired failures drops as the sample grows. |
| [V100-166](results/V100-166.md) | <!-- curated: do not overwrite --> | **The gate in this configuration has no measured discrimination on real fixes: it passed a third of wrong patches and rejected a third of correct ones, so precision 0.7 was not reached and…** |
| [V100-167](results/V100-167.md) | <!-- curated: do not overwrite --> | **gitleaks is useless on generated code: it looks for real key formats and the model never writes them. The actual risk is the pattern, not the value - one file in five ships a constant…** |
| [V100-168](results/V100-168.md) | <!-- curated: do not overwrite --> | **Keep the reranker on for code search: ten points of recall for one extra pass over twenty candidates is the cheapest quality gain measured in this queue.** |
| [V100-169](results/V100-169.md) | <!-- curated: do not overwrite --> | **The repository configuration is mandatory (38 fewer false complaints) but not sufficient: a gate over the whole tree rejects any commit to historical code and therefore carries no…** |
| [V100-17](results/V100-17.md) | <!-- curated: do not overwrite --> | **TurboMind on sm_70 is a fast server - 131 tok/s and a 50-second start - but 4-bit AWQ gives up five MBPP tasks out of forty against Q8_0, so it is a throughput choice, not a replacement…** |
| [V100-170](results/V100-170.md) | <!-- curated: do not overwrite --> | **The judge is usable as a second signal only: agreement 0.743 is just below the 0.75 bar and it systematically rewards long, coder-style answers over accurate short ones.** |
| [V100-171](results/V100-171.md) | <!-- curated: do not overwrite --> | **Take qwen2.5-14b or gemma-3-12b at t=0.3-0.7. Temperature moves the result by at most two points inside a model, while the gap between models reaches 39 points. 30B MoE loses on strict…** |
| [V100-171-hard](results/V100-171-hard.md) | Russian instruction following: a hard set the easy one could not separate | **On this card the wall is obedience, not knowledge: every model copies figures almost perfectly (0.92) and refuses correctly (0.86), while almost none notices two mutually exclusive…** |
| [V100-172](results/V100-172.md) | <!-- curated: do not overwrite --> | **Q4_K_M is the practical choice under 16 GB: higher quants stay inside the noise band while throughput drops two to three times. Temperature 0.3 never hurt by more than 1.7 points.** |
| [V100-173](results/V100-173.md) | <!-- curated: do not overwrite --> | **Only 27B finds logic-level defects. Models of 12-14B see the pattern-like ones (injection, leak) and are blind to boundary, null and race defects, so they cannot replace a reviewer.** |
| [V100-174](results/V100-174.md) | <!-- curated: do not overwrite --> | **Tools do not replace the model: bandit catches every injection and nothing else, semgrep's default Python ruleset found nothing on this corpus, while 27B also covers leaks and logic…** |
| [V100-175](results/V100-175.md) | <!-- curated: do not overwrite --> | **Solved at 12B: extraction into a fixed schema needs no bigger model, and 1000 of 1000 documents came out both valid and exact.** |
| [V100-176](results/V100-176.md) | <!-- curated: do not overwrite --> | **Writing table code works for mechanical filtering and sorting, and breaks where the output format must be guessed: grouping and date reformatting need an example in the prompt.** |
| [V100-177](results/V100-177.md) | Prompt frame: system prompt and few-shot against a bare request | **Examples help, the system prompt alone does not: few-shot adds three points over the bare request, while a rubric-only system prompt is slightly worse than no system prompt at all.** |
| [V100-178](results/V100-178.md) | Class above SDXL 16GB: Klein 4B, schnell, Z-Image | **The class above SDXL costs 2.8-3.1x more per frame and reads packaging labels worse, so SDXL stays the throughput ceiling on this card.** |
| [V100-179](results/V100-179.md) | Client photo, not generation: edit-models | **Qwen-Image-Edit whitens the background to 253-255 out of 255 but repaints the product (SSIM 0.51 against a 0.85 threshold), so it cannot serve as a product-preserving editor on its own.** |
| [V100-18](results/V100-18.md) | xllama.cpp: Compression of KV instead of q8 | **Compressed KV in xllama.cpp works but is too slow on long context. Build xllama.cpp f9287a9 (fork of llama.cpp April 2026 with TurboQuant/PlanarQuant/IsoQuant/TriAttention), CUDA…** |
| [V100-180](results/V100-180.md) | Order specifications: TZ, formats, and acceptance of a set | **A five-frame plus seven-slide marketplace set is produced in 92 s and passes all 12 platform checks once the cover is cut by mask.** |
| [V100-181](results/V100-181.md) | FLUX on 16GB: ComfyUI and GGUF instead of fp8 | **FLUX.1-schnell Q4 runs at 15.57 s per frame on the V100, 3.1x slower than SDXL, with worse label legibility (1/5 against 2/5), so it is not taken into the pipeline.** |
| [V100-182](results/V100-182.md) | Printing without SUPIR: refiner and UltraSharp, ΔE per item | **Real-ESRGAN x4plus holds dE 1.96 on the product mask with a 4.9x sharpness gain in 1.78 s, so print upscaling needs no diffusion model.** |
| [V100-183](results/V100-183.md) | Product 1:1: composite by mask over edit | **Compositing the product from the original photo through a mask returns dE 0.00 and SSIM 0.999-1.000 on top of the edit for 31-33 ms, which removes the repaint defect by construction.** |
| [V100-184](results/V100-184.md) | Final block table: which model for which task | **Summary card across eight tasks: every row cites a measured card and no new run was executed.** |
| [V100-185](results/V100-185.md) | Final batch: 8 SKUs of 6 seeds each, SDXL 832x1216 | **48 frames at 832x1216 take 272.6 s (5.07 s each, 710 cards per hour) with no metadata and no readable label text.** |
| [V100-186](results/V100-186.md) | Accurate mask instead of grabCut: BiRefNet on 10 client frames | **BiRefNet masks 115x faster than grabCut (0.17 s against 19.46 s) but covers less (IoU 0.62); fringe quality is equal and grabCut pulls background inward on white frames.** |
| [V100-187](results/V100-187.md) | Klein img2img with mask: background from Klein, product from source | **Klein repaints the product (SSIM 0.265 / -0.081 / 0.377) and cannot replace an editor, but as a background generator on a free card it runs in 25.1 s and reaches 254.4 out of 255.** |
| [V100-188](results/V100-188.md) | Exact mask on fluffy edges: BiRefNet vs grabCut on 10 frames | **Negative for a single-mask pipeline: BiRefNet is 98x faster than grabCut (0.20 s against 19.06 s) and its fringe is no worse, but on 3 of 10 fluffy frames the mask collapses to 1.2-18.6%...** |
| [V100-20](results/V100-20.md) | fni8: int8 dp4a for DiT | **Rejected along with V100-22: This is the same family of packages fni8 (int8 dp4a for DiT in ComfyUI). The author himself writes that the acceleration was measured on a CMP 100-210 park…** |
| [V100-21](results/V100-21.md) | <!-- curated: do not overwrite --> | **Tachyon builds for Volta but does not know any of our models, and NInfer waits for its own weight format, so none of the three engines can be benchmarked against patched llama.cpp on…** |
| [V100-22](results/V100-22.md) | FN8 for LLM: int8 dp4a instead of tensor cores | **Rejected based on author documentation. fni8 (jajmangold/fni8, ComfyUI-fni8 package) is an int8 dp4a path through CUDA cores designed for cards with truncated fp16 tensor cores: CMP…** |
| [V100-25](results/V100-25.md) | <!-- curated: do not overwrite --> | **CUDA graphs cover only 7 % of the wall clock in the music pipeline: the scheduling loop and the audio decode step cannot be captured, so the capture removes nothing worth measuring.** |
| [V100-26](results/V100-26.md) | Matrix of build flags for llama.cpp under Volta | **Matrix of build flags verified earlier (CUDA 12.0, build llama.cpp b7743fbfd8, model 14B Q4_K, llama-bench pp512/tg128, median of three runs). Result: None of the flags suggested by…** |
| [V100-28](results/V100-28.md) | V100-LLM: pre-built presets for 16 GB | **Rejected: No engine in the release. Checked GitHub API for Abdelhayali/V100-LLM repository, tag v1.3.0 - two assets: LocalAI-Bridge-Desktop.exe (8 MB) and LocalAI-Bridge-V100.apk (2 MB).…** |
| [V100-29](results/V100-29.md) | <!-- curated: do not overwrite --> | **The first configuration that puts a 27B dense model fully on the card and still decodes faster than the 30B MoE with CPU offload. Stock llama.cpp cannot read the PXQN4 file — the PXA…** |
| [V100-30](results/V100-30.md) | FA2-D256 in llama.cpp | **Declined based on the criterion of the card: "Do we have a model with head_dim 256 and do we need a context greater than 64k?" Answer - no and no. What was checked in fact: - Models with…** |
| [V100-31](results/V100-31.md) | <!-- curated: do not overwrite --> | **A layer split across two machines is possible on this hardware without vLLM: rebuild llama.cpp with GGML_RPC, run ggml-rpc-server on the Windows PC, and the guest's llama-server --rpc…** |
| [V100-32](results/V100-32.md) | <!-- curated: do not overwrite --> | **The published sm_70 weight bundles are 27B-class files built for 32 GB cards; they do not fit the 16 GB V100, and the PCIe-hosted variants cannot be measured on this rig.** |
| [V100-38](results/V100-38.md) | <!-- curated: do not overwrite --> | **Test 25.11: music-studio service starts, stops imgd (no coexistence in fact, despite the description claiming "coexists with SDXL"), loads weights and crashes on loading 5Hz LM: the last…** |
| [V100-40](results/V100-40.md) | <!-- curated: do not overwrite --> | **The advertised 2.2x does not reproduce: prefill on the fork is about half of upstream (843–890 vs 1638–1779 tok/s) and decode is only 4% better with flash attention (73.53 vs 70.92). On…** |
| [V100-41](results/V100-41.md) | <!-- curated: do not overwrite --> | **The model fits a 16 GB V100 whole and decodes at 159 tok/s; pushing expert layers to the CPU only loses speed.** |
| [V100-42](results/V100-42.md) | <!-- curated: do not overwrite --> | **Yes: 8 expert layers on CPU is the entry threshold, and every extra layer costs both prefill and decode roughly linearly. At 8 layers a 17.3 GB model — 1.3 GB larger than the card —…** |
| [V100-43](results/V100-43.md) | <!-- curated: do not overwrite --> | **Prefix caching works and is the main reason to run llama-server for agent workloads: prompt processing drops from 845 ms to 89 ms (9.5x), round trip from 1.18 s to 0.39 s.** |
| [V100-44](results/V100-44.md) | NVFP4 on sm_70: 4-bit float in 16 GB | **Works on sm_70. vLLM 1.5.4 (--quantization modelopt_fp4) boosted Ornith-1.5-9B-NVFP4 on V100: 14 133 MiB VRAM, decode 86.7-86.8 tok/s (first request 83.0), code is correct.** |
| [V100-45](results/V100-45.md) | <!-- curated: do not overwrite --> | **Working configuration is -ngl 99 -ncmoe 8 -c 4096. An 8192-token context needs more VRAM (compute buffer allocation fails), so long files require either 12 CPU layers or a smaller…** |
| [V100-46](results/V100-46.md) | <!-- curated: do not overwrite --> | **Tool calling on this rig is mechanically reliable (JSON arguments, no loops) but only 2 of 5 tasks finish unattended, and a coder-tuned 14B that never emits a tool call is unusable in an…** |
| [V100-47](results/V100-47.md) | <!-- curated: do not overwrite --> | **Best decode measured on this card by a wide margin: 183.6 tok/s with 2250 tok/s prefill, working configuration -ngl 99 -fa 0. Flash attention must be off — it is 160x slower on this…** |
| [V100-48](results/V100-48.md) | <!-- curated: do not overwrite --> | **FIM works and is fast enough to type ahead of a human. Latency is unstable (126 ms to 1.5 s on the same prompt) — the old build's slot handling is the suspect; a single slot with…** |
| [V100-49](results/V100-49.md) | <!-- curated: do not overwrite --> | **Mixed: recall@5 of 0.767 with 46x less context than reading ten whole files, but near-duplicate kernels are confused, so a reranker on top of the same index is the next step.** |
| [V100-50](results/V100-50.md) | <!-- curated: do not overwrite --> | **Not reproducible. The first run on build 51831d4 showed +21% on a 7B target, but on master af5c583 with the same pair the gain is gone: base 105.5 / 111.9 / 113.0 tok/s versus 102.6 /…** |
| [V100-51](results/V100-51.md) | <!-- curated: do not overwrite --> | **32k is reachable only with compressed KV plus offloaded experts: -c 32768 -ctk q8_0 -ctv q8_0 -ncmoe 16 gives 25 tok/s. Without compression the same window needs 24+ CPU layers and drops…** |
| [V100-52](results/V100-52.md) | <!-- curated: do not overwrite --> | **The loop closes locally in 15 seconds per iteration, which makes unattended refactoring and test-fixing practical. A dense 32B on the same card would run at 3 tok/s and be unusable for…** |
| [V100-53](results/V100-53.md) | <!-- curated: do not overwrite --> | **At equal prompt length the prefix cache still wins 7.4x at 2k, 9.2x at 6k and 11.0x at 12k, and the gain grows with context instead of shrinking. The "8x" reported in V100-11 was an…** |
| [V100-54](results/V100-54.md) | Volt-forever: Honest native base with included cuDNN | **Partially: cuDNN-on is not available on our stack. torch 2.10.0+cu128 with cuDNN 9 on convolution reports GET was unable to find an engine to execute this computation, cuDNN version is…** |
| [V100-55](results/V100-55.md) | <!-- curated: do not overwrite --> | **There is no 20-layer limit: 52 of 64 layers fit and run, and the refusal above that is a single failed allocation of the whole offloaded weight buffer — which is also why -ngl 99 cannot…** |
| [V100-56](results/V100-56.md) | <!-- curated: hand-polished, do not overwrite --> | **Both settings work: 32k with q8_0 and 64k with q4_0 KV fit on one 16 GB card, and decode stays at 126 tok/s at either context length. Compressed KV is what makes 64k possible at all; the…** |
| [V100-57](results/V100-57.md) | <!-- curated: do not overwrite --> | **A q8_0 KV cache does not double decode speed: it comes out slightly slower than the f16 baseline at p512/n128, so the card premise is refuted rather than confirmed.** |
| [V100-58](results/V100-58.md) | <!-- curated: do not overwrite --> | **The fork's batching is real and repeatable at eight clients (about 710 tok/s), but a single stream is slower than llama.cpp and start-up is thirty times longer, so the win belongs to a…** |
| [V100-60](results/V100-60.md) | Gather all eight patches on their base commit. | **All eight patches applied to 79e2e74 (HEAD 70782b2), but the claimed +34-45% improvement is not reproducible - decode tg64 67.8 tok/s vs 70.93 in upstream build b1b770d (-4.4%), prefill…** |
| [V100-61](results/V100-61.md) | <!-- curated: do not overwrite --> | **Unstated is the honest label here: the check had no carrier, which is not the same as "the effect does not exist". The kernel-level 7.2x from V100-19 stands and is untouched by this card.** |
| [V100-62](results/V100-62.md) | <!-- curated: hand-polished, do not overwrite --> | **720p with VAE tiling is viable — no tile seams at 1280×704 / 97 frames on 13.55 GiB. The weak point is not tiling but overall softness and blown highlights at 30 steps with the 5B model;…** |
| [V100-63](results/V100-63.md) | <!-- curated: do not overwrite --> | **Quote t_load = 1.5 s warm / 12.7 s cold for a 7B Q4 model in llama.cpp, and name the engine with every start-up number: the popular "3 s" is whole-process start-up, not model loading.** |
| [V100-64](results/V100-64.md) | <!-- curated: do not overwrite --> | **No: snapshot does not raise the stack without a network.** |
| [V100-65](results/V100-65.md) | <!-- curated: hand-polished, do not overwrite --> | **On this card, in llama.cpp, n_batch between 512 and 4096 changes nothing measurable at 8k or 16k: prefill sits at 2649 tok/s at 8k and 1898 tok/s at 16k across the whole range, and 4096…** |
| [V100-66](results/V100-66.md) | <!-- curated: do not overwrite --> | **Reasoning mode costs 6x the time and 37 points of pass@1 unless it is disabled; with thinking off the 30B MoE reaches 0.60 on 40 tasks but 0.50 on 200, level with the 16B dense model at…** |
| [V100-67](results/V100-67.md) | 128 bits, Q5_K_M - 160 bits, Q6_K - 256 bits, Q8 - 320 bits | **Q5_K_M outperforms Q4_K_M in quality with a slight speed loss. \| Quant \| Size \| VRAM \| Prefill pp128 \| Decode tg32 \| MBPP pass@1 \| \|---\|---\|---\|---\|---\|---\| \| Q4_K_M \|…** |
| [V100-68](results/V100-68.md) | <!-- curated: do not overwrite --> | **Speculation on the 30B MoE does not pay: 36 tok/s with the 0.5B draft against 75 tok/s without it, because the draft evicts layers of the target model from VRAM.** |
| [V100-69](results/V100-69.md) | <!-- curated: do not overwrite --> | **Neither ngram-simple nor a draft model helps here: ngram lands 3 % slower and the draft 19 % slower, so the card closes without a usable configuration.** |
| [V100-70](results/V100-70.md) | Re-rank surface search by code | **The reranker works and separates trash confidently. bge-reranker-v2-m3 (568M, fp16) took 6.9 s to launch on V100 and used 1092 MiB VRAM - fits alongside working LLM, no need to unload it.** |
| [V100-71](results/V100-71.md) | <!-- curated: do not overwrite --> | **Cost of 1M output tokens on own hardware. Power consumption measured via nvidia-smi power.draw: idle 20.7-46.6 W, under load (7B, 65% utilization) 159.0 W, peak rated 300 W.** |
| [V100-72](results/V100-72.md) | Agent with four tools and an error on the first call | **1 of 3 scenarios. Three tasks, four tools, the first call get_time was intentionally broken (server responded with unknown argument 'location'; the only valid argument is 'city'.** |
| [V100-73](results/V100-73.md) | Goods cards per hour: image generation throughput | **493 finished 4096 px images per hour at 7.3 s per print, twelve times the card bar of 40, but only while the RAG model is unloaded from the card.** |
| [V100-74](results/V100-74.md) | <!-- curated: do not overwrite --> | **A community fork loads the model and decodes at 43.5 tok/s, but the output is degenerate on GPU and CPU alike, so the model is unusable on this stack and its quality stays unmeasured.** |
| [V100-75](results/V100-75.md) | <!-- curated: do not overwrite --> | **The build is defective: it decodes at 59.5 tok/s but emits "GGGG" into the reasoning channel, so the output cannot be used and the card is rejected rather than re-measured.** |
| [V100-76](results/V100-76.md) | <!-- curated: do not overwrite --> | **Positive, with a correction. This card was closed once on the xyz-llama abort and claimed ternary weights refuse to run on Volta - that was wrong, and the mistake was generalising from…** |
| [V100-77](results/V100-77.md) | <!-- curated: do not overwrite --> | **The MTP head is dead weight in this engine: it loads but is never executed, no speculative counters appear in server responses, and decode never improves. Two clean-card series: 93.28 vs…** |
| [V100-78](results/V100-78.md) | Fast averages: Nemotron-Bolt-E4B and SenseNova-Loop-9B | **Nemotron-Bolt-E4B: Decode 109.56 ± 0.29 tok/s, Prefill 7274 tok/s on pp512, VRAM 4011 MiB, Format 5/5, Volume 2/2, RAG 3/3, Honesty 3/3. SenseNova-Loop-9B: Same quality level (5/5, 2/2,…** |
| [V100-79](results/V100-79.md) | <!-- curated: do not overwrite --> | **Build 51831d47 stays as the default: the card criterion ("upgrade only if prefill does not drop more than 10 %") fails on MoE by a wide margin, and there is nothing to gain on dense…** |
| [V100-80](results/V100-80.md) | <!-- curated: do not overwrite --> | **Usable: a 26B MoE at 13.6 GB answers correctly on a 16 GB Volta card at about 29 tok/s, provided the client allows a long thinking budget and reads reasoning_content as part of the…** |
| [V100-81](results/V100-81.md) | MOE cache experts in RAM instead of `-ncmoe` | **Experts cache on sm_70 is not profitable: it doesn't fit on the card with -ncmoe 8, and when it fits (with -ncmoe 12), it loses to the current scheme. Qwen3-Coder-30B-A3B Q4_K_M, -fa…** |
| [V100-82](results/V100-82.md) | <!-- curated: do not overwrite --> | **Yes for a small model: 262k fits on 16 GB with quantised KV. The ceiling is set by model size, not by the card: 0.5–1B reaches 262k, a dense 7B is realistic at 64k, and a 30B MoE at…** |
| [V100-83](results/V100-83.md) | Strata-V100: third engine for verification | **Run Coder IQ1_M (25.11.2026, VM 200, V100-SXM2-16GB). \| Check \| Result \| \|---\|---\| \| Start Model \| Experts 23.42 GiB in RAM (3.86 GiB/s), expert cache 4134 slots / 7.87 GiB VRAM,…** |
| [V100-84](results/V100-84.md) | QWEN38-MTP flags from the recipe | **The MTP flag is present in the build (--spec-type draft-mtp in build129), but there's nothing to test it on: the only Qwen3.8-27B on disk is a third-party quantum pxqn-onecard (13.57…** |
| [V100-85](results/V100-85.md) | <!-- curated: do not overwrite --> | **Negative. The 2-bit quant does what it promises on memory - a 29B MoE resident in 16 GB at 71 tok/s decode - but code quality lands at 0.425, below the card's 0.55 bar and below even a…** |
| [V100-86](results/V100-86.md) | <!-- curated: do not overwrite --> | **Mixed: prefill 16 % faster with the shipped sm_70 binaries, decode identical. Worth taking for long prompts (document analysis, repository context); not a reason to migrate a…** |
| [V100-87](results/V100-87.md) | Marlin_v100: INT4-cores Marlin on sm_70 | **Workspace assembled: BUILD_RC=0 in 3368 s (56 min), _C.abi3.so 509 MB and _moe_C.abi3.so 447 MB, loading on sm_70, torch.ops._C.marlin_gemm in place. Dense class matrix: 12/12 cases OK,…** |
| [V100-88](results/V100-88.md) | <!-- curated: do not overwrite --> | **Negative: with backend selection done explicitly, Triton beats the Volta flash-attention path at every length measured, so the fork has nothing to offer on a single 16 GB V100 even…** |
| [V100-89](results/V100-89.md) | <!-- curated: do not overwrite --> | **Negative on this card: the advertised ~144 tok/s assumes a card where most experts stay resident, while 16 GB forces the cold tier into play and the tiering costs more than llama.cpp's…** |
| [V100-90](results/V100-90.md) | FlashQLA-SM70: Gated DeltaNet | **The V100 core executes and is accurate with a maximum deviation from the reference cycle of 0.0 on the form 1x512x2hx4kvxd128, time 0.5 ms compared to 575 ms for the Python cycle (1099x…** |
| [V100-91](results/V100-91.md) | <!-- curated: do not overwrite --> | **Positive for the narrow claim: the fork is faster on prefill at both measured lengths, and the margin at 16k (+11.2 %) is large enough to matter for long prompts. The numbers published…** |
| [V100-92](results/V100-92.md) | Fused dequantization of quantized KV | **A/B on one model (27B IQ3_S, 10.95 GiB, fits entirely) and the same flags (-p 8192 -n 8 -ctk q8_0 -ctv q8_0 -r 1): base build129 gives 799.82 tokens/sec prefilling, PR #31802 (HEAD…** |
| [V100-93](results/V100-93.md) | <!-- curated: do not overwrite --> | **Negative for the criterion. The split mode is 4.1x slower, not 15 % faster, and the margin is far outside any noise. The mechanism is visible in the numbers: the writer in mode (b) gave…** |
| [V100-94](results/V100-94.md) | <!-- curated: do not overwrite --> | **Mixed: the 4060 Ti reaches 1885 images per hour on the turbo preset and 519 at 30 steps, but it is slower than the V100 in all three modes, so moving the factory would not speed…** |
| [V100-95](results/V100-95.md) | <!-- curated: do not overwrite --> | **Mixed: the desktop card pre-fills faster at mid context and equals the V100 at 8.5k tokens, but decodes 1.9x slower, so no tested task finishes sooner on it. Inference stays on the V100;…** |
| [V100-96](results/V100-96.md) | Cross-machine speculation: draft model on a second GPU over RPC | **Do not distribute speculative decoding across a 1 Gbit link: acceptance stays at 0.874 while decode drops from 122.9 to 31.8 tok/s, so the network, not the drafter, sets the rate.** |
| [V100-97](results/V100-97.md) | <!-- curated: do not overwrite --> | **Criterion 1.5x passed only on 14B: distributing 12 tasks on V100 and 8 on PC yields 1.53x compared to one V100 (20.46 → 13.38 s, n=3), on 7B it's 1.43x (10.62 → 7.43 s, n=2).** |
| [V100-98](results/V100-98.md) | <!-- curated: do not overwrite --> | **A two-card pool doubles prefill (2405 vs 1181 tok/s) but decodes 29% slower than one card with experts in RAM: take it for long prompts, not for generation.** |
| [V100-99](results/V100-99.md) | Prompt-expander: LLM writes prompt for photographer | **The hypothesis was partially confirmed, and the solution depends on the prompt length. 20 product positions via vikhr-nemo-12b: valid JSON 20/20, all three keys 20/20, English without…** |
| [background-swap-three-methods](results/background-swap-three-methods.md) | <!-- curated: do not overwrite --> | **Positive for the catalogue path: the deterministic white background wins on untouchable product pixels and cost, while img2img and inpainting stay for interior scenes where a prompt…** |
| [code-loop-agentic](results/code-loop-agentic.md) | <!-- curated: do not overwrite --> | **Feedback is not the bottleneck: 0 of 8 with four iterations each, every patch syntactically valid and every one wrong, because the fixes need coordinated changes across files that the…** |
| [code-loop-real-fixes](results/code-loop-real-fixes.md) | <!-- curated: do not overwrite --> | **Single-shot repair of real bugs with 12B models does not work: 0 of 18, though every patch was valid and safe. What does work in the same harness is retrieval (82.5 % recall@5 by file)…** |
| [code-loop-whole-package](results/code-loop-whole-package.md) | <!-- curated: do not overwrite --> | **Whole-package context does not rescue a 7B model: 0 of 5, and most returned files were unchanged. The useful outcome is the side finding that q4_0 KV corrupts generation while q8_0 does…** |
| [cudnn8-unblocks-graphics](results/cudnn8-unblocks-graphics.md) | <!-- curated: do not overwrite --> | **Switching to cuDNN 8 is the fix for fp16 convolutions on sm_70: all three tasks run, 480p video included; 720p still runs out of memory, so on this card the limit is memory, not the…** |
| [gpu-unlock-baseline](results/gpu-unlock-baseline.md) | <!-- curated: do not overwrite --> | **Baseline only: the stock card was measured and the unlock was deliberately not installed, so this note answers "what we have now", not "what the unlock gives". No pass/fail is claimed.** |
| [iclight-color-drift](results/iclight-color-drift.md) | <!-- curated: do not overwrite --> | **Unsuitable for the catalogue: ΔE 24-37 against a threshold of 5-10.** |
| [image-quality-checker](results/image-quality-checker.md) | <!-- curated: do not overwrite --> | **The library is not printable: 0.1 % reaches A4 and 99.8 % is under 768 px, so upscaling is mandatory; the clipping flag is unusable, with 93.5 % false positives on flower close-ups.** |
| [inkling-2-mini-loop-cycles](results/inkling-2-mini-loop-cycles.md) | <!-- curated: do not overwrite --> | **Reasoning depth does not pay for short tasks: pass@1 stays flat at 0.475-0.525 across all three levels (spread ±0.15 at 95 %), while the high level doubles mean time per task (36.7 s vs…** |
| [lora-monstera-no-benefit](results/lora-monstera-no-benefit.md) | <!-- curated: do not overwrite --> | **Training ran to completion on 30 monstera images and changed nothing visible in the product shots, so this LoRA is not worth keeping; the same budget is better spent on reference images…** |
| [nemotron-bolt-e4b-fast-honest](results/nemotron-bolt-e4b-fast-honest.md) | <!-- curated: do not overwrite --> | **Positive with a caveat: the model reaches 113 tok/s and answers honestly on the tested questions, so it qualifies as the fast working model; SenseNova is blocked outright by the engine.** |
| [olala-mini-unblocked-slow](results/olala-mini-unblocked-slow.md) | <!-- curated: do not overwrite --> | **Negative against the card's own bar: the model can be made to run on the fork, but the throughput it reaches is far below the 140 tok/s criterion, so the MoE shape bought memory headroom…** |
| [print-from-640-library](results/print-from-640-library.md) | <!-- curated: do not overwrite --> | **A4 at 310 dpi is print-ready after one x4 pass at 0.7 s per card; A3 is not (219 dpi) and needs a second tiled ESRGAN pass, which doubles sharpness on the same output size but costs…** |
| [product-background-swap](results/product-background-swap.md) | <!-- curated: do not overwrite --> | **Backgrounds can be replaced, the product cannot: product SSIM reaches 0.851 with depth conditioning while contour SSIM stays at 0.701, and the eye confirms redrawn petals and centres.…** |
| [rag-nemotron-vs-vikhr](results/rag-nemotron-vs-vikhr.md) | <!-- curated: do not overwrite --> | **Negative for the RAG role: Nemotron is twice as fast but three times more often wrong against the local vikhr model, so for customer-facing retrieval it loses on accuracy.** |
| [shop-assistant-similar-products](results/shop-assistant-similar-products.md) | <!-- curated: do not overwrite --> | **Retrieval is fine and first choice is not: the right variant is in the top five 90 % of the time but first only 15 %, so the assistant must list the varieties instead of picking one,…** |
| [ternary-bonsai-27b](results/ternary-bonsai-27b.md) | <!-- curated: do not overwrite --> | **Mixed: the ternary 27B does run here and holds 6.8 GB, but the throughput it reaches decides whether the trade is worth it for the shop - see the measurement above.** |
| [upscale-for-print](results/upscale-for-print.md) | <!-- curated: do not overwrite --> | **Mixed. The GAN half is measured and inspected: Real-ESRGAN at 0,9 s per frame is acceptable for A4 after colour correction but adds no real texture, while 4x-UltraSharp in this form is…** |
| [video-cogvideox-blocked](results/video-cogvideox-blocked.md) | <!-- curated: do not overwrite --> | **With cuDNN 9 video is blocked by the build, not by the model: fp16 convolutions find no engine on sm_70, and without cuDNN the VAE asks 17.8 GiB. With cuDNN 8 it runs - see V100-146.** |
| [vlm-card-controller-fails](results/vlm-card-controller-fails.md) | <!-- curated: do not overwrite --> | **Negative: the 3B VLM accepted every card it was shown, good and bad alike, so as a controller it carries no signal - a human or a mechanical check still has to do the deciding.** |
| [V100-189](results/V100-189.md) | Real client photos through the pipeline: white catalogue on phone shots | **Ten real phone photos go through Klein img2img in 18.59 s per frame at 253.1 of 255 whiteness, one level below generated frames; the product is kept by the mask, and acceptance by the owner is not measured.** |
| [V100-190](results/V100-190.md) | Cyrillic on a label: typography over a mask, readable at 160 px | **Typesetting beats diffusion on lettering: 10 of 10 Cyrillic names read at 160 px with zero clipping, against 2 of 5 at SDXL and 1 of 5 at FLUX; flat mock-ups leave tilt and perspective untested.** |
| [V100-191](results/V100-191.md) | A 20-SKU batch at six seeds: throughput and the price in rubles | **No on time: 20 SKUs at six seeds take 25.8 min against a 15-minute target (12.34 s per frame, peak 11 917 MiB) because Volta runs without cuDNN; the 70 % usable share was not…** |
| [V100-193](results/V100-193.md) | sm70-attn fork against our own llama.cpp build | **At 4k context the fork gives +4.9 % decode, one extra correct answer and 260 MiB less VRAM; its advertised +10-48 % prefill lives at 22k-174k prompts, which do not fit on 16 GB with a 27B model.** |
| [V100-194](results/V100-194.md) | MTP head in llama.cpp: +71 % decode on Qwen3.8-27B | **One llama.cpp flag lifts decode from 16.8 to 28.7 tok/s and cuts time per task from 6.9 to 3.96 s, for one answer out of forty and 372 MiB of VRAM.** |
| [V100-192](results/V100-192.md) | Klein img2img on a free card: white catalogue in 19 s | **On a free card Klein generates the white catalogue in 19.3 s per frame with a background of 254.0, 19.8x faster than Qwen-Edit at the same whiteness; the product is taken from the source…** |
| [V100-195](results/V100-195.md) | vllm-fp8-w8a16-sm70: FP8 weights on a 16 GB V100 | **Negative by arithmetic: Qwen3.5-27B-FP8 ships 28.77 GB of weights against 16 GB of VRAM and the plugin matrix is TP2 on 32 GB cards; a 16 GB test needs a 7-8B block-FP8…** |
| [V100-196](results/V100-196.md) | mistralrs-volta and Qwen4-35B-A3B: what fits into 16 GB | **Negative by arithmetic: Qwen4-35B-A3B is 32.8 GB at UD-Q4_K_M and 26.8 GB even at IQ3_XXS, so loading it whole into 16 GB is impossible; the line stays open on 32 GB…** |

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
