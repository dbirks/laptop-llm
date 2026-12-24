# 4B plain-decoding baseline summary

All runs used the same GGUF, fixed prompt files, 64 generated tokens, greedy decoding, and a 112-token context. InferZero used its host prebuilt package; llama.cpp used Vulkan offload. These are host results, not Docker-container results.

| Engine | Prompt | Prompt tokens | Prompt speed | Generation speed | TTFT | Quality |
|---|---|---:|---:|---:|---:|---|
| InferZero | coding | 26 | 275.3 t/s | 22.24 t/s | 94.4 ms | Fail: repeated function definition |
| llama.cpp | coding | 26 | 15.9 t/s | 10.7 t/s | Not reported | Fail: truncated thinking trace, no function |
| InferZero | prose | 17 | 181.4 t/s | 22.19 t/s | 93.7 ms | Pass: coherent three-sentence answer |
| llama.cpp | prose | 17 | 38.8 t/s | 11.2 t/s | Not reported | Fail: truncated thinking trace, no answer |

The short 112-token context is a material limitation for llama.cpp reasoning output. Future iterations should compare both engines at larger context sizes as well as at this baseline size, without treating these speed figures as quality-equivalent results.
