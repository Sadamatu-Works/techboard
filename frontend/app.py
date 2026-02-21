import streamlit as st
import pandas as pd
import psycopg2
import os

# ページ設定
st.set_page_config(page_title="Tech Board", layout="wide")
st.title("🚀 技術記事トレンド掲示板")

# 環境変数の読み込み
DB_HOST = os.environ['DB_HOST']
DB_NAME = os.environ['DB_NAME']
DB_USER = os.environ['DB_USER']
DB_PASS = os.environ['DB_PASS']
DISPLAY_LIMIT = int(os.environ.get('DISPLAY_LIMIT', 50))

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

# データのキャッシュ化
@st.cache_data(ttl=3600) 
def load_data(limit):
    conn = get_connection()
    query = f"SELECT title, link, summary, published_at, source FROM articles ORDER BY published_at DESC LIMIT {limit}"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

try:
    df = load_data(DISPLAY_LIMIT)
    
    # 更新ボタン
    if st.button('🔄 最新情報を取得'):
        st.cache_data.clear()
        st.rerun()
        
    st.write(f"最新の {len(df)} 件を表示しています (最大: {DISPLAY_LIMIT}件)")

    # 記事のカード表示
    for index, row in df.iterrows():
        with st.container():
            st.subheader(f"[{row['title']}]({row['link']})")
            st.caption(f"Source: {row['source']} | Date: {row['published_at']}")
            st.write(row['summary'][:200] + "..." if row['summary'] else "No summary")
            st.markdown("---")

except KeyError as e:
    st.error(f"環境変数の設定が不足しています: {e}")
except psycopg2.Error as e:
    st.error(f"データベースに接続できません: {e}")
except Exception as e:
    st.error(f"予期せぬエラーが発生しました: {e}")