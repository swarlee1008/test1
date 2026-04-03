import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from data_engine import MarketDataEngine
from ai_analyzer import MarketAIAnalyzer
import os
from datetime import datetime
from dotenv import load_dotenv

# .env 파일에서 API 키 자동 로드
load_dotenv()

# 1. Page Configuration
st.set_page_config(
    page_title="Premium Market Briefing | AI 인사이트",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Load Custom CSS
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

if os.path.exists("style.css"):
    local_css("style.css")

# 3. Sidebar - Configuration
st.sidebar.header("⚙️ 설정 및 도구")

# API Key: Streamlit Secrets(배포용) -> .env(로컬용) 순으로 확인
api_key = ""
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    env_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.sidebar.text_input("Google Gemini API Key", value=env_key, type="password", help=".env 파일에 저장하거나 여기에 직접 입력하세요.")

if api_key:
    st.sidebar.success("✅ API 키가 설정되었습니다.")
else:
    st.sidebar.warning("⚠️ 서비스 운영을 위해 API 키 설정이 필요합니다.")


# Asset Selection
st.sidebar.subheader("📊 추적 자산 선택")
engine = MarketDataEngine()
default_assets = list(engine.default_tickers.keys())
selected_assets = st.sidebar.multiselect("대시보드에 표시할 자산", options=default_assets, default=default_assets[:5])

# 4. Main Header
st.title("📊 프리미엄 데일리 시장 브리핑")
st.markdown(f"**기준 일시:** {datetime.now().strftime('%Y년 %m월 %d일 %H:%M')}")

# 5. Dashboard Logic
if selected_assets:
    # Fetch Data
    with st.spinner("데이터를 불러오는 중..."):
        # Map selected names back to symbols
        tickers_to_fetch = {name: engine.default_tickers[name] for name in selected_assets}
        df = engine.fetch_market_data(tickers_to_fetch)

    if not df.empty:
        # Row 1: KPI Cards - 2줄로 표시
        total_assets = len(df)
        mid_point = (total_assets + 1) // 2
        
        # 첫 번째 줄
        chunk1 = df.iloc[0:mid_point]
        cols1 = st.columns(len(chunk1))
        for j, (idx, row) in enumerate(chunk1.iterrows()):
            with cols1[j]:
                color = "normal" if row['Change (%)'] >= 0 else "inverse"
                price = row['Price']
                price_str = f"{price:,.0f}" if price >= 100 else f"{price:,.2f}"
                st.metric(label=row['Asset'], value=price_str, delta=f"{row['Change (%)']}%", delta_color=color)
        
        # 두 번째 줄
        chunk2 = df.iloc[mid_point:total_assets]
        if not chunk2.empty:
            cols2 = st.columns(len(chunk2))
            for j, (idx, row) in enumerate(chunk2.iterrows()):
                with cols2[j]:
                    color = "normal" if row['Change (%)'] >= 0 else "inverse"
                    price = row['Price']
                    price_str = f"{price:,.0f}" if price >= 100 else f"{price:,.2f}"
                    st.metric(label=row['Asset'], value=price_str, delta=f"{row['Change (%)']}%", delta_color=color)

        st.divider()

        # Row 2: 상세 데이터 테이블 (위로 이동)
        st.subheader("📝 상세 데이터")
        display_df = df[['Asset', 'Price', 'Change (%)', 'High', 'Low']].copy()
        display_df = display_df.set_index('Asset')
        st.table(display_df)

        st.divider()

        # Row 3: 주요 지수 흐름 (아래로 이동)
        c1, c2 = st.columns([3, 1])
        with c1:
            st.subheader("📈 주요 지수 흐름 (1개월)")
        with c2:
            chart_asset = st.selectbox("차트 자산", options=selected_assets, label_visibility="collapsed")
            
        symbol = engine.default_tickers[chart_asset]
        hist_df = engine.get_historical_data(symbol)
        
        if not hist_df.empty:
            fig = go.Figure(data=[go.Candlestick(
                x=hist_df.index,
                open=hist_df['Open'],
                high=hist_df['High'],
                low=hist_df['Low'],
                close=hist_df['Close'],
                name=chart_asset
            )])
            fig.update_layout(
                template="plotly_dark",
                margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_rangeslider_visible=False,
                height=300 # 높이 축소
            )
            st.plotly_chart(fig, use_container_width=True)


        st.divider()

        # Row 4: 실시간 시장 뉴스 & AI 전문가 브리핑
        st.subheader("📰 실시간 주요 마켓 뉴스")
        with st.spinner("최신 뉴스를 가져오는 중..."):
            # 차트 선택 자산의 뉴스를 우선적으로 가져옴 (없으면 S&P 500)
            news_list = engine.get_market_news(symbol)
            if not news_list:
                news_list = engine.get_market_news("^GSPC")
            
        if news_list:
            for n in news_list:
                # yfinance 뉴스 구조: n['finance']['content']['title']... 로 중첩됨
                # 중첩 구조 대비: finance -> content -> title 순으로 탐색
                content = n.get('finance', {}).get('content', n.get('content', n))
                title = content.get('title', '제목 없음')
                link = content.get('canonicalUrl', {}).get('url', n.get('link', '#'))
                publisher = content.get('provider', {}).get('displayName', '알 수 없음')
                
                # 간단한 리스트 형태로 표시
                st.markdown(f"🔗 [{title}]({link})  \n`출처: {publisher}`")
        else:
            st.info("현재 표시할 수 있는 새로운 뉴스가 없습니다.")

        st.divider()

        # Row 5: AI Analysis Section - 자동 생성
        st.subheader("🤖 AI 전문가 시장 브리핑")
        
        if api_key:
            analyzer = MarketAIAnalyzer(api_key=api_key)
            with st.spinner("Gemini AI가 데이터와 뉴스를 분석하여 리포트를 작성 중입니다..."):
                # 뉴스 데이터를 AI에게도 전달
                report = analyzer.generate_briefing(df, news_list)
                
            st.markdown("---")
            st.markdown(report)
            
            st.info("💡 본 리포트는 AI에 의해 생성되었으며, 최근 지표와 뉴스 데이터를 통합 분석한 결과입니다.")
        else:
            st.warning("⚠️ AI 분석을 보려면 사이드바에서 Gemini API Key를 입력해 주세요.")

    else:
        st.error("데이터를 가져오는 데 실패했습니다. 다시 시도해 주세요.")
else:
    st.info("사이드바에서 추적할 자산을 선택해 주세요.")

# Footer
st.markdown("---")
st.caption("© 2026 Premium Market Briefing Dashboard | Data by Yahoo Finance | powered by Google Gemini 2.0 Flash")
