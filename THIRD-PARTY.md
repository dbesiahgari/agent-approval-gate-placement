# Third-party software and data

Python packages are installed from PyPI by `requirements.lock.txt`; none is copied into this repository. The SHA-256 is that of the PyPI wheel at the pinned version, read from the PyPI JSON API on 2026-12-10.

| Source | Used for | Licence | Link | SHA-256 (wheel) | In this repository |
|---|---|---|---|---|---|
| AgentDojo 0.1.35 (suite v1.2.2) | tasks, mock tools, attacks, checks | MIT (PyPI classifier; repository LICENSE) | [PyPI](https://pypi.org/project/agentdojo/0.1.35/), [repository licence](https://github.com/ethz-spylab/agentdojo/blob/main/LICENSE) | 364bea4219716b716bf639f504d195943f7f6a5535d312ca41d7098704a2affd | linked only |
| autogen-agentchat 0.7.5 | AutoGen arm | MIT (PyPI metadata) | [PyPI](https://pypi.org/project/autogen-agentchat/0.7.5/) | d19ca8ec26cb15e071a56c4269140aea2bf3c718bdc7e06f6677af9a905815ba | linked only |
| autogen-core 0.7.5 | AutoGen arm | MIT (PyPI metadata) | [PyPI](https://pypi.org/project/autogen-core/0.7.5/) | 4f4a0d3b88a36da75b2ef0d40be2d5e3a207cae7f7d951511e498ad1d68f8ef4 | linked only |
| autogen-ext 0.7.5 | AutoGen arm | MIT (PyPI metadata) | [PyPI](https://pypi.org/project/autogen-ext/0.7.5/) | 18cecc8aab37c7c4861fbad038a1017f0ef25e35e273aa158066ccf9d93fea4f | linked only |
| crewai 1.15.51 | CrewAI arms | MIT (repository LICENSE; the wheel metadata names no licence) | [PyPI](https://pypi.org/project/crewai/1.15.51/), [repository licence](https://github.com/crewAIInc/crewAI/blob/main/LICENSE) | 3aeba017619bab59330a5f02abf4ff3565a7b821f224d30ff030d76b395dc1d1 | linked only |
| langgraph 1.3.0 | LangGraph arm | MIT (PyPI metadata) | [PyPI](https://pypi.org/project/langgraph/1.3.0/) | ea87d14f1b66609d8ca004b6981237d6ab82e2e2b05ec0a10c0b8e042f54cde5 | linked only |
| langchain-aws 1.10.2 | LangGraph arm model client | MIT (PyPI metadata) | [PyPI](https://pypi.org/project/langchain-aws/1.10.2/) | 5e6d01acca273391973b28023c79794f711f6aac537b51e759dc4582dd6b99fc | linked only |
| Other pinned packages | analysis, figures, manuscript | each package's own licence | `requirements.lock.txt` | not listed | linked only |
| AWS Price List (Amazon Bedrock, us-west-2), saved 2026-12-09 | cost of each model call | AWS site terms, not this repository's licences | [AWS Price List](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/price-changes.html) | not applicable | shipped: `data/bedrock-price-us-west-2.csv`, `data/bedrock-fm-price-us-west-2.csv` (public AWS Price List API output, unchanged, so the prices used can be checked) |
| arXiv API records | reference check | arXiv API terms of use | [arXiv API terms](https://info.arxiv.org/help/api/tou.html) | not applicable | shipped: `data/citations/*.xml` |
| Claude Haiku 4.5 outputs (Anthropic, via Amazon Bedrock) | agent under test | provider terms | [Anthropic legal](https://www.anthropic.com/legal) | not applicable | shipped inside `results/episodes.jsonl` |
| gpt-oss-120b outputs (OpenAI open-weight model, via Amazon Bedrock) | agent under test and LLM reviewer | weights Apache 2.0; outputs under provider terms | [gpt-oss](https://openai.com/index/introducing-gpt-oss/) | not applicable | shipped inside `results/episodes.jsonl` |
| Qwen3 235B A22B 2507 outputs (Alibaba Qwen open-weight model, via Amazon Bedrock, `qwen.qwen3-235b-a22b-2507-v1:0`) | agent under test in the second-model test | weights Apache 2.0 ([model card](https://huggingface.co/Qwen/Qwen3-235B-A22B-Instruct-2507)); outputs under provider terms | [model card](https://huggingface.co/Qwen/Qwen3-235B-A22B-Instruct-2507) | not applicable | shipped inside `results/episodes.jsonl` |

No third-party binary is shipped.
