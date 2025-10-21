import os
import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# ✅ 最初の Streamlit コマンドはこれ！（最上位の st.*）
st.set_page_config(page_title="Streamlit LLM App", page_icon="🧠")

# .env を読み込む（ローカル用）
load_dotenv(override=True)

# ✅ 環境変数を優先し、無ければ secrets を「必要時だけ」参照
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    try:
        api_key = st.secrets["OPENAI_API_KEY"]   # Cloud or secrets.toml のとき
        os.environ["OPENAI_API_KEY"] = api_key
    except Exception:
        # ローカルで secrets.toml が無い場合などは無視
        pass

def ask_llm(user_text: str, expert_key: str) -> str:
    system_by_expert = {
        "業務改善コンサルタント": "あなたは業務改善のプロ。課題を分解し、具体的な改善手順と注意点を提案してください。",
        "営業コピーライター": "あなたは営業コピーライター。訴求軸・ベネフィット・見出しを簡潔に提案してください。",
    }
    system_msg = system_by_expert.get(expert_key, "丁寧で簡潔に回答してください。")
    prompt = ChatPromptTemplate.from_messages(
        [("system", system_msg), ("human", "{input_text}")]
    )
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"input_text": user_text})


st.title("🧠 Streamlit × LangChain LLMアプリ")
st.caption("選んだ専門家の視点で回答を生成します。")

expert = st.radio("専門家の種類：", ["業務改善コンサルタント", "営業コピーライター"], horizontal=True)

with st.form("f"):
    text = st.text_area("質問を入力", height=160, placeholder="例：社内の申請フローを早くしたい。")
    ok = st.form_submit_button("送信")

if ok:
    if not text.strip():
        st.warning("テキストを入力してください。")
    else:
        with st.spinner("LLMが考え中…"):
            try:
                ans = ask_llm(text, expert)
                st.success("回答が生成されました！")
                st.write(ans)
            except Exception as e:
                st.error("エラーが発生しました。")
                with st.expander("詳細"):
                    st.exception(e)