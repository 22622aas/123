"""
小航助手 - 主程序
基于 Streamlit 的校园信息查询 AI 助手
功能：校园问答、电话黄页、电脑工具
"""
import os
import sys
import subprocess
import requests
import streamlit as st
from pathlib import Path

# 将 src 目录加入路径，方便导入
sys.path.insert(0, str(Path(__file__).parent))
from prompts import load_school_info, get_system_prompt, PRESET_QUESTIONS

# ==================== 配置 ====================
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
# 可以通过环境变量或直接修改这里设置 API Key
API_KEY = os.environ.get("SILICONFLOW_API_KEY", "")
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

# 数据目录（相对于项目根目录）
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"


# ==================== AI 问答函数 ====================
def call_ai_api(system_prompt: str, user_question: str) -> str:
    """调用硅基流动 API 进行问答"""
    if not API_KEY or API_KEY == "":
        return "⚠ 未配置 API Key，AI 问答功能暂不可用。\n\n请设置环境变量 `SILICONFLOW_API_KEY` 后重试。\n\n电话黄页和电脑工具功能可以正常使用。"
    
    data = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_question},
        ],
        "temperature": 0.3,
        "max_tokens": 1024,
    }
    
    try:
        response = requests.post(API_URL, headers=HEADERS, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        return answer
    except requests.exceptions.Timeout:
        return "⚠ AI 响应超时，请稍后再试。"
    except requests.exceptions.ConnectionError:
        return "⚠ 网络连接失败，请检查网络后重试。"
    except requests.exceptions.HTTPError as e:
        return f"⚠ API 请求失败（{e.response.status_code}）：请检查 API Key 是否正确。"
    except KeyError:
        return "⚠ API 返回格式异常，请稍后再试。"
    except Exception as e:
        return f"⚠ 发生错误：{str(e)}"


# ==================== 电脑工具函数 ====================
def open_pycharm():
    """打开 PyCharm"""
    possible_paths = [
        r"C:\Program Files\JetBrains\PyCharm Community Edition 2024.1\bin\pycharm64.exe",
        r"C:\Program Files\JetBrains\PyCharm 2024.1\bin\pycharm64.exe",
        r"C:\Program Files\JetBrains\PyCharm Community Edition 2023.3\bin\pycharm64.exe",
        r"C:\Program Files\JetBrains\PyCharm 2023.3\bin\pycharm64.exe",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            try:
                subprocess.Popen(path)
                return f"✅ 已启动 PyCharm：{path}"
            except Exception as e:
                return f"❌ 启动失败：{e}"
    
    return "⚠ 未找到 PyCharm，请确认安装路径。\n常见路径：C:\\Program Files\\JetBrains\\PyCharm xxx\\bin\\pycharm64.exe"


def open_calculator():
    """打开计算器"""
    try:
        subprocess.Popen("calc.exe")
        return "✅ 已打开计算器"
    except Exception as e:
        return f"❌ 打开失败：{e}"


def open_notepad():
    """打开记事本"""
    try:
        subprocess.Popen("notepad.exe")
        return "✅ 已打开记事本"
    except Exception as e:
        return f"❌ 打开失败：{e}"


def open_cmd():
    """打开命令提示符"""
    try:
        subprocess.Popen("cmd.exe")
        return "✅ 已打开命令提示符"
    except Exception as e:
        return f"❌ 打开失败：{e}"


def open_explorer():
    """打开文件资源管理器"""
    try:
        subprocess.Popen("explorer.exe")
        return "✅ 已打开文件资源管理器"
    except Exception as e:
        return f"❌ 打开失败：{e}"


# ==================== 页面：校园问答 ====================
def page_qa():
    st.header("🎓 校园问答")
    st.caption("AI 基于校园资料回答你的问题")
    
    # 身份选择
    role = st.selectbox("选择你的身份", ["新生", "在校生", "教师"], index=1)
    
    # 推荐问题
    st.markdown("**💡 试试这些问题：**")
    questions = PRESET_QUESTIONS.get(role, [])
    cols = st.columns(2)
    
    for i, q in enumerate(questions):
        with cols[i % 2]:
            if st.button(q, key=f"q_{role}_{i}"):
                st.session_state["current_question"] = q
                st.rerun()
    
    st.divider()
    
    # 问题输入
    default_q = st.session_state.get("current_question", "")
    question = st.text_input("你的问题", value=default_q, placeholder="输入你想问的问题...")
    
    if st.button("🚀 发送", type="primary"):
        if not question.strip():
            st.warning("请输入问题")
        else:
            with st.spinner("小航正在思考..."):
                # 加载学校资料
                school_info = load_school_info(str(DATA_DIR))
                # 生成 system prompt
                system_prompt = get_system_prompt(role, school_info)
                # 调用 API
                answer = call_ai_api(system_prompt, question)
                # 显示回答
                st.markdown("### 🤖 小航的回答")
                st.markdown(answer)


# ==================== 页面：电话黄页 ====================
def page_yellow_pages():
    st.header("📞 电话黄页")
    st.caption("静态兜底，不依赖 AI，随时可查")
    st.info("⚠ 所有电话仅供参考，如有变动以学校官方公布为准")
    
    # 直接读取并显示电话黄页文件
    yellow_page_file = DATA_DIR / "03_电话黄页.md"
    if yellow_page_file.exists():
        content = yellow_page_file.read_text(encoding="utf-8")
        st.markdown(content)
    else:
        st.error("电话黄页文件不存在")


# ==================== 页面：电脑工具 ====================
def page_pc_tools():
    st.header("💻 电脑工具")
    st.caption("快速打开常用软件和工具")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("开发工具")
        if st.button("🐍 打开 PyCharm", use_container_width=True):
            result = open_pycharm()
            st.info(result)
        
        if st.button("⬛ 打开 CMD", use_container_width=True):
            result = open_cmd()
            st.info(result)
    
    with col2:
        st.subheader("系统工具")
        if st.button("🔢 打开计算器", use_container_width=True):
            result = open_calculator()
            st.info(result)
        
        if st.button("📝 打开记事本", use_container_width=True):
            result = open_notepad()
            st.info(result)
        
        if st.button("📁 打开资源管理器", use_container_width=True):
            result = open_explorer()
            st.info(result)
    
    st.divider()
    st.caption("提示：更多工具可以后续添加")


# ==================== 主程序 ====================
def main():
    # 页面配置
    st.set_page_config(
        page_title="小航助手 - 郑州航院校园信息助手",
        page_icon="✈️",
        layout="wide",
    )
    
    # 标题
    st.title("✈️ 小航助手")
    st.caption("郑州航空工业管理学院 · 校园信息查询助手")
    
    # 侧边栏导航
    with st.sidebar:
        st.header("导航菜单")
        page = st.radio(
            "选择功能",
            ["🎓 校园问答", "📞 电话黄页", "💻 电脑工具"],
            index=0,
        )
        
        st.divider()
        st.markdown("### 📋 使用说明")
        st.markdown("""
        - **校园问答**：AI 基于资料回答校园问题
        - **电话黄页**：常用电话快速查询
        - **电脑工具**：一键打开常用软件
        """)
        
        st.divider()
        st.markdown("### ⚠️ 边界声明")
        st.markdown("""
        - 数据更新日期：2026-07-15
        - 不接入学校教务系统
        - 不能查个人成绩/课表
        - 涉及金钱请走官方渠道
        """)
    
    # 根据选择显示对应页面
    if page == "🎓 校园问答":
        page_qa()
    elif page == "📞 电话黄页":
        page_yellow_pages()
    elif page == "💻 电脑工具":
        page_pc_tools()


if __name__ == "__main__":
    main()
