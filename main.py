import os
import smtplib
import feedparser
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv

# 로컬 테스트용 .env 파일 로드
load_dotenv()

# --- 설정값 ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
EMAIL_TO = os.getenv("EMAIL_TO")

# 관심 키워드
KEYWORDS = [
    "Blockchain Scalability",      
    "Zero Knowledge Proof",        
    "Modular Blockchain",          
    "Stablecoin Regulation",       
    "Crypto Payment Infrastructure", 
    "CBDC vs Stablecoin",          
    "금융위원회 가상자산",          
    "가상자산 이용자 보호법",       
    "토큰 증권 STO"                
]

client = OpenAI(api_key=OPENAI_API_KEY)

def fetch_news_rss(keyword):
    """최근 7일 이내 뉴스 필터링"""
    encoded_keyword = keyword.replace(" ", "+")
    url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=ko&gl=KR&ceid=KR:ko"
    
    feed = feedparser.parse(url)
    articles = []
    one_week_ago = datetime.now() - timedelta(days=7)
    
    for entry in feed.entries:
        if hasattr(entry, 'published_parsed') and entry.published_parsed:
            pub_date = datetime.fromtimestamp(time.mktime(entry.published_parsed))
            if pub_date >= one_week_ago:
                articles.append({
                    "title": entry.title,
                    "link": entry.link,
                    "pubDate": pub_date.strftime("%Y.%m.%d") # 날짜 포맷 점(.)으로 변경
                })
        else:
            articles.append({
                "title": entry.title,
                "link": entry.link,
                "pubDate": ""
            })

        if len(articles) >= 3:
            break
            
    return articles

def summarize_article(title, link):
    """GPT 요약 요청"""
    prompt = f"""
    뉴스 제목: {title}
    링크: {link}
    
    위 뉴스의 핵심 내용을 2줄로 요약하고, 
    블록체인/핀테크 연구원 관점에서의 시사점(Insight)을 1줄로 작성해줘.
    
    반드시 아래 형식을 지켜줘:
    요약: [내용]
    인사이트: [내용]
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional crypto analyst."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"요약 실패: {str(e)}"

def send_email(subject, html_content):
    """이메일 전송"""
    msg = MIMEMultipart()
    msg['From'] = "POSTECH AI Brief <" + EMAIL_USER + ">" # 발신자 이름 변경
    msg['To'] = EMAIL_TO
    msg['Subject'] = subject

    msg.attach(MIMEText(html_content, 'html'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, EMAIL_TO, msg.as_string())
        server.quit()
        print("✅ 이메일 발송 성공!")
    except Exception as e:
        print(f"❌ 이메일 발송 실패: {str(e)}")

def main():
    print("뉴스 수집 및 브리핑 생성 시작...")
    today_date = datetime.now().strftime("%Y년 %m월 %d일 %A")
    
    # POSTECH Red: #C80150
    # Light Background: #F9F9F9
    
    email_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: 'Apple SD Gothic Neo', 'Malgun Gothic', 'Helvetica Neue', sans-serif; background-color: #F2F4F6; margin: 0; padding: 0; }}
            .container {{ max-width: 620px; margin: 30px auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 25px rgba(0,0,0,0.05); }}
            
            /* 헤더 디자인: POSTECH Red 적용 */
            .header {{ background: linear-gradient(135deg, #C80150 0%, #A00040 100%); color: #ffffff; padding: 40px 30px; text-align: left; }}
            .header h1 {{ margin: 0; font-size: 26px; font-weight: 800; letter-spacing: -0.5px; }}
            .header p {{ margin: 8px 0 0; font-size: 15px; font-weight: 300; opacity: 0.9; }}
            
            .content {{ padding: 30px; }}
            
            /* 키워드 섹션 디자인 */
            .keyword-section {{ margin-bottom: 40px; }}
            .keyword-header {{ display: flex; align-items: center; margin-bottom: 15px; border-bottom: 2px solid #C80150; padding-bottom: 8px; }}
            .keyword-badge {{ background-color: #C80150; color: white; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; margin-right: 10px; }}
            .keyword-title {{ color: #C80150; font-size: 18px; font-weight: 700; }}
            
            /* 기사 카드 디자인 */
            .article-card {{ background-color: #ffffff; margin-bottom: 25px; }}
            .article-title {{ font-size: 18px; font-weight: 700; color: #111; text-decoration: none; display: block; line-height: 1.4; margin-bottom: 5px; transition: color 0.2s; }}
            .article-title:hover {{ color: #C80150; text-decoration: underline; }}
            .article-meta {{ font-size: 13px; color: #888; margin-bottom: 12px; display: block; }}
            
            /* 요약 박스 디자인 */
            .summary-box {{ background-color: #FAFAFA; border-left: 4px solid #C80150; padding: 15px 18px; font-size: 15px; line-height: 1.6; color: #333; border-radius: 0 8px 8px 0; }}
            
            /* 인사이트 박스 디자인: 붉은 틴트 적용 */
            .insight-box {{ margin-top: 12px; background-color: #FEF2F5; border: 1px solid #FADADD; padding: 12px 15px; border-radius: 8px; font-size: 14px; color: #555; display: flex; align-items: flex-start; }}
            .insight-icon {{ margin-right: 8px; font-size: 16px; }}
            .insight-content {{ flex: 1; }}
            .insight-label {{ font-weight: bold; color: #C80150; display: block; margin-bottom: 4px; font-size: 12px; text-transform: uppercase; }}
            
            .footer {{ background-color: #f2f4f6; text-align: center; padding: 30px 20px; font-size: 12px; color: #999; border-top: 1px solid #eaeaea; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Daily Research Brief</h1>
                <p>{today_date} | POSTECH Blockchain Research</p>
            </div>
            <div class="content">
    """
    
    news_count = 0

    for keyword in KEYWORDS:
        print(f"🔍 '{keyword}' 검색 중...")
        articles = fetch_news_rss(keyword)
        
        if not articles:
            continue
            
        news_count += 1
        # 키워드 섹션
        email_html += f"""
        <div class="keyword-section">
            <div class="keyword-header">
                <span class="keyword-badge">TOPIC</span>
                <span class="keyword-title">{keyword}</span>
            </div>
        """
        
        for article in articles:
            raw_text = summarize_article(article['title'], article['link'])
            
            summary_text = raw_text
            insight_text = ""
            
            if "인사이트:" in raw_text:
                parts = raw_text.split("인사이트:")
                summary_text = parts[0].replace("요약:", "").strip()
                insight_text = parts[1].strip()
            else:
                summary_text = raw_text.replace("요약:", "").strip()

            email_html += f"""
            <div class="article-card">
                <a href="{article['link']}" class="article-title">{article['title']}</a>
                <span class="article-meta">{article['pubDate']}</span>
                <div class="summary-box">
                    {summary_text}
                    {f'''
                    <div class="insight-box">
                        <div class="insight-icon">💡</div>
                        <div class="insight-content">
                            <span class="insight-label">Researcher's Note</span>
                            {insight_text}
                        </div>
                    </div>
                    ''' if insight_text else ''}
                </div>
            </div>
            """
        
        email_html += "</div>"

    email_html += """
            </div>
            <div class="footer">
                <p>Automated Research Assistant based on OpenAI GPT-4o</p>
                <p>© 2025 POSTECH Student Developer. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    if news_count > 0:
        send_email(f"[Research Brief] {today_date} 블록체인 동향 리포트", email_html)
    else:
        print("📭 최근 7일간 새로운 뉴스가 없어 메일을 보내지 않았습니다.")

if __name__ == "__main__":
    main()
