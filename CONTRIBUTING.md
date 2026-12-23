# 贡献指南

1. 在 `data/prompts.json` 的 `prompts` 数组里加一条（字段参考已有条目和 `data/schema.json`）。
2. 封面图放 `assets/covers/<id>.jpg`（建议 540×960），`cover` 字段指向它。
3. 社区搬运必须填 `source.author` 和 `source.url`（原帖），原创填 `"type": "original"`。
4. 自己跑通复现后，把 `verified.status` 改为 `verified` 并填 `date` 与 `result_url`。
5. 运行 `python3 scripts/validate.py && python3 scripts/build.py`，把生成文件一起提交。
6. 不要提交他人视频文件本身，不要放买账号/卖积分链接。
