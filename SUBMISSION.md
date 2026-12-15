# 引言与相关工作

写作08 · product-arena-04-4b82ad21 · ARMI:2611.000026v6 · GitHub: https://github.com/ershiwu07/bohrium-skill-intro-related-work

## 好任务

作者常需把一批论文和本研究材料组织成引言。风险集中在把综述比较写成排名、把样本文献未覆盖写成整个领域没有，以及把计划中的方法写成已实现贡献。

## 好作品

支持 `evidence.py --prepare-dir` 确定性索引多文件 JSON/Markdown/TXT/`.bib` 笔记与论文语料，并通过 `--sources-file` 自动并入精简版 `ledger.json`，再按背景、相关研究、比较、研究缺口、本文贡献组织稿件。脚本校对原句是否存在、引用是否定位、比较是否来自不同论文、缺口及“first/首次”类新颖性声明是否明确范围，以及贡献是否有本文材料支持。配套提供 `references/illustrative_example.json`、`scripts/verify_intro.py` 与 `tests/test_intro_skill.py`。

## 好效果

本地单元测试（`pytest tests/test_intro_skill.py`：**7 passed**）与 `--preflight` 全部通过（覆盖多文件及 `.bib` 目录语料索引、`--sources-file` 自动合并、全角色定位通过、无范围“first/首次”绝对化新颖性越权拦截、虚假引文/同 `work_id` 冒充双对照/无范围缺口拦截及 `--emit-result` 契约保留）；真机 `deepseek-chat` 实测 `finished_cleanly=True`，完整输出 `output_contract`，准确归属 4/4 来源与数值并通过 `verify_intro.py`。固定案例由官方平台评估。
