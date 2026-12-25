# 4B plain-decoding baseline summary

All runs used the same GGUF, fixed prompt files, greedy decoding, and a 112-token context. The llama.cpp rows include original and instrumented-repeat measurements; the repeats used a 64-token generation limit. InferZero used its host prebuilt package; llama.cpp used Vulkan offload. These are host results, not Docker-container results.

| Engine / run | Prompt | Prompt tokens | Prompt speed | Generation speed | TTFT | Quality |
|---|---|---:|---:|---:|---:|---|
| InferZero (original) | coding | 26 | 275.3 t/s | 22.24 t/s | 94.4 ms | Fail: repeated function definition |
| llama.cpp (original) | coding | 26 | 15.9 t/s | 10.7 t/s | Not captured by original wrapper | Fail: truncated thinking trace, no function |
| llama.cpp (instrumented repeat) | coding | 26 | 45.2 t/s | 11.4 t/s | 2.787 s process start; 0.279 s after thinking | Fail: truncated thinking trace, no function |
| InferZero (original) | prose | 17 | 181.4 t/s | 22.19 t/s | 93.7 ms | Pass: coherent three-sentence answer |
| llama.cpp (original) | prose | 17 | 38.8 t/s | 11.2 t/s | Not captured by original wrapper | Fail: truncated thinking trace, no answer |
| llama.cpp (instrumented repeat) | prose | 17 | 34.8 t/s | 11.2 t/s | 2.760 s process start; 0.268 s after thinking | Fail: truncated thinking trace, no answer |

The original llama.cpp logs did not include TTFT/RSS instrumentation. The separately labeled instrumented repeats measured maximum RSS of 2.903 GiB for coding and 2.903 GiB for prose; original and repeat logs and metrics are retained under `results/raw/`.

The short 112-token context is a material limitation for llama.cpp reasoning output. Future iterations should compare both engines at larger context sizes as well as at this baseline size, without treating these speed figures as quality-equivalent results.
