# ============================================================================
# OpenClaw 교육 블로그 & 유튜브 썸네일 자동 생성기
# Gemini AI API를 사용하여 블로그용 이미지와 유튜브 썸네일을 생성
# ============================================================================

import streamlit as st
import os
import io
import base64
import zipfile
import time
import re
from datetime import datetime

# ── Google GenAI SDK (최신 버전) ──
from google import genai
from google.genai import types
from PIL import Image


# ============================================================================
# 파싱 함수
# ============================================================================

def parse_markdown_prompts(text):
    """
    Markdown 텍스트에서 Title과 Prompt(코드 블록 내 내용)를 추출합니다.
    """
    prompts = []
    # 1. Markdown 코드 블록이 있는지 확인
    code_blocks = re.findall(r"```(?:\w+)?\n?(.*?)```", text, re.DOTALL)
    
    if code_blocks:
        titles = re.findall(r"\*\*Title:\*\*\s*(.*)", text)
        for i, content in enumerate(code_blocks):
            title = titles[i].strip() if i < len(titles) else f"Image {i+1}"
            prompts.append({
                "title": title,
                "prompt": content.strip()
            })
    else:
        # 코드 블록이 없으면 기존 방식 (줄바꿈 기준)
        lines = [p.strip() for p in text.split("\n") if p.strip()]
        for i, p in enumerate(lines):
            prompts.append({
                "title": f"Image {i+1}",
                "prompt": p
            })
            
    return prompts


# ============================================================================
# 이미지 생성 함수
# ============================================================================

def generate_image(client, prompt, model_name="gemini-2.5-flash-image"):
    """
    Gemini API를 사용하여 단일 이미지 생성
    """
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=[prompt],
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
            ),
        )
        
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data is not None:
                    image_bytes = part.inline_data.data
                    image = Image.open(io.BytesIO(image_bytes))
                    return image
        return None
    except Exception as e:
        st.error(f"Image generation failed: {str(e)}")
        return None


def create_zip_download(images_dict):
    """
    생성된 이미지들을 ZIP 파일로 패키징
    """
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, img in images_dict.items():
            img_buffer = io.BytesIO()
            img.save(img_buffer, format="PNG")
            img_buffer.seek(0)
            zf.writestr(filename, img_buffer.read())
    zip_buffer.seek(0)
    return zip_buffer.getvalue()


# ============================================================================
# Streamlit 앱 메인 로직
# ============================================================================

def main():
    st.set_page_config(
        page_title="OpenClaw Content Genie",
        page_icon="🎨",
        layout="wide",
    )
    
    # ── 커스텀 CSS ──
    st.markdown("""
    <style>
    .stApp { background-color: #fcfcfc; }
    .hero-header { text-align: center; padding: 20px 0 10px 0; }
    .status-done { color: #27ae60; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)
    
    # ── 헤더 ──
    st.markdown("""
    <div class="hero-header">
        <h1>🎨 OpenClaw Content Genie</h1>
        <p style="font-size:1.1em; color:#555;">
            블로그 이미지부터 유튜브 썸네일까지, Gemini AI로 한 번에 해결하세요
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    # ── 사이드바: API 설정 ──
    with st.sidebar:
        st.header("🔑 API Settings")
        api_key = st.text_input("Google AI API Key", type="password")
        
        st.markdown("---")
        st.header("⚙️ Generation Settings")
        model_choice = st.selectbox(
            "Model Selection",
            ["gemini-3.5-flash-preview", "gemini-3.0-flash", "gemini-2.5-flash-image", "gemini-2.0-flash-exp"],
            index=1,
            help="gemini-3.0-flash (Nano Banana Pro)는 썸네일과 정교한 이미지 생성에 최적화되어 있습니다."
        )
        
        delay_between = st.slider("Delay between requests (sec)", 1, 15, 3)
        
        st.markdown("---")
        st.markdown("""
        ### 📋 메뉴 가이드
        1. **📝 Blog Prompts**: 블로그용 여러 이미지 생성
        2. **🎥 YouTube Thumbnail**: 썸네일 전용 생성 (3.0 Flash 추천)
        3. **�️ Result Gallery**: 모든 생성 결과 확인 및 다운로드
        """)
    
    if not api_key:
        st.info("👈 왼쪽 사이드바에 Google AI API 키를 입력해주세요.")
        st.stop()
    
    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        st.error(f"API 클라이언트 초기화 실패: {e}")
        st.stop()
    
    # ── 세션 상태 초기화 ──
    if "prompts_input" not in st.session_state: st.session_state.prompts_input = ""
    if "generated_images" not in st.session_state: st.session_state.generated_images = {} # {key: PIL.Image}
    if "last_prompts_data" not in st.session_state: st.session_state.last_prompts_data = []
    if "yt_data" not in st.session_state: st.session_state.yt_data = {}

    # 탭 구성
    tab1, tab2, tab_yt, tab3 = st.tabs([
        "📝 Blog Prompts",
        "🚀 Generate Blog Images",
        "🎥 YouTube Thumbnail",
        "🖼️ Result Gallery",
    ])
    
    # ────────────────────────────────────────────────
    # 탭 1: 블로그 프롬프트 입력
    # ────────────────────────────────────────────────
    with tab1:
        st.markdown("### 블로그 이미지 프롬프트")
        prompts_text = st.text_area("Markdown Guide or Plain Text", value=st.session_state.prompts_input, height=400)
        st.session_state.prompts_input = prompts_text
        st.session_state.last_prompts_data = parse_markdown_prompts(prompts_text)
        
        if st.session_state.last_prompts_data:
            st.success(f"총 {len(st.session_state.last_prompts_data)}개의 프롬프트를 인식했습니다.")
        else:
            st.info("프롬프트를 입력해 주세요.")

    # ────────────────────────────────────────────────
    # 탭 2: 블로그 이미지 생성
    # ────────────────────────────────────────────────
    with tab2:
        st.markdown("### 블로그 전용 이미지 생성")
        data_list = st.session_state.last_prompts_data
        
        if not data_list:
            st.warning("먼저 'Blog Prompts' 탭에서 입력을 완료해 주세요.")
        else:
            if st.button(f"🚀 Generate {len(data_list)} Blog Images", type="primary"):
                # 기존 블로그 이미지(숫자 키)만 초기화
                for key in list(st.session_state.generated_images.keys()):
                    if isinstance(key, int): del st.session_state.generated_images[key]
                
                progress_bar = st.progress(0)
                status_container = st.container()
                
                for i, data in enumerate(data_list):
                    progress_bar.progress((i)/len(data_list), text=f"Processing {i+1}/{len(data_list)}...")
                    with status_container:
                        with st.spinner(f"🎨 Generating: {data['title']}"):
                            img = generate_image(client, data['prompt'], model_name=model_choice)
                            if img:
                                st.session_state.generated_images[i] = img
                                st.success(f"✅ #{i+1} {data['title']} Done!")
                            else:
                                st.error(f"❌ #{i+1} {data['title']} Failed.")
                    if i < len(data_list) - 1: time.sleep(delay_between)
                progress_bar.progress(1.0, text="✨ Generation complete!")
                st.balloons()

    # ────────────────────────────────────────────────
    # 탭: YouTube Thumbnail (New)
    # ────────────────────────────────────────────────
    with tab_yt:
        st.markdown("### 🎥 Professional YouTube Thumbnail Generator")
        
        col_in, col_pre = st.columns([1, 1])
        with col_in:
            yt_subject = st.text_input("Subject / Person", value="Sundar Pichai")
            yt_headline = st.text_input("Main Headline", placeholder="e.g. 디자인부터 배포까지 직접!")
            yt_subtext = st.text_input("Sub-headline (Optional)", placeholder="e.g. AI로 10분 만에 도구 만들기")
            yt_vibe = st.selectbox("Atmosphere", ["Tech Futuristic (Cyan/Blue)", "High Energy (Neon/Hype)", "Minimalist Premium", "Business Professional"])
            yt_logos = st.text_input("Include Logos", placeholder="e.g. Google, Python, AI Studio")
            yt_side = st.radio("Subject Side", ["Right", "Left"], horizontal=True)
            
            # 전문 프롬프트 빌더
            yt_prompt = (
                f"A high-contrast, professional YouTube thumbnail. "
                f"The subject is '{yt_subject}' positioned on the {yt_side}. "
                f"Vibe: {yt_vibe}. Background should be dynamic with light streaks and tech textures. "
                f"Headline: MASSIVE, BOLD, 3D text showing '{yt_headline}' with glowing gold outline and drop shadow. "
                f"Sub-headline: '{yt_subtext}' in clean modern typography. "
                f"Integrate {yt_logos} logos naturally in the composition. "
                f"Cinematic lighting, extreme detail, 8k resolution, eye-catching colors for high CTR. "
                f"No extra random text or clutter."
            )
            
            with st.expander("Full Prompt View"):
                st.code(yt_prompt)
            
            if st.button("🚀 Generate YouTube Thumbnail", type="primary", use_container_width=True):
                with st.spinner("Generating thumbnail with 3.0 Flash logic..."):
                    img = generate_image(client, yt_prompt, model_name=model_choice)
                    if img:
                        st.session_state.generated_images["yt_thumbnail"] = img
                        st.session_state.yt_data["yt_thumbnail"] = {"title": "YouTube Thumbnail", "prompt": yt_prompt}
                        st.success("✅ 썸네일 생성 완료!")
                        st.rerun()

        with col_pre:
            if "yt_thumbnail" in st.session_state.generated_images:
                st.image(st.session_state.generated_images["yt_thumbnail"], use_container_width=True, caption="Current Thumbnail")
            else:
                st.info("💡 모델을 'gemini-3.0-flash'로 설정하면 더 정교한 썸네일이 생성됩니다.")
                st.image("https://via.placeholder.com/1280x720.png?text=Thumbnail+Preview", use_container_width=True)

    # ────────────────────────────────────────────────
    # 탭 3: 결과 갤러리
    # ────────────────────────────────────────────────
    with tab3:
        st.markdown("### 🖼️ Result Gallery")
        gens = st.session_state.generated_images
        
        if not gens:
            st.info("생성된 결과가 없습니다.")
        else:
            # ZIP
            images_for_zip = {}
            for key, img in gens.items():
                if isinstance(key, int):
                    title = st.session_state.last_prompts_data[key].get('title', f"Blog_{key}")
                else:
                    title = "YouTube_Thumbnail"
                
                fname = f"{key}_{title.lower().replace(' ', '_')[:25]}.png"
                images_for_zip[fname] = img
            
            zip_bytes = create_zip_download(images_for_zip)
            st.download_button(
                label=f"📦 Download All as ZIP ({len(gens)} items)",
                data=zip_bytes,
                file_name=f"content_pack_{datetime.now().strftime('%m%d_%H%M')}.zip",
                mime="application/zip",
                use_container_width=True,
            )
            
            st.markdown("---")
            
            cols = st.columns(2)
            for i, (key, img) in enumerate(gens.items()):
                with cols[i % 2]:
                    if isinstance(key, int):
                        label = f"📝 Blog Image #{key+1}: {st.session_state.last_prompts_data[key].get('title')}"
                        pts = st.session_state.last_prompts_data[key].get('prompt')
                    else:
                        label = "🎥 YouTube Thumbnail"
                        pts = st.session_state.yt_data[key].get('prompt')
                    
                    st.markdown(f"#### {label}")
                    st.image(img, use_container_width=True)
                    with st.expander("View Prompt"):
                        st.code(pts)
                    
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    st.download_button("⬇️ Download PNG", data=buf.getvalue(), file_name=f"image_{key}.png", mime="image/png", key=f"dl_{key}")
                    st.markdown("<br>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
