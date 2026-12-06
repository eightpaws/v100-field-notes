"""Base line 4060 Ti: fp16/bf16 matrix multiplication and SDXL, without unlocking."""
import time

import torch

torch.backends.cuda.matmul.allow_tf32 = True


def bench(dtype, n=8192, iters=8):
    a = torch.randn(n, n, device="cuda", dtype=dtype)
    b = torch.randn(n, n, device="cuda", dtype=dtype)
    for _ in range(3):
        a @ b
    torch.cuda.synchronize()
    t0 = time.time()
    for _ in range(iters):
        a @ b
    torch.cuda.synchronize()
    secs = time.time() - t0
    tflops = 2 * n ** 3 * iters / secs / 1e12
    del a, b
    torch.cuda.empty_cache()
    return round(tflops, 1), round(secs / iters, 3)


def main():
    print("GPU:", torch.cuda.get_device_name(0))
    print("torch:", torch.__version__, "cuda:", torch.version.cuda)
    for dt, name in ((torch.float16, "fp16"), (torch.bfloat16, "bf16"), (torch.float32, "fp32")):
        tf, per = bench(dt)
        print(f"{name}: {tf} TFLOPS, {per} per 8192^3")
    try:
        from diffusers import StableDiffusionXLPipeline
        import os
        cand = ["/d/hf-models/sdxl", "/d/models/sdxl"]
        base = next((c for c in cand if os.path.exists(c)), None)
        if base:
            pipe = StableDiffusionXLPipeline.from_pretrained(base, torch_dtype=torch.float16).to("cuda")
            pipe.set_progress_bar_config(disable=True)
            g = torch.Generator(device="cuda").manual_seed(1)
            t0 = time.time()
            pipe(prompt="a green monstera in a white pot", num_inference_steps=20,
                 height=768, width=768, generator=g)
            print("SDXL 768, 20 steps:", round(time.time() - t0, 1), "s")
            t0 = time.time()
            pipe(prompt="a green monstera in a white pot", num_inference_steps=20,
                 height=768, width=768, generator=g)
            print("SDXL repeat:", round(time.time() - t0, 1), "s")
        else:
            print("SDXL model not found locally:", cand)
    except Exception as e:
        print("SDXL not measured:", str(e)[:120])
    print("VRAM peak MiB:", round(torch.cuda.max_memory_allocated() / 2 ** 20))


if __name__ == "__main__":
    main()
