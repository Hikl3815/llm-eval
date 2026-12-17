# Local QA evaluation

[简体中文](#简体中文) · [Questions](cases.json) · [Raw outputs](reports) · [Scoring code](run.py)

**A correct citation can accompany a wrong answer.** Asked about the price of a cache, the sentence selector returned “Invalidate entries after updating the index.” The sentence exists in the right document, but the notes never mention a price.

This AI-assisted learning project compares two response strategies using the same five bilingual paragraphs and ten hand-written questions. Seven cases have a target paragraph. Three deliberately lack an answer. All results below come from local CPU inference. The development questions informed prompt changes, so they do not measure generalization.

## Results

| Run | Target cited / 7 | Explicit abstention or no hit / 3 negatives | Answers on negatives | Invalid or rejected / 10 |
| --- | ---: | ---: | ---: | ---: |
| [Generate claims and check quotes](reports/generate.json) | 5 | 1 | 1 | 2 |
| [First selection attempt](reports/unconstrained-selection.json) | 1 | 1 | 1 | 6 |
| [Schema-constrained selection](reports/extract.json) | 6 | 1 | 2 | 0 |

The first selection attempt used a different prompt and no integer schema. Its trace is retained for debugging. The CLI reproduces the first and last rows. Both the prompt and output constraints changed, so this comparison cannot isolate the schema's effect.

- Retrieval ranked the target first on 6 of 7 positives. The query `speed` found nothing. The unrelated query `astronaut` also returned no hits. Each run therefore made 8 model calls.
- Target citation counts require all emitted claims to cite the expected paragraph. A placeholder claim such as `answer` can pass this structural check. This is **not answer accuracy**.
- The selector returned a real but incomplete sentence for p95. It also emitted answers to both unsupported questions that had vocabulary overlap. A rejected response is tracked separately from abstention.
- Per-question times include retrieval, the gateway and local inference, excluding model startup. Single runs on this machine do not establish throughput.

## Reproduce

Use Python 3.10+, JDK 21 and [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13397). Download [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf) separately. Model SHA-256 is `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`. Save it as model.gguf in the parent folder. Use the same parent directory for all three repositories.

```sh
git clone https://github.com/Hikl3815/knowledgehub.git
git clone https://github.com/Hikl3815/llm-gateway.git
git clone https://github.com/Hikl3815/llm-eval.git
```

Start the following two processes in separate terminals from that directory. Keep both services local.

```sh
llama-server -m model.gguf --host 127.0.0.1 --port 18080 -c 4096 -t 4 -np 1 --alias local
```

```sh
java llm-gateway/Gateway.java
```

In a third terminal run the following. No pip dependencies are needed. Use a trusted KnowledgeHub checkout because the runner imports its Python modules. Model settings are temperature 0, seed 42 and a 160-token reply limit.

```sh
cd llm-eval
python -m unittest -v
python run.py --mode generate --out baseline.json
python run.py --mode extract --out selection.json
```

Stop the gateway and model server with Ctrl+C. Numerical differences between builds may change the selected sentence. The [four scoring tests](test_run.py) run without either service.

## 简体中文

先看 [10 道问题](cases.json)，再看[逐题记录](reports/extract.json)。其中 7 道有对应段落，3 道没有答案。检索首位找到 6 个目标段落。限制模型只能选择句子后，格式错误减少了，但有两道没答案的问题仍被错误作答。样本很小，而且用于调整提示词，只能用于开发检查。

建议独立练习时先新增一批没有参与调试的问题，冻结题目与判分规则，再比较两个版本。分别记录段落是否命中、回答是否完整和无答案时是否拒答。请保留失败案例。
