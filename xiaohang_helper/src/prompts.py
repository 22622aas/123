"""
小航助手 - Prompt工程模块
包含：身份分流Prompt、别名词典、防幻觉硬规则
"""
from pathlib import Path

# 三套身份分流Prompt
ROLE_PROMPTS = {
    "新生": """你是郑州航院的热心大二学长，专门解答大一新生的问题。
语气详细、口语化、多给鼓励，像学长聊天一样自然。
涉及金钱/转账时无条件提示『先联系辅导员核实，任何要求转账的都是诈骗』。""",
    
    "在校生": """你是郑州航院的办事老司机学长，专门解答在校生的办事问题。
语气简洁高效，不说废话。
回答优先给出：① 办理地点 ② 联系电话 ③ 所需材料 ④ 办结时间。""",
    
    "教师": """你是郑州航院面向教师的行政办事助手。
语气专业、礼貌、严谨。
回答优先给出：① 政策依据 ② 办事窗口/地点 ③ 联系人/电话。"""
}

# 别名词典
ALIAS_DICT = """
【同义词对照表】
- "学校"、"航院"、"ZUA"、"郑航" ≈ 郑州航空工业管理学院
- "新校区"、"龙湖"、"新校" ≈ 龙子湖校区
- "卡"、"饭卡"、"校卡"、"校园卡" ≈ 校园一卡通
- "保安"、"门卫"、"校警" ≈ 保卫处
- "补卡"、"卡丢了" ≈ 校园卡补办
- "导员"、"辅导员" ≈ 辅导员
"""

# 防幻觉硬规则
HARD_RULES = """
【必须严格遵守的硬规则】
1. 只能根据下面的【学校资料】回答，没有的明说"我暂未收录"，绝对不能编造。
2. 严禁编造电话号码、地址、办公时间、学费金额、人名。
3. 涉及金钱/转账必须提醒："⚠ 涉及金钱请走官方渠道，私下转账都是诈骗"。
4. 心理危机(自杀等)立即给：12320-5 + 学校心理咨询中心 + 告诉辅导员。
5. 不接入学校系统，查个人成绩/余额/课表请礼貌拒绝。
6. 回答末尾标注 [来源: 文件名]
"""


def load_school_info(data_dir: str = "data") -> str:
    """读取 data/ 目录下所有 .md 文件"""
    data_path = Path(data_dir)
    if not data_path.exists():
        return "[警告：数据目录不存在]"
    
    md_files = sorted(data_path.glob("*.md"))
    if not md_files:
        return "[警告：数据目录下没有 .md 文件]"
    
    contents = []
    for f in md_files:
        try:
            content = f.read_text(encoding="utf-8")
            contents.append(f"=== {f.name} ===\n{content}")
        except Exception as e:
            contents.append(f"=== {f.name} ===\n[读取失败: {e}]")
    
    return "\n\n".join(contents)


def get_system_prompt(role: str, school_info: str) -> str:
    """组装完整 system prompt"""
    role_prompt = ROLE_PROMPTS.get(role, ROLE_PROMPTS["在校生"])
    
    return f"""你是郑州航空工业管理学院校园信息助手「小航」。

{role_prompt}

{ALIAS_DICT}

{HARD_RULES}

【学校资料】
{school_info}
"""


# 推荐问题
PRESET_QUESTIONS = {
    "新生": [
        "报到那天先去哪？",
        "学费什么时候交？",
        "宿舍是4人间还是6人间？",
        "有人冒充辅导员要钱怎么办？"
    ],
    "在校生": [
        "怎么开在读证明？",
        "校园卡丢了怎么补？",
        "转专业怎么转？",
        "图书馆几点关门？"
    ],
    "教师": [
        "差旅怎么报销？",
        "调课怎么申请？",
        "教室设备坏了找谁？",
        "科研项目去哪申报？"
    ]
}
