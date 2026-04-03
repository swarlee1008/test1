import google.generativeai as genai
import os
import pandas as pd
from datetime import datetime

class MarketAIAnalyzer:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            # Use gemini-1.5-flash-latest for better compatibility
            self.model = genai.GenerativeModel('gemini-1.5-flash-latest')
        else:
            self.model = None

    def generate_briefing(self, market_df: pd.DataFrame, news_list: list = None):
        """Generate a professional market briefing wrap-up using Gemini."""
        if not self.model:
            return "Google Gemini API Key가 설정되지 않았습니다. 분석을 위해 API 키가 필요합니다."
        
        # Convert df to string context for AI
        market_context = market_df.to_string(index=False)
        
        # Format news content (Handling nested 'finance' -> 'content' from yfinance)
        news_context = "최근 주요 뉴스 헤드라인:\n"
        if news_list:
            for i, n in enumerate(news_list):
                # Try n['finance']['content'] then fallback
                content = n.get('finance', {}).get('content', n.get('content', n))
                title = content.get('title', 'N/A')
                publisher = content.get('provider', {}).get('displayName', 'N/A')
                news_context += f"{i+1}. {title} (출처: {publisher})\n"
        else:
            news_context += "최근 뉴스가 없습니다."

        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        prompt = f"""
        당신은 월스트리트의 수석 수석 시장 분석가입니다. 
        아래의 최신 시장 데이터와 뉴스({date_str} 기준)를 바탕으로, 투자자들을 위한 **프리미엄 데일리 시장 브리핑**을 작성하십시오.
        
        [최신 시장 데이터]
        {market_context}
        
        [최신 시장 뉴스]
        {news_context}
        
        [작성 지침]
        1. **전문성(Professionalism)**: 보고서는 전문가적인 톤을 유지해야 하며 전문 금융 용어를 적절히 사용하십시오.
        2. **구조화(Structuring)**: 아래의 섹션을 반드시 포함하고, 각 섹션을 명확하게 구분하십시오.
           - **Executive Summary (한 줄 평)**: 오늘의 시장을 한 문장으로 요약하십시오.
           - **Key Drivers (주요 핵심 요인)**: 오늘의 시장을 움직인 가장 중요한 2~3가지 핵심 요인을 분석하십시오. (거시 경제, 금리, 기업 실적 등)
           - **Asset Performance (자산별 분석)**: 주식, 국채, 원자재, 외환 등 각 자산군별 특이사항을 설명하십시오. 특히 변동성이 컸던 지표를 강조하십시오.
           - **Market Sentiment & Outlook (심리 및 전망)**: 오늘의 움직임이 향후 며칠간 어떤 심리적 변화를 가져올지, 다음으로 주목해야 할 이벤트는 무엇인지 설명하십시오.
           - **Actionable Insight (실행 가능한 인사이트)**: 현재 상황에서 투자자가 고려해야 할 핵심 포인트를 한 가지 제시하십시오.
        3. **내러티브(Narrative Style)**: 단순히 숫자를 나열하기보다는 데이터 이면의 '이야기'를 설명하고 상호 연관성(예: 금리 상승이 기술주에 미친 영향)을 짚어주십시오. 제공된 뉴스 정보를 활용해 원인을 분석해 주면 더욱 좋습니다.
        4. **언어**: 반드시 한국어로 작성하십시오.
        
        보고서를 프리미엄 디자인에 어울리도록 세련되게 작성해 주십시오.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"보고서 생성 중 오류가 발생했습니다: {str(e)}"

if __name__ == "__main__":
    # Test (requires API key)
    # analyzer = MarketAIAnalyzer()
    # data = pd.DataFrame({"Asset": ["S&P 500"], "Price": [5000], "Change (%)": [1.5]})
    # print(analyzer.generate_briefing(data))
    pass
