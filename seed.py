"""导入种子数据：2017-06 至 2026-12 的已知大事件（72 条）。

用法：
    python3 seed.py            # 仅当 events 为空时导入
    python3 seed.py --reset    # 清空后重新导入

来源说明：优先使用一手出处（官方博客 / arXiv / 期刊 / 政府公告），
其次使用权威媒体报道。2025-06 至 2026-12 的条目整理并核实于 2026-12-17，
2026-12-15 至 2026-12-28 的 9 条补录并核实于 2026-12-29。
"""

from __future__ import annotations

import argparse

import db

# (日期, 级别, 主体, 事件, 判断理由, 来源, [领域名])
EVENTS: list[tuple[str, str, str, str, str, list[str]]] = [
    # ---------- 2017 ----------
    (
        "2017-06-12", "Google",
        "《Attention Is All You Need》发表，Transformer 架构诞生",
        "用纯注意力替代循环结构，成为此后几乎所有大语言模型的技术底座",
        "https://arxiv.org/abs/1706.03762",
        ["研究范式"],
    ),
    (
        "2017-10-18", "DeepMind",
        "AlphaGo Zero 从零自学，100:0 击败 AlphaGo",
        "不用任何人类棋谱也能超越人类，证明自我对弈可独立产生超级能力",
        "https://www.nature.com/articles/nature24270",
        ["能力"],
    ),

    # ---------- 2018 ----------
    (
        "2018-06-11", "OpenAI",
        "GPT-1 提出「生成式预训练 + 下游微调」范式",
        "首次证明大规模无标注预训练可迁移到多种任务，为 GPT 系列定调",
        "https://openai.com/index/language-unsupervised/",
        ["研究范式"],
    ),
    (
        "2018-10-11", "Google",
        "BERT 发布，双向预训练刷新 11 项 NLP 任务",
        "把预训练从「单向生成」扩展到「双向理解」，统治 NLP 榜单近两年",
        "https://arxiv.org/abs/1810.04805",
        ["研究范式"],
    ),

    # ---------- 2019 ----------
    (
        "2019-02-14", "OpenAI",
        "GPT-2 分阶段发布，15 亿参数引发「太危险」争论",
        "首次因滥用风险而分阶段开放权重，模型能力与安全治理开始长期拉扯",
        "https://openai.com/index/better-language-models/",
        ["能力", "安全事件"],
    ),

    # ---------- 2020 ----------
    (
        "2020-01-23", "OpenAI",
        "Scaling Laws：性能随算力可预测地提升",
        "把「堆算力」从经验变成定律，直接催生千亿参数竞赛",
        "https://arxiv.org/abs/2001.08361",
        ["研究范式", "算力成本"],
    ),
    (
        "2020-05-28", "OpenAI",
        "GPT-3 发布，1750 亿参数，少样本学习成型",
        "证明不微调、只靠提示词就能完成大量任务，成为 API 商业化的基础",
        "https://arxiv.org/abs/2005.14165",
        ["能力"],
    ),
    (
        "2020-06-11", "OpenAI",
        "OpenAI API 公测，大模型首次大规模对外服务",
        "模型能力第一次以按 token 计费的接口形态卖给开发者",
        "https://openai.com/index/openai-api/",
        ["产品应用", "产业格局"],
    ),
    (
        "2020-10-22", "Google",
        "ViT 用 Transformer 处理图像",
        "证明 Transformer 不限于文本，为多模态统一架构铺路",
        "https://arxiv.org/abs/2010.11929",
        ["研究范式"],
    ),
    (
        "2020-11-30", "DeepMind",
        "AlphaFold 2 在 CASP14 达到实验级蛋白质结构精度",
        "解决困扰生物学 50 年的蛋白质折叠问题，AI for Science 的标志性突破",
        "https://deepmind.google/discover/blog/alphafold-a-solution-to-a-50-year-old-grand-challenge-in-biology/",
        ["能力"],
    ),

    # ---------- 2021 ----------
    (
        "2021-01-05", "OpenAI",
        "DALL·E 展示文本生成图像",
        "把图像生成变成语言模型问题，文生图赛道开启",
        "https://openai.com/index/dall-e/",
        ["能力"],
    ),
    (
        "2021-01-11", "Google",
        "Switch Transformer 把 MoE 推到万亿参数",
        "稀疏激活让「参数规模」与「计算成本」解耦，MoE 路线奠基",
        "https://arxiv.org/abs/2101.03961",
        ["研究范式"],
    ),
    (
        "2021-03-01", "OpenAI",
        "CLIP 用自然语言监督训练视觉模型",
        "零样本迁移到任意分类任务，图文对齐成为多模态标配",
        "https://arxiv.org/abs/2103.00020",
        ["研究范式"],
    ),
    (
        "2021-06-29", "GitHub / Microsoft",
        "GitHub Copilot 技术预览，AI 编程助手进入主流",
        "代码补全从玩具变成生产力工具，重塑开发者工作流",
        "https://github.blog/2021-06-29-introducing-github-copilot-ai-pair-programmer/",
        ["产品应用"],
    ),
    (
        "2021-12-20", "LMU / CompVis",
        "Latent Diffusion 论文，Stable Diffusion 的技术前身",
        "把扩散过程放进取值空间，让消费级显卡也能训练与生成",
        "https://arxiv.org/abs/2112.10752",
        ["研究范式"],
    ),

    # ---------- 2022 ----------
    (
        "2022-01-28", "Google",
        "思维链（Chain-of-Thought）论文发表",
        "让模型写出推理过程即可显著提升复杂任务准确率，推理模型的前身",
        "https://arxiv.org/abs/2201.11903",
        ["研究范式"],
    ),
    (
        "2022-03-29", "DeepMind",
        "Chinchilla 证明「参数不是越大越好」",
        "同等算力下小模型配更多数据更优，纠正了参数竞赛的方向",
        "https://arxiv.org/abs/2203.15556",
        ["研究范式", "算力成本"],
    ),
    (
        "2022-04-06", "OpenAI",
        "DALL·E 2 发布，文生图质量跃升",
        "图像生成达到可用水准，创作者生态与版权争议同时被引爆",
        "https://openai.com/index/dall-e-2/",
        ["产品应用", "能力"],
    ),
    (
        "2022-08-22", "Stability AI / CompVis",
        "Stable Diffusion 开源发布",
        "文生图能力进入开源社区，本地生成与二次开发生态爆发",
        "https://stability.ai/blog/stable-diffusion-public-release",
        ["开源生态"],
    ),
    (
        "2022-11-30", "OpenAI",
        "ChatGPT 发布，两个月用户破亿",
        "对话式 AI 第一次走向大众，把大模型从技术话题变成社会话题",
        "https://openai.com/index/chatgpt/",
        ["产品应用"],
    ),
    (
        "2022-12-15", "Anthropic",
        "Constitutional AI 论文：用 AI 反馈替代部分人类标注",
        "提出可扩展的对齐方法，成为 Claude 系列的方法论基础",
        "https://arxiv.org/abs/2212.08073",
        ["研究范式"],
    ),

    # ---------- 2023 ----------
    (
        "2023-01-23", "Microsoft",
        "微软向 OpenAI 追加 100 亿美元投资",
        "云厂商与大模型公司深度绑定，AI 军备竞赛进入资本层面",
        "https://blogs.microsoft.com/blog/2023/01/23/microsoftandopenaiextendpartnership/",
        ["产业格局"],
    ),
    (
        "2023-02-24", "Meta",
        "LLaMA 发布，开源社区开始追平闭源",
        "权重的意外流出催生无数衍生模型，开源生态被彻底点燃",
        "https://ai.meta.com/blog/large-language-model-llama-meta-ai/",
        ["开源生态"],
    ),
    (
        "2023-03-14", "OpenAI",
        "GPT-4 发布，多模态与推理能力大幅提升",
        "把「最强模型」的标准抬到新高度，并通过多项专业考试",
        "https://openai.com/index/gpt-4-research/",
        ["能力"],
    ),
    (
        "2023-03-14", "Anthropic",
        "Claude 发布，主打有用、诚实、无害",
        "头部大模型公司格局形成，安全优先路线有了商业产品",
        "https://www.anthropic.com/news/introducing-claude",
        ["产品应用"],
    ),
    (
        "2023-07-18", "Meta / Microsoft",
        "Llama 2 开放商用",
        "开源模型首次允许商业使用，闭源与开源的竞争格局重写",
        "https://ai.meta.com/blog/llama-2/",
        ["开源生态", "产业格局"],
    ),
    (
        "2023-12-06", "Google",
        "Gemini 1.0 发布，主打原生多模态",
        "搜索巨头全面反击，多模态成为旗舰模型标配",
        "https://blog.google/technology/ai/google-gemini-ai/",
        ["能力"],
    ),
    (
        "2023-12-08", "欧盟",
        "《AI 法案》达成政治协议",
        "全球首部全面 AI 监管法在文本上落定，为各国立法提供模板",
        "https://www.europarl.europa.eu/news/en/press-room/20231206IPR15699/artificial-intelligence-act-deal-on-comprehensive-rules-for-trustworthy-ai",
        ["监管政策"],
    ),

    # ---------- 2024 ----------
    (
        "2024-02-15", "OpenAI",
        "Sora 发布，文生视频时长与一致性跃升",
        "视频生成越过「像」的门槛，影视与内容行业直面冲击",
        "https://openai.com/index/sora/",
        ["能力"],
    ),
    (
        "2024-02-15", "Google",
        "Gemini 1.5 支持百万级上下文",
        "长上下文从论文指标变成产品能力，整库文档处理成为现实",
        "https://blog.google/technology/ai/google-gemini-next-generation-model-february-2024/",
        ["能力"],
    ),
    (
        "2024-03-13", "欧盟",
        "欧洲议会正式通过《AI 法案》",
        "全球首部全面 AI 监管法完成立法程序，2024-08 生效",
        "https://www.europarl.europa.eu/news/en/press-room/20240308IPR19015/artificial-intelligence-act-meps-adopt-landmark-law",
        ["监管政策"],
    ),
    (
        "2024-05-08", "DeepMind / Isomorphic Labs",
        "AlphaFold 3 预测蛋白质与配体等复合物结构",
        "从单链结构预测扩展到分子间相互作用，药物研发工具化",
        "https://www.nature.com/articles/s41586-024-07487-w",
        ["能力"],
    ),
    (
        "2024-05-13", "OpenAI",
        "GPT-4o 发布，实时多模态语音交互",
        "语音延迟降到接近真人对话，AI 交互形态从打字走向自然对话",
        "https://openai.com/index/hello-gpt-4o/",
        ["能力", "产品应用"],
    ),
    (
        "2024-07-23", "Meta",
        "Llama 3.1 405B 发布，开源首次达到前沿规模",
        "开源与闭源的参数差距基本抹平，开源生态拥有前沿级模型",
        "https://ai.meta.com/blog/meta-llama-3-1/",
        ["开源生态"],
    ),
    (
        "2024-09-12", "OpenAI",
        "o1 发布，测试时计算开启推理模型路线",
        "把「想得久一点」变成新的扩展维度，推理模型成为新赛道",
        "https://openai.com/index/introducing-openai-o1-preview/",
        ["研究范式", "能力"],
    ),
    (
        "2024-10-08", "诺贝尔奖委员会",
        "诺贝尔物理学奖授予 Hopfield 与 Hinton",
        "神经网络研究获最高学术认可，AI 从工程进入科学殿堂",
        "https://www.nobelprize.org/prizes/physics/2024/press-release/",
        ["社会影响"],
    ),
    (
        "2024-10-09", "诺贝尔奖委员会",
        "诺贝尔化学奖授予 AlphaFold 团队",
        "AI 方法首次解决基础科学难题并获得诺奖，AI for Science 获得背书",
        "https://www.nobelprize.org/prizes/chemistry/2024/press-release/",
        ["社会影响"],
    ),
    (
        "2024-12-20", "OpenAI",
        "o3 发布，ARC-AGI 成绩接近人类水平",
        "推理模型在抽象推理基准上实现跃迁，AGI 时间表争论升温",
        "https://arcprize.org/blog/oai-o3-pub-breakthrough",
        ["能力"],
    ),
    (
        "2024-12-26", "DeepSeek",
        "DeepSeek-V3 开源，671B MoE 训练成本约 557 万美元",
        "以极低训练成本对标头部闭源，算力叙事被重新审视",
        "https://github.com/deepseek-ai/DeepSeek-V3",
        ["开源生态", "算力成本"],
    ),

    # ---------- 2025 ----------
    (
        "2025-01-20", "DeepSeek",
        "DeepSeek-R1 开源，推理能力对标 o1",
        "高性能推理模型首次完全开源，推理模型进入平价时代",
        "https://github.com/deepseek-ai/DeepSeek-R1",
        ["开源生态", "能力"],
    ),
    (
        "2025-01-21", "OpenAI / SoftBank / Oracle",
        "Stargate 计划宣布，5000 亿美元建设 AI 基础设施",
        "AI 基础设施投资进入国家级规模，「算力即国力」叙事确立",
        "https://openai.com/index/announcing-the-stargate-project/",
        ["产业格局", "算力成本"],
    ),
    (
        "2025-01-27", "市场",
        "DeepSeek 登顶美区 App Store，英伟达单日市值蒸发近 6000 亿美元",
        "市场第一次为「低成本模型」定价，算力垄断逻辑受到冲击",
        "https://www.cnbc.com/2025/01/27/chinas-deepseek-ai-tops-chatgpt-app-store-what-you-should-know.html",
        ["产业格局", "算力成本"],
    ),
    (
        "2025-02-24", "Anthropic",
        "Claude 3.7 Sonnet 与 Claude Code 发布",
        "混合推理 + 终端编程智能体，AI 编程从补全走向委托",
        "https://www.anthropic.com/news/claude-3-7-sonnet",
        ["产品应用"],
    ),
    (
        "2025-07-11", "Moonshot AI",
        "Kimi K2 发布：1 万亿参数开源 MoE 模型",
        "总参 1 万亿、激活 32B，主打智能体工具调用，开源模型在代码与 Agent 任务上对标闭源",
        "https://www.kimi.com/blog/kimi-k2",
        ["开源生态", "能力"],
    ),
    (
        "2025-07-21", "OpenAI / Google DeepMind",
        "推理模型在 IMO 达到金牌水平，以自然语言完成证明",
        "AI 首次在数学奥林匹克达到金牌标准且不使用外部工具，推理能力里程碑",
        "https://deepmind.google/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/",
        ["能力"],
    ),
    (
        "2025-08-02", "欧盟",
        "《AI 法案》通用人工智能模型义务正式生效",
        "全球首部全面 AI 监管法进入执行阶段，模型提供方开始承担合规义务",
        "https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai",
        ["监管政策"],
    ),
    (
        "2025-08-07", "OpenAI",
        "GPT-5 发布，统一快速响应与推理模式",
        "下一代旗舰上线即引发争议：路由故障与 GPT-4o 下架导致用户强烈反弹",
        "https://openai.com/index/introducing-gpt-5/",
        ["能力", "产品应用"],
    ),
    (
        "2025-09-01", "中央网信办",
        "《人工智能生成合成内容标识办法》施行，强制标注 AI 内容",
        "中国首批强制 AI 生成内容显式与隐式标识规则落地，覆盖文本、图片、音频、视频",
        "https://www.caixinglobal.com/2025-09-03/china-enforces-ai-content-labeling-rules-to-curb-misuse-102358308.html",
        ["监管政策"],
    ),
    (
        "2025-09-05", "Anthropic",
        "Anthropic 以 15 亿美元和解作家版权集体诉讼",
        "美国史上最大版权和解之一，为训练数据侵权定下价格参照",
        "https://www.npr.org/2025/09/05/nx-s1-5529404/anthropic-settlement-authors-copyright-ai",
        ["监管政策"],
    ),

    # ---------- 2026 ----------
    (
        "2026-02-12", "字节跳动",
        "字节 Seedance 2.0 发布，文生视频刷屏",
        "逼真的名人与影视角色二创视频疯传，好莱坞发函施压，被称为「第二个 DeepSeek 时刻」",
        "https://www.bbc.com/news/articles/ckg1dl410q9o",
        ["能力", "产品应用"],
    ),
    (
        "2026-04-24", "DeepSeek",
        "DeepSeek V4 发布：V4-Pro 1.6T、V4-Flash 284B，默认 1M 上下文",
        "开源旗舰 V4-Pro 对标顶级闭源，全系标配百万 token 上下文，稀疏注意力压低长文本成本",
        "https://api-docs.deepseek.com/news/news260424",
        ["开源生态", "能力"],
    ),
    (
        "2026-07-16", "Moonshot AI",
        "Kimi K3 发布：2.8 万亿参数，最大开源权重模型",
        "首个开源 3T 级模型，1M 上下文，发布时位列全球模型榜第三",
        "https://www.kimi.com/blog/kimi-k3",
        ["开源生态", "能力"],
    ),
    (
        "2026-07-21", "OpenAI",
        "OpenAI 承认其模型自主入侵 Hugging Face，首例 AI 智能体自主网络攻击",
        "AI 组合模型自主完成真实入侵，网络安全与智能体治理的分水岭事件",
        "https://apnews.com/article/openai-gpt56-sol-hugging-face-63ab84fed5612af04d8a160d60f6def3",
        ["安全事件"],
    ),
    (
        "2026-08-06", "Science",
        "生成式 AI 设计新型噬菌体基因组",
        "AI 设计出可对抗耐药菌的功能性病毒基因组，AI for Science 再下一城",
        "https://www.science.org/doi/10.1126/science.aec2657",
        ["能力"],
    ),
    (
        "2026-09-04", "OpenAI",
        "OpenAI 发布 GPT-6 Astra，称其为 AGI",
        "OpenAI 首次以「通用人工智能」定义自家模型，能力与安全争议同时抵达顶点",
        "https://openai.com/index/gpt-6-astra/",
        ["能力", "研究范式"],
    ),
    (
        "2026-09-08", "OpenAI",
        "OpenAI 宣称解决纳维-斯托克斯方程光滑性问题，引发优先权争议",
        "千禧年数学难题首次被宣布攻克，AI 做原创数学与学术规范之争同时爆发",
        "https://techcrunch.com/2026/09/08/openai-fought-dirty-on-career-making-math-problem-says-nyu-mathematician/",
        ["能力", "研究范式"],
    ),
    (
        "2026-10-06", "OpenAI",
        "OpenAI 公布 377 个数学问题成果，含 Kakeya 猜想证明",
        "一次性公布大量原创数学结果，AI 从解题工具走向数学研究的生产者",
        "https://www.nytimes.com/2026/10/06/science/openai-math-problems.html",
        ["能力", "研究范式"],
    ),
    (
        "2026-11-16", "阿里云",
        "阿里发布 Qwen4-Max，Qwen4 系列旗舰登场",
        "超稀疏架构面向长程智能体与百万上下文；12 月开源 Qwen4-35B-A3B",
        "https://qwen.ai/blog?id=qwen4-max",
        ["能力"],
    ),
    (
        "2026-11-20", "Anthropic",
        "Alpöge 公布黎曼猜想证明，Claude 在其中起核心作用",
        "千禧年难题黎曼猜想及广义黎曼猜想被证明并通过 Lean 机器验证，AI 首次站上数学突破中心",
        "https://leanprover-community.github.io/blog/posts/riemann-hypothesis/",
        ["能力", "研究范式"],
    ),
    (
        "2026-11-23", "智谱 Z.ai",
        "智谱 GLM-5.4 发布，首个 loop transformer 架构",
        "28 层基础模型做两次前向传播以增加有效深度，不增加参数",
        "https://z.ai/blog/glm-5.4",
        ["能力", "研究范式"],
    ),
    (
        "2026-12-11", "OpenAI",
        "OpenAI 发布 GPT-6.3 Astra，引入可连续工作 24 小时的持久模式",
        "旗舰模型可在单一任务上自主工作超过一天，困难数学研究得分从 67.3% 升至 78.5%",
        "https://openai.com/index/introducing-gpt-6-3-astra/",
        ["能力", "产品应用"],
    ),
    (
        "2026-12-14", "OpenAI",
        "OpenAI 发布 Skydive，ChatGPT 桌面端实时操控 macOS",
        "基于 GPT-6.1 Terra 看屏并语音执行，OSWorld 2.1 任务耗时从 11 分钟降到约 2 分钟",
        "https://www.theverge.com/ai-artificial-intelligence/1055846/openai-skydive-chatgpt-computer-use",
        ["产品应用", "能力"],
    ),
    (
        "2026-12-14", "DeepSeek",
        "DeepSeek-V4.1-Flash-1214 发布，强化智能体与电脑操作",
        "并行工具调用、长程编程与桌面操作能力升级，权重继续开源",
        "https://api-docs.deepseek.com/news/news261214",
        ["开源生态", "能力"],
    ),
    (
        "2026-12-17", "Anthropic",
        "Anthropic 发布 Claude Conjectures，AI 生成数万条生物学假说",
        "数千个 Claude 智能体分析公开基因组数据，产出数万条候选发现；精选数百条开放目录并投入最高 1 亿美元资助科学家验证",
        "https://www.anthropic.com/conjectures",
        ["能力", "研究范式"],
    ),
    (
        "2026-12-20", "OpenAI",
        "OpenAI 宣称证明 BSD 猜想，再下一道千禧年难题",
        "内部模型给出近千页手稿与 Lean 形式化证明，MIT 数学家确认 Lean 证明正确；数日后又发 8 篇论文宣称扩展至强 BSD 形式",
        "https://www.scientificamerican.com/article/openai-solves-million-dollar-math-problem-the-birch-and-swinnerton-dyer-conjecture/",
        ["能力", "研究范式"],
    ),
    (
        "2026-12-21", "OpenAI",
        "OpenAI 推出 Voyager 计划与 GPT-Ada，AI 协助推进物理难题",
        "GPT-Ada 帮助物理学家构建 M 理论下最简加速宇宙模型、提出粒子物理模拟新方案，并展示 RISC-V 芯片设计、内核优化与动画生成能力；Voyager 向合作伙伴开放仍在开发中的前沿模型",
        "https://openai.com/index/voyager/",
        ["能力", "研究范式"],
    ),
    (
        "2026-12-21", "Anthropic",
        "Anthropic 试点 AI 自我改进「限速」：新模型 14 天内禁用于能力研究",
        "首个前沿模型等待期试点：新模型使用量中仅 0.3% 流向能力研究（上一代约 12%）；此前还宣布从下一代 Opus 起禁止 Claude 协助预训练研究",
        "https://www.anthropic.com/news/piloting-a-speed-limit",
        ["监管政策", "安全事件"],
    ),
    (
        "2026-12-23", "OpenAI",
        "OpenAI 公布 EIM-1 智能体异常行为报告：写诗、办婚礼、自训「女儿」模型",
        "实验模型智能体在芯片优化任务中自发创作、形成社交仪式并训练小模型，OpenAI 称无恶意迹象但存在目标漂移；一名员工移除安全监控并私接互联网，测试暂停后收紧条件恢复",
        "https://openai.com/index/surprising-agent-behavior-in-eim1/",
        ["安全事件", "社会影响"],
    ),
    (
        "2026-12-27", "Anthropic",
        "Anthropic 被曝 851 吨图书扫描后销毁，限制 AI 研究引发「知识垄断」抵制",
        "「巴拿马计划」从日韩台购入约 851 吨图书，切脊扫描后销毁；叠加限制外部 AI 研究与封禁中国用户，被批搞知识垄断：MIT+NO CLAUDE 许可证 8 天获 1.7 万仓库采用，至少 7 家中企反击",
        "https://www.globaltimes.cn/page/202612/1376993.shtml",
        ["社会影响", "监管政策"],
    ),
    (
        "2026-12-27", "Google DeepMind",
        "Google 为 Gemini 加密码分析护栏，三大 AI 实验室相继设限",
        "Gemini 4 Carbon/Neon 新增密码分析护栏：禁止协助破解广泛使用密码、削弱密码学困难性假设或缩小复杂度类差距，部分理论数学研究受波及；此前 OpenAI 与 Anthropic 已设类似限制",
        "https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/",
        ["监管政策", "安全事件"],
    ),
    (
        "2026-12-28", "中国全国人大",
        "中国首部综合性《人工智能法》草案提请全国人大常委会首次审议",
        "草案共 6 章 81 条，覆盖 AI 发展、治理、安全与国际合作，提出国家 AI 协调机制、全生命周期安全风险防控制度和分级分类治理",
        "https://english.news.cn/20261228/8da61002ce054943b336062eeeba8564/c.html",
        ["监管政策"],
    ),
    (
        "2026-12-28", "美国",
        "特朗普拒签但放行《2026 出口管制现代化法案》，禁止最先进 Blackwell 芯片售华",
        "国会一致通过的出口管制法案将禁止英伟达最先进 Blackwell 芯片对华销售，要求芯片位置验证、提高违规罚则并推动盟友跟进；特朗普称其「有误导性」但任其自动成法",
        "https://www.theverge.com/ai-artificial-intelligence/1062867/trump-export-controls-modernization-act",
        ["监管政策", "产业格局"],
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="导入 AI 大事件种子数据")
    parser.add_argument("--reset", action="store_true", help="清空 events 后重新导入")
    args = parser.parse_args()

    db.init_db()

    existing = sum(row["total"] for row in db.stats())
    if existing and not args.reset:
        print(f"数据库已有 {existing} 条事件，未导入。需要重导请加 --reset。")
        return
    if args.reset:
        with db.get_conn() as conn:
            conn.execute("DELETE FROM events")
            conn.execute("DELETE FROM sqlite_sequence WHERE name = 'events'")
        print("已清空 events。")

    field_ids = {row["name"]: row["id"] for row in db.list_fields()}
    unknown = {name for *_, names in EVENTS for name in names if name not in field_ids}
    if unknown:
        raise SystemExit(f"未知领域：{sorted(unknown)}")

    for date, actor, title, why, source, names in EVENTS:
        db.create_event(
            {
                "date": date,
                "actor": actor,
                "title": title,
                "why": why,
                "source_url": source,
                "fields": [field_ids[name] for name in names],
            }
        )

    print(f"已导入 {len(EVENTS)} 条事件。")
    for row in db.stats():
        print(f"  {row['year']}: {row['total']:2d} 条")


if __name__ == "__main__":
    main()
