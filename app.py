import json
import os
import re
from datetime import datetime
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="AI Content Generator", page_icon="✨", layout="wide")
st.title("✨ AI-Powered Automated Content Generator")
st.caption("Turn one transcript or audio file into a complete content pack.")

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("OpenAI API key", value=os.getenv("OPENAI_API_KEY", ""), type="password")
    text_model = st.text_input("Text generation model", value=os.getenv("OPENAI_TEXT_MODEL", "gpt-4.1-mini"))
    audio_model = st.text_input("Audio transcription model", value=os.getenv("OPENAI_AUDIO_MODEL", "gpt-transcribe"))
    language = st.selectbox("Translation language", ["Hindi", "Gujarati", "Spanish", "French", "German"], index=0)
    st.info("Your API key is used only for requests from this app. Do not share it or commit it to GitHub.")

tab1, tab2, tab3 = st.tabs(["Generate content", "Generated files", "About"])

with tab1:
    left, right = st.columns([1, 1])
    with left:
        st.subheader("1. Add your source")
        source_type = st.radio("Choose input", ["Paste transcript", "Upload audio"], horizontal=True)
        transcript = ""
        uploaded_audio = None
        if source_type == "Paste transcript":
            transcript = st.text_area("Paste your video/audio transcript", height=260,
                                      placeholder="Paste the spoken words here...")
        else:
            uploaded_audio = st.file_uploader("Upload audio", type=["mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm"])
            st.caption("Audio transcription requires an audio file supported by the OpenAI transcription API.")
    with right:
        st.subheader("2. Content requirements")
        topic = st.text_input("Main topic (optional)", placeholder="e.g. Python for beginners")
        tone = st.selectbox("Writing tone", ["Friendly and helpful", "Professional", "Simple and beginner-friendly", "Informative"])
        blog_words = st.slider("Blog length (approx. words)", 300, 1000, 600, 50)
        include_social = st.multiselect("Social platforms", ["YouTube", "X / Twitter", "LinkedIn", "Instagram"],
                                        default=["YouTube", "X / Twitter", "LinkedIn", "Instagram"])

    generate = st.button("🚀 Generate content pack", type="primary", use_container_width=True)

    if generate:
        if not api_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
        elif source_type == "Paste transcript" and not transcript.strip():
            st.warning("Please paste a transcript.")
        elif source_type == "Upload audio" and uploaded_audio is None:
            st.warning("Please upload an audio file.")
        else:
            try:
                client = OpenAI(api_key=api_key)
                with st.spinner("Preparing transcript..."):
                    if uploaded_audio is not None:
                        audio_bytes = uploaded_audio.getvalue()
                        import io
                        audio_file = io.BytesIO(audio_bytes)
                        audio_file.name = uploaded_audio.name
                        transcription = client.audio.transcriptions.create(
                            model=audio_model,
                            file=audio_file
                        )
                        transcript = transcription.text

                st.success("Transcript ready.")
                with st.expander("View transcript"):
                    st.write(transcript)

                prompt = f"""
You are an expert content team helping a creator repurpose one video transcript.
Create a complete content pack based ONLY on the transcript below.
Do not invent facts, statistics, quotations, or claims. If information is missing, omit it.
Main topic: {topic or "Infer from transcript"}
Tone: {tone}
Approximate blog length: {blog_words} words
Social platforms requested: {", ".join(include_social) if include_social else "None"}

Return valid JSON only, with exactly these top-level keys:
"content_slug", "blog_post", "seo_title", "seo_description",
"key_takeaways", "youtube_description", "social_posts",
"thumbnail_concept", "translated_blog_post", "translated_key_takeaways".

Requirements:
- blog_post: Markdown article with useful H2 headings.
- seo_title: concise, ideally 50-60 characters.
- seo_description: one clear sentence, ideally 140-160 characters.
- key_takeaways: exactly 5 concise strings.
- youtube_description: useful video description with a gentle call to action.
- social_posts: JSON object with keys only for requested platforms; short, platform-appropriate text.
- thumbnail_concept: one sentence describing a clear visual idea; do not create an image.
- translated_blog_post and translated_key_takeaways: translate into {language}; preserve meaning and Markdown structure.
- content_slug: lowercase hyphen-separated filename slug.

TRANSCRIPT:
{transcript}
"""
                with st.spinner("Generating blog, SEO text, social posts and translation..."):
                    response = client.responses.create(
                        model=text_model,
                        input=prompt
                    )
                    raw = response.output_text.strip()
                    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.I)
                    data = json.loads(raw)

                slug = re.sub(r"[^a-z0-9-]", "", data.get("content_slug", "").lower().replace(" ", "-")) or "content-pack"
                stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
                folder = OUTPUT_DIR / f"{slug}-{stamp}"
                folder.mkdir(parents=True, exist_ok=True)

                (folder / "transcript.txt").write_text(transcript, encoding="utf-8")
                (folder / "content_pack.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                (folder / "blog_post_en.md").write_text(data.get("blog_post", ""), encoding="utf-8")
                (folder / f"blog_post_{language.lower()}.md").write_text(data.get("translated_blog_post", ""), encoding="utf-8")
                (folder / "key_takeaways.txt").write_text("\n".join(data.get("key_takeaways", [])), encoding="utf-8")
                (folder / "key_takeaways_translated.txt").write_text("\n".join(data.get("translated_key_takeaways", [])), encoding="utf-8")
                (folder / "social_posts.json").write_text(json.dumps(data.get("social_posts", {}), ensure_ascii=False, indent=2), encoding="utf-8")
                (folder / "youtube_description.txt").write_text(data.get("youtube_description", ""), encoding="utf-8")
                (folder / "seo.txt").write_text(
                    f"SEO Title:\n{data.get('seo_title','')}\n\nSEO Description:\n{data.get('seo_description','')}\n",
                    encoding="utf-8")
                (folder / "thumbnail_concept.txt").write_text(data.get("thumbnail_concept", ""), encoding="utf-8")

                st.session_state["latest_data"] = data
                st.session_state["latest_folder"] = str(folder)
                st.success(f"Content pack saved in: {folder}")
            except json.JSONDecodeError:
                st.error("The AI response was not valid JSON. Please try again.")
            except Exception as exc:
                st.error(f"Something went wrong: {exc}")

    data = st.session_state.get("latest_data")
    if data:
        st.divider()
        st.subheader("3. Your generated content")
        st.markdown("### Blog post (English)")
        st.markdown(data.get("blog_post", ""))
        st.markdown("### SEO")
        st.write("**Title:**", data.get("seo_title", ""))
        st.write("**Description:**", data.get("seo_description", ""))
        st.markdown("### Key takeaways")
        for item in data.get("key_takeaways", []):
            st.markdown(f"- {item}")
        st.markdown("### YouTube description")
        st.write(data.get("youtube_description", ""))
        st.markdown("### Social posts")
        st.json(data.get("social_posts", {}))
        st.markdown("### Thumbnail concept")
        st.write(data.get("thumbnail_concept", ""))
        st.markdown(f"### {language} translation")
        st.markdown(data.get("translated_blog_post", ""))
        st.download_button("Download complete content pack (JSON)",
                           data=json.dumps(data, ensure_ascii=False, indent=2),
                           file_name="content_pack.json", mime="application/json")

with tab2:
    st.subheader("Saved output folders")
    folders = sorted([p for p in OUTPUT_DIR.iterdir() if p.is_dir()], reverse=True)
    if not folders:
        st.info("No generated content packs yet.")
    else:
        for folder in folders:
            with st.expander(folder.name):
                for path in sorted(folder.iterdir()):
                    st.write(f"📄 {path.name}")

with tab3:
    st.subheader("How it works")
    st.markdown("""
1. Paste a transcript **or** upload an audio file.
2. If audio is uploaded, the app transcribes it using the OpenAI audio transcription API.
3. The text model creates a blog, SEO metadata, takeaways, social posts, a thumbnail concept and a translation.
4. The app saves the generated content as separate files under `outputs/`.

**Important:** This starter project creates a thumbnail *concept*, not a finished thumbnail image.
API usage may incur charges. Check your OpenAI account's pricing and usage limits.
""")
