# ✈️ 小航助手

郑州航空工业管理学院校园信息查询 AI 助手

## 📋 功能介绍

### 1. 🎓 校园问答（核心功能）
- 三种身份切换：新生 / 在校生 / 教师
- 每套身份对应不同的 Prompt 和语气
- 12 个推荐问题（每类身份 4 个）
- AI 基于校园资料回答，防幻觉硬规则

### 2. 📞 电话黄页（静态兜底）
- 常用电话快速查询
- 不依赖 API，网络断了也能用
- 包含应急电话、行政办公、生活服务等

### 3. 💻 电脑工具（本地操控）
- 一键打开 PyCharm
- 打开计算器、记事本、CMD、资源管理器
- 后续可扩展更多工具

## 🏗️ 项目结构

```
xiaohang_helper/
├── src/
│   ├── __init__.py
│   ├── app.py              # Streamlit 主程序
│   └── prompts.py          # Prompt 工程
├── data/                   # Markdown 数据文件
│   ├── 01_新生入学.md
│   ├── 02_办事流程.md
│   ├── 03_电话黄页.md
│   └── 04_应急防骗.md
├── docs/
├── requirements.txt
└── README.md
```

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置 API Key（可选，不配也能用黄页和电脑工具）
```bash
# Windows PowerShell
$env:SILICONFLOW_API_KEY = "你的API Key"

# Windows CMD
set SILICONFLOW_API_KEY=你的API Key
```

### 3. 启动应用
```bash
streamlit run src/app.py
```

## 🧠 技术栈

- **界面框架**：Streamlit
- **AI 模型**：硅基流动 API (Qwen/Qwen2.5-7B-Instruct)
- **数据格式**：Markdown 文件
- **核心设计**：Prompt 工程 + API 调用

## 📝 Prompt 设计要点

1. **身份分流**：三套不同语气的角色设定
2. **别名词典**：解决用户口语和文档用词不一致
3. **防幻觉硬规则**：
   - 只能根据资料回答，没有的明说不知道
   - 严禁编造电话号码、金额等
   - 涉及金钱必提醒防诈骗
   - 心理危机立即给出援助热线
   - 不接入学校系统

## ⚠️ 边界声明

- 数据更新日期：2026-07-15
- 不接入学校教务/一卡通/财务系统
- 不能查询个人成绩、课表、卡余额
- 所有信息仅供参考，以官方为准
