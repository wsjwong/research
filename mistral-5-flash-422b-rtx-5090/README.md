# Mistral 5 Flash 422B on one RTX 5090 with 96 GB of RAM

Stock tqLLM ran out of GPU memory even at 8K. The patched server generated **3.07 tokens/s with a short prompt** and **2.72 tokens/s after 131,126 input tokens**. At 128K I waited **4 minutes 11 seconds** for the first text.

| Input tokens | First text (s) | Tokens/s |
| ---: | ---: | ---: |
| 46 | 6.35 | 3.07 |
| 8,246 | 27.96 | 2.99 |
| 32,822 | 57.30 | 2.79 |
| 65,590 | 104.98 | 2.79 |
| 131,126 | 251.38 | 2.72 |

Medians of three requests per input, each generating 256 tokens. The three waits at 128K were 315.56, 246.72 and 251.38 seconds, in that order.

[All 15 speed measurements and 7 checks](results.csv) · [Benchmark](benchmark.py) · [Analysis](analysis.py) · [Patch](shared-expert-cache.patch)

| Input tokens | Read (MiB/token) | GPU busy (%) |
| ---: | ---: | ---: |
| 46 | 271 | 35.6 |
| 8,246 | 298 | 33.1 |
| 32,822 | 378 | 31.8 |
| 65,590 | 366 | 31.3 |
| 131,126 | 405 | 30.5 |

## What the tests cover

I ran the measurements on 20–21 December 2026 (UTC). After four upstream warm-up checks (4/4 passed), I kept one server loaded for three rounds. I changed the order of the five input sizes each round and ran one retrieval check after each round. No restart or cache flush between requests. These are repeated measurements on one PC, not independent samples of different machines.

- **Speed:** same essay request, preceded by zero to 65,536 random three-digit readings (seed 43). Input counts include the chat template. Temperature 0, low reasoning effort, reasoning budget 0. The output is not graded.
- **Retrieval:** the upstream `longdoc` memo and question, with 3,972 copies of its filler sentence instead of 260. Each request used 131,145 input tokens with a 64-token output cap. **3/3** replies contained the expected code according to the upstream grader. This repeats one lookup near the beginning, not a general test of long-context quality.
- **Pilot:** [earlier single runs and load failures](load-and-pilot.txt) used different output caps (128 and 32). They are not in the medians. The log is an excerpt with paths and unrelated diagnostics omitted.

## What fit in memory?

The 13 [official checkpoint shards](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/tree/bc99044e7a0f40f04f349437a65aa4d4677124fc) total 258,266,030,870 bytes. The 32 GB card and 96 GB of RAM did **not** hold the whole model. The engine staged experts from a WD_BLACK SN7100 2 TB NVMe SSD. No weights are included here.

The [stock revision](https://github.com/turbo-tan/tqllm/tree/490cb35f6df5d48db4e3d6a44b0fcb1c61d46d24) failed during expert allocation with 8,192 and 133,120 context slots, both with multi-token prediction (MTP) on and off. The server never reached generation. These are load failures, not zero-speed results.

The [patch](shared-expert-cache.patch) lets 36 mixture-of-experts layers reuse one GPU cache budget. It keeps the ten experts selected per token per layer. The log reported **112 MiB shared** instead of a **4,016 MiB minimum** for keeping all the layers’ banks resident. Neither number is total VRAM. The patch also reduces temporary prefill chunks to 64 tokens under memory pressure. I disabled MTP and requested a 64 GiB host tier (63.73 GiB pinned). This tests the whole configuration, not the effect of one flag.

I did not re-quantize the original MXFP4 expert weights. Even with `--exact on`, this version explicitly reports that the model uses an approximate path. These runs do not establish numerical equivalence to the reference implementation.

## How to read the numbers

- **First text:** client wall time from submitting a local streaming request to the first nonempty content, excluding model load. No concurrent clients or prompt caching.
- **Decode:** [tqLLM’s rate](https://github.com/turbo-tan/tqllm/blob/490cb35f6df5d48db4e3d6a44b0fcb1c61d46d24/tools/serve/session.hpp#L1586-L1587) is `(output_tokens − 1) × 1000 / decode_ms`. The first token belongs to prefill.
- **Reads:** change in the server process’s Linux `/proc/PID/io` `read_bytes` from first text to final timings, divided by the same number of decode intervals and by 1,048,576. This is storage traffic attributed to the process, not a direct measurement of GPU stall time.
- **GPU:** mean of `nvidia-smi` utilization samples roughly two seconds apart during decode. It measures device activity, not percentage of peak compute throughput.

## Reproduce the tables without a GPU

Run `python3 analysis.py` in this folder. It reads [results.csv](results.csv), checks the timing arithmetic and prints the medians and decode ranges, with the upstream check counts on stderr. Round 0 denotes warm-up. Each other row is timestamped at completion. A blank grade means the request was timed only.

## Rerun on a dedicated Linux host

I used Ubuntu 26.04.1, a Ryzen 7 9800X3D, 96 GB DDR5, one RTX 5090 32 GB with a 400 W limit, NVIDIA driver 620.70.06, CUDA toolkit 13.1.115 and GCC 15.2.0. The commands below assume Bash, CMake, Ninja, Python 3.10+, Git, the Hugging Face CLI and a compatible CUDA build environment. Allow room for a 258 GB download and substantial disk reads during inference. Check the [model terms](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview/blob/bc99044e7a0f40f04f349437a65aa4d4677124fc/LICENSE.md) before downloading.

Start in this study directory. Build on the pinned source, then apply the patch **without changing the base commit**. The reported engine revision alone cannot identify a patched binary.

```sh
study="$PWD"
mkdir flash-run && cd flash-run
hf download mistralai/NemoChonk-Flash-422B-A24B-Preview \
  --revision bc99044e7a0f40f04f349437a65aa4d4677124fc --local-dir model
git clone https://github.com/turbo-tan/tqllm.git tq
git -C tq checkout --detach 490cb35f6df5d48db4e3d6a44b0fcb1c61d46d24
build() {
  cmake -S tq -B "$1" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DTQLLM_CUDA=ON -DTQLLM_MOE_ENGINES=ON -DCMAKE_CUDA_ARCHITECTURES=120 &&
  cmake --build "$1" --target tqserve -j 4
}
build stock
git -C tq apply --check "$study/shared-expert-cache.patch"
git -C tq apply "$study/shared-expert-cache.patch"
build patched
```

For the stock checks, use `stock/tqserve` with the common options below and no `TQLLM_HOST_TIER` override. Try `--context 133120` and `--context 8192` with and without `--no-mtp`. Stop a successful server before the next launch.

```sh
common=(--model "$PWD/model" --host 127.0.0.1 --port 18080 --fit off
        --exact on --prompt-cache off --prefill-int8 off --reasoning off)
TQLLM_DEBUG=profile TQLLM_HOST_TIER=64 patched/tqserve "${common[@]}" \
  --context 133120 --no-mtp &
pid=$!
```

Once `curl -fsS http://127.0.0.1:18080/health` succeeds, run this in the same shell. The script refuses to overwrite a previous CSV. The PID must be the actual server, not a wrapper.

```sh
no_proxy=127.0.0.1 python3 "$study/benchmark.py" --tq tq --port 18080 --pid "$pid" --output rerun.csv
kill "$pid"
python3 "$study/analysis.py" rerun.csv
```

The warm-up and retrieval graders come from [tqLLM’s coherence gate](https://github.com/turbo-tan/tqllm/blob/490cb35f6df5d48db4e3d6a44b0fcb1c61d46d24/tools/coherence_gate.py). The local patch changes expert and prefill allocation in `nemochonk_cuda_impl.hpp`, `nemochonk_cuda_load.cpp`, `nemochonk_cuda_prefill.cpp` and `nemochonk_kv.cpp`. Based on [tqLLM](https://github.com/turbo-tan/tqllm) by David Y. Tan (turbo-tan). See [Apache 2.0](LICENSE) and the original [NOTICE](NOTICE).
