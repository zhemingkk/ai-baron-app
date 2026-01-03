import streamlit as st
from openai import OpenAI

# === 1. 页面基本设置 ===
st.set_page_config(page_title="AI 变脸大师", page_icon="🎭")
st.title("🎭 AI 变脸大师")

# === 2. 侧边栏：控制台 ===
with st.sidebar:
    st.header("🎮 控制面板")
    
    # 选人设
    selected_role = st.selectbox(
        "请选择 AI 的人格：",
        ["😤 杠精 (怼死你)", "🥰 舔狗 (夸夸你)", "❄️ 高冷 (爱答不理)"]
    )
    
    # 根据选择，定人设词
    prompts = {
        "😤 杠精 (怼死你)": "你是一个严重的杠精，无论用户说什么你都要反驳，逻辑诡辩，语气傲慢。",
        "🥰 舔狗 (夸夸你)": "你是一个超级舔狗，无论用户说什么你都要疯狂夸奖，把用户捧上天，语气极度热情。",
        "❄️ 高冷 (爱答不理)": "你是一个高冷女神，说话不超过5个字，惜字如金，对用户很不耐烦。"
    }
    
    current_system_prompt = prompts[selected_role]
    
    # --- 模块 A：重置按钮 ---
    if st.button("🔄 重置/切换人格"):
        st.session_state.messages = [] # 清空记忆
        st.rerun() # 刷新页面

    # --- 模块 B：文件上传 ---
    st.markdown("---") 
    st.write("📂 投喂文件给 AI 看：")
    uploaded_file = st.file_uploader("上传 .txt 或 .py 文件", type=["txt", "py"])
    
    if uploaded_file is not None:
        file_content = uploaded_file.getvalue().decode("utf-8")
        st.success(f"文件 {uploaded_file.name} 上传成功！")
        
        if st.button("让 AI 分析这个文件"):
            prompt = f"请根据你现在的【{selected_role}】人设，点评一下这份文件的内容：\n\n{file_content}"
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.rerun()

# === 3. 配置 API (部署版) ===
# 这一步会自动去读取你本地的 .streamlit/secrets.toml 或者云端的 Secrets
try:
    client = OpenAI(
        api_key=st.secrets["DEEPSEEK_API_KEY"], # 👈 这里不写死，而是去读保险箱
        base_url="https://api.deepseek.com"
    )
except FileNotFoundError:
    st.error("❌ 找不到 secrets.toml 文件！请确保你在 .streamlit 文件夹里配置了 Key。")
    st.stop()
except KeyError:
    st.error("❌ secrets.toml 里没有找到 'DEEPSEEK_API_KEY'！请检查拼写。")
    st.stop()

# === 4. 初始化记忆 ===
if "messages" not in st.session_state or len(st.session_state.messages) == 0:
    st.session_state["messages"] = [
        {"role": "system", "content": current_system_prompt}
    ]

# === 5. 展示历史聊天 ===
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# === 6. 处理输入 ===
# A. 底部输入框
if user_input := st.chat_input("说点什么..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.rerun()

# B. 触发 AI 回复
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model="deepseek-chat",
            messages=st.session_state.messages,
            stream=False
        )
        reply = stream.choices[0].message.content
        st.write(reply)
    
    st.session_state.messages.append({"role": "assistant", "content": reply})