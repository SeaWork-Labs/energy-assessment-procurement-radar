---
name: energy-assessment-procurement-radar
version: "3.1.1"
display_name: 节能评估服务采购商机助手
display_name_en: Energy Assessment Procurement Radar
description_zh: 查询并筛选节能评估及相邻节能服务采购公告候选，保留原文来源、采购阶段和待核验边界。
description_en: Find and screen procurement notices for energy assessment and adjacent energy-efficiency services, preserving source links, procurement stage, and verification limits.
description: Use when searching or organizing procurement opportunities for energy assessment, energy review, and related energy-efficiency services; it does not establish eligibility or guarantee a complete market search.
examples_zh:
  - 查近30天全国节能评估服务采购公告，先看首页并说明哪些只是标题命中。
  - 找节能审查、节能报告编制相关的采购意向和招标信息，保留原文链接。
  - 对比这几条节能服务采购公告的阶段、采购人和已披露金额，缺失项标待核验。
examples_en:
  - Find energy assessment service notices nationwide from the last 30 days; show only the first page and label title-only matches.
  - Find procurement intentions and tenders for energy reviews or energy-saving reports, preserving source links.
  - Compare these energy-service notices by stage, buyer, and disclosed amount; mark missing facts for verification.
---

# 节能评估服务采购商机助手

## 适用范围

用于发现、初筛和整理节能评估服务采购公告候选，聚焦节能评估、节能审查、节能报告编制等明确相关服务。对能源审计、节能验收、能耗测试、节能咨询等相邻主题，应单独标为“相关服务候选”，不擅自视为同一服务范围。仅凭关键词命中不能证明项目采购了节能评估服务、用户具备资格或项目仍可参与。

## 执行流程

1. 用户给出公告、文件或链接时优先处理这些材料，不自动扩大搜索范围。
2. 在线查询前检查 `BBIAO_API_KEY`；缺失时停止请求，使用本文件“API 与开通方式”的指引。不得自动注册、猜测密钥或读取其他凭据。
3. 用户未给定范围时，以 Asia/Shanghai 计算执行日含首尾的近30个自然日，默认全国、仅请求第一页、最多10条；明确输出日期起止、按发布时间筛选、地域、页次和本页限制。用户明确给出时间、地区、数量或续页要求时，按已确认接口能力执行。
4. 在具备 Python 3.9+ 的运行环境时，从 Skill 根目录调用包内 `scripts/search_notices.py`。可选输入为 `--start-date`、`--end-date`、`--keyword`、`--area`、`--page-id` 和 `--page-size`；日期必须成对提供，页码和页大小须有效，页大小不超过接口文档限制。脚本从环境变量读取凭据，成功时将 JSON 结果写至标准输出，失败时仅输出脱敏说明至标准错误。请求契约、字段、响应检查和分页限制见 `references/api-contract.md`。不得全量翻页、逐条读详情或下载附件，除非用户提出且执行前说明增加的范围和调用。

```text
python scripts/search_notices.py [--start-date YYYY-MM-DD --end-date YYYY-MM-DD] [--keyword "节能评估|节能审查"] [--area 地区]
```
5. 先按服务主题筛选，再按采购阶段整理。保留公告原标题、采购人（接口有返回时）、信息类别、发布时间、地区、金额原值及原有口径、匹配理由和 `collectUrl`；没有披露的写“公告未披露”，无法确认的写“待核验”。`sbkjBidUrl`应标作服务商内容页，不冒充发布单位原文。
6. 区分采购意向、招标/采购公告、候选/成交/中标、合同及其他公告阶段。不要把意向当成已启动招标、候选公示当成最终中标，或把“招标信息”直接等同开放报名。
7. 简要报告实际返回条数、本页范围和是否有下一页；没有完整覆盖时只称候选列表/本页结果。用户明确要求续页时，沿用既有日期与筛选，仅查询 `next_page` 一页；对会话已有记录按 `(id, publishTime)` 比对重复项，未保留前页时说明未做跨页去重。页大小回显异常不抹去有效本页，但停止自动批量翻页。失败不等于无商机，空结果只描述已成功查询的范围。
8. 用户选择具体项目后，才按需核验正文、更正、资格条件、截止时间与附件；以发布单位原文为准。未读正文不得声称公告未披露，未核验不得断言可投或仍有效。

## 主题筛选与匹配说明

- 直接相关候选：标题或正文明确出现节能评估、节能审查、节能报告编制等服务内容。说明具体命中依据，不因词语出现就认定采购标的相符。
- 邻近服务候选：能源审计、节能验收、能源/能耗咨询或测试等。单列并解释与节能评估服务的关系尚待核验，不与直接相关项混算。
- 排除或低相关：仅出现“节能”背景但采购标的明显无关时，不列为直接商机；证据不足时放入待核验，而不是强行归类。
- 不为凑数扩大关键词、时间或地区。用户要求扩展时，先说明改变的筛选条件。

## 默认结果格式

摘要写明查询条件、实际日期范围、页次、返回条数及是否为全量。列表优先展示：原始标题、信息类别/阶段、发布时间、地区、采购人、金额及原始口径、匹配类别与理由、原文链接、核验状态。缺字段不补造；金额不推断为预算、成交价或合同额。

## API 概览

基础 URL：默认使用世舶科技服务域名，接口路径为 `/outer-gateway/bid/{接口名}`。

调用方式：`POST` 请求为主，少量历史接口可能为 `GET`，以接口文档为准。

请求格式：
```text
POST {BASE_URL}/outer-gateway/bid/{接口名}?key={API_KEY}
Content-Type: application/json
```

接口文档：[世舶科技 API 文档](https://console.woyaobid.com/gateway-admin/share/api-doc)

本 Skill 使用该文档 v1.112 中的 Agent 搜索列表接口；制作依据摘要、实际请求、响应结构及未验证事项见包内 `references/api-contract.md`。文档核实不等于本次真实查询成功。

## 密钥与服务配置

- 从安全环境变量读取 `BBIAO_API_KEY`；服务地址从 `BBIAO_SERVER_URL` 读取，未配置时为 [世舶科技 API 服务地址](https://gate.gov-bid.com)。调用脚本限制为 HTTPS 官方主机，避免把密钥发送到未核实地址。
- 缺少密钥即停止在线请求，并提示用户访问 [世舶科技 API Key 获取页](https://apiyx.gov-bid.com/?share=eyJjaGFubmVsIjoiemhhbmd5aW5nIiwiY29kZSI6InNia2otaG0ybjE2ODEifQ) 获取密钥（首次注册可免费获取300次调用），或使用已有密钥。如需协助，可联系世舶科技大数据营销总 **张瑛**，电话 **18986107388（同V）**。
- 不在对话、命令参数、日志、异常或完整请求 URL 中显示密钥；不自动注册、购买、探测余额或反复重试。额度不足时访问 [世舶科技 API 套餐购买页](https://console.api.gov-bid.com/bbiao-gateway/package)。
- 文件整理可在不调用数据 API 的情况下完成。未得到有效凭据或未发出请求时，明确写“未发出业务查询请求”。

## SeaWork 模型选择提示

## 🔴 SeaWork 模型上的选择不要选免费的模型，建议选 DeepSeek 的模型或者 GLM。

## 图文操作指引

图文操作指引：Skill 使用说明与配置指引

## 试试这样问我

1. 查近30天全国节能评估服务采购公告，先看首页并说明哪些只是标题命中。
2. 找节能审查、节能报告编制相关的采购意向和招标信息，保留原文链接。
3. 对比这几条节能服务采购公告的阶段、采购人和已披露金额，缺失项标待核验。

## 接入与验收状态

- 接口依据：用户提供的 API 文档 v1.112（2026-10-12）及项目内核对摘要；接入实现随包提供。
- 静态/模拟验证：以交付时实际运行的检查结果为准；模拟验证不代表真实 API 已通过。
- 本次真实 API 请求、SeaWork/SkillHub 上传、安装调用及首次查询：未验证；不得据此宣称平台可用或已发现实际商机。
