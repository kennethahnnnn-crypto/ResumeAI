import os
import sys
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False 

# --- CONFIGURE AI (SECURE CLOUD METHOD) ---
# This tells Python: "Don't look here. Look in the Server Settings."
API_KEY = os.environ.get("GEMINI_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
else:
    print("⚠️ WARNING: GEMINI_API_KEY not found. AI features will fail.")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/optimize', methods=['POST'])
def optimize():
    # Security Check
    if not API_KEY:
        return jsonify({"error": "Server Configuration Error: API Key missing."}), 500

    data = request.json
    resume_text = data.get('resume', '')
    job_desc = data.get('job_desc', '')
    
    if not resume_text or not job_desc:
        return jsonify({"error": "이력서와 채용공고 내용을 모두 입력해주세요!"}), 400

    # The Korean Headhunter Prompt
    prompt = f"""
    당신은 한국의 대기업 및 외국계 기업 전문 헤드헌터이자 이력서 컨설턴트입니다.
    지원자가 '합격'할 수 있도록 이력서를 채용공고(JD)에 맞춰 최적화해주세요.
    
    [내 이력서]:
    "{resume_text[:15000]}"
    
    [목표 채용공고]:
    "{job_desc[:15000]}"
    
    [요청사항]:
    1. JD에서 가장 중요한 '핵심 키워드' 5개를 뽑으세요.
    2. 내 이력서에서 JD와 매칭되는 부분이 부족하다면, 어떤 역량이 '누락(Missing)' 되었는지 분석하세요.
    3. 내 이력서의 불렛포인트(경력 기술) 3개를 JD의 키워드를 사용하여 더 전문적이고 성과 중심적으로(Action Verbs 사용) 다시 쓰세요.
    4. 이 직무에 딱 맞는 2문장 자기소개(Summary)를 작성하세요.
    
    [출력 형식 (JSON Only, No Markdown)]:
    {{
        "keywords": ["키워드1", "키워드2", "키워드3", "키워드4", "키워드5"],
        "gap_analysis": "이력서 분석 결과 (예: '데이터 분석 역량은 잘 드러나지만, 리더십 경험에 대한 언급이 부족합니다.')",
        "summary": "추천 자기소개 문구",
        "rewritten_points": [
            {{"original": "원래 문장", "improved": "최적화된 문장"}},
            {{"original": "원래 문장", "improved": "최적화된 문장"}},
            {{"original": "원래 문장", "improved": "최적화된 문장"}}
        ]
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        # Clean JSON
        clean_json = response.text.replace('```json', '').replace('```', '').strip()
        start = clean_json.find('{')
        end = clean_json.rfind('}') + 1
        return clean_json[start:end]
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": "AI 분석 중 오류가 발생했습니다."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5003)