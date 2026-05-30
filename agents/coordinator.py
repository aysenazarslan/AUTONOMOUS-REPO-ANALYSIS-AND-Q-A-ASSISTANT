import streamlit as st
import os
import subprocess
import shutil
import uuid
import glob
import stat
from core.rag_engine import RAGEngine
from agents.orchestrator import AgentOrchestrator

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Kingo AI Asistan", page_icon="🚀", layout="wide")

# --- YARDIMCI FONKSİYONLAR ---
def force_remove_readonly(func, path, exc_info):
    """Windows'taki gizli/salt-okunur .git dosyalarını zorla silmek için dosya yetkisini açar."""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass

def clean_old_workspaces():
    """Geçmişten kalan tüm repo klasörlerini ve veritabanı çöplerini zorla (force) siler."""
    old_repos = glob.glob("downloaded_repo_*")
    for folder in old_repos:
        try:
            shutil.rmtree(folder, onerror=force_remove_readonly)
        except Exception:
            pass 
            
    try:
        if os.path.exists("chroma_db"):
            shutil.rmtree("chroma_db", onerror=force_remove_readonly)
    except Exception:
        pass

def clone_github_repo(repo_url, token=None):
    """GitHub reposunu (Public veya Private) indirir. Kurumsal PAT desteği ve hata maskeleme içerir."""
    unique_id = str(uuid.uuid4())[:8]
    target_dir = f"downloaded_repo_{unique_id}"
    
    # URL'yi Token ile yetkilendirilmiş formata çevir (Eğer token girildiyse)
    clone_url = repo_url
    if token and "github.com" in repo_url:
        if repo_url.startswith("https://"):
            clone_url = repo_url.replace("https://", f"https://{token}@")
        elif repo_url.startswith("http://"):
            clone_url = repo_url.replace("http://", f"http://{token}@")
            
    st.info(f"[*] Repo indiriliyor... Lütfen bekleyin.")
    try:
        # Kodun terminalde veya arayüzde şifreyi ifşa etmemesi için standart çıktıları yakalıyoruz
        subprocess.run(["git", "clone", clone_url, target_dir], check=True, capture_output=True, text=True)
        return target_dir
    except subprocess.CalledProcessError as e:
        # SİBER GÜVENLİK: Eğer indirme başarısız olursa ve hata mesajında Token varsa, onu "***" ile maskele!
        error_msg = e.stderr
        if token:
            error_msg = error_msg.replace(token, "***GIZLI_TOKEN***")
        st.error(f"❌ Git İndirme Hatası: {error_msg}") 
        return None

# --- HAFIZA (SESSION STATE) BAŞLATMA ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "system_ready" not in st.session_state:
    st.session_state.system_ready = False
if "rag" not in st.session_state:
    st.session_state.rag = None
if "qa" not in st.session_state:
    st.session_state.qa = None
if "current_repo" not in st.session_state:
    st.session_state.current_repo = None
if "generated_report" not in st.session_state:
    st.session_state.generated_report = None
if "local_repo_path" not in st.session_state:
    st.session_state.local_repo_path = None

# Uygulama açılışında çöpleri temizle
if "cleanup_done" not in st.session_state:
    clean_old_workspaces()
    st.session_state.cleanup_done = True

st.title("🚀 Otonom Repo Analiz ve Q&A Asistanı")
st.markdown("Herhangi bir public veya private GitHub reposunun URL'sini girin, yapay zeka sizin için analiz edip sorularınızı yanıtlasın! *We killed it!* 😎")

# --- SOL MENÜ (SİDEBAR) ---
with st.sidebar:
    st.header("📂 Yeni Repo Yükle")
    repo_url_input = st.text_input("GitHub URL:", placeholder="https://github.com/kullanici/repo")
    
    # --- KURUMSAL ENTEGRASYON (PRIVATE REPO) ---
    github_token_input = st.text_input(
        "GitHub Token (Özel Repolar İçin):", 
        type="password", 
        placeholder="ghp_xxxxxxxxxxxxxxxxxxxx",
        help="Public repolar için bu alanı boş bırakabilirsiniz. Private repolar için GitHub Developer Settings'ten aldığınız PAT'ı girin."
    )
    
    load_repo_btn = st.button("Repoyu İndir ve Analizi Başlat")
    
    if st.session_state.system_ready:
        st.markdown("---")
        st.sidebar.success(f"✅ Aktif Repo: {st.session_state.current_repo}")
        
        # --- TEK TUŞLA RAPOR OLUŞTURMA BÖLÜMÜ ---
        st.header("📊 Otonom Raporlama")
        if st.button("📄 Kapsamlı Raporu Hazırla"):
            with st.spinner("Ajanlar tüm kodları bir araya getirip kurumsal denetim raporu hazırlıyor..."):
                full_context = st.session_state.rag.retrieve_context("Projenin genel mimari yapısı ve kaynak kodları", n_results=15)
                report_content = st.session_state.qa.generate_full_report(full_context, st.session_state.current_repo)
                st.session_state.generated_report = report_content
                st.sidebar.success("✅ Rapor başarıyla derlendi!")
        
        if st.session_state.generated_report:
            st.download_button(
                label="📥 Raporu Bilgisayara İndir (.md)",
                data=st.session_state.generated_report,
                file_name="repo_denetim_raporu.md",
                mime="text/markdown"
            )
            
        st.markdown("---")
        if st.button("Sistemi Sıfırla"):
            clean_old_workspaces() 
            st.session_state.system_ready = False
            st.session_state.current_repo = None
            st.session_state.generated_report = None
            st.session_state.local_repo_path = None
            st.rerun()

# --- REPO YÜKLEME MANTIĞI ---
if load_repo_btn and repo_url_input:
    target_path = clone_github_repo(repo_url_input, github_token_input)
    if target_path:
        with st.spinner("Kodlar analiz ediliyor ve ajanlar eğitiliyor..."):
            rag = RAGEngine()
            qa = AgentOrchestratorapi_key=os.getenv("DEEPSEEK_API_KEY")
            rag.ingest_workspace(target_path)
            
            st.session_state.rag = rag
            st.session_state.qa = qa
            st.session_state.system_ready = True
            st.session_state.current_repo = repo_url_input
            st.session_state.messages = []
            st.session_state.generated_report = None
            st.session_state.local_repo_path = target_path # Klasör yolunu ajanların alet çantası için kaydettik
            st.rerun()

# --- SOHBET ARAYÜZÜ ---
if st.session_state.system_ready:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("İndirilen repo hakkında ne öğrenmek istersin?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.status("🤖 Multi-Agent Sistemi Çalışıyor...", expanded=True) as status:
                st.write("🔍 **Coordinator Agent:** Soru analiz ediliyor...")
                selected_agent = st.session_state.qa._coordinator_agent(prompt)
                
                st.write(f"🎯 **Karar:** Soru **{selected_agent}** agent'a aktarıldı.")
                st.write("📚 **RAG Engine:** İlgili kod parçaları veritabanından çekiliyor...")
                context = st.session_state.rag.retrieve_context(prompt, n_results=10)
                
                st.write(f"🧠 **{selected_agent} Agent:** Kodları inceliyor ve nihai cevabı üretiyor...")
                status.update(label="✅ Analiz Tamamlandı! Cevap yazılıyor...", state="complete", expanded=False)
            
            # --- %100 GARANTİLİ MANUAL DAKTİLO (STREAMING) ŞOVU ---
            if "SECURITY" in selected_agent:
                expert_header = "🛡️ **Güvenlik & Kalite Uzmanı Cevaplıyor:**\n\n"
            else:
                expert_header = "🏗️ **Yazılım Mimarı Cevaplıyor:**\n\n"
            
            # Ekranda dinamik güncellenecek boş bir alan oluşturuyoruz
            message_placeholder = st.empty()
            full_response = ""
            
            # Jeneratörden (yield) gelen her parçayı zorla ekrana basıyoruz
            # Otonom güvenlik aracı (Bandit) için local_repo_path bilgisini de fonksiyona gönderiyoruz
            for chunk in st.session_state.qa.stream_agent_response(context, prompt, selected_agent, st.session_state.local_repo_path):
                full_response += chunk
                # Metnin sonuna imleç ekleyerek daktilo görüntüsü veriyoruz
                message_placeholder.markdown(expert_header + full_response + "▌")
                
            # Akış bittiğinde imleci kaldırıp temiz nihai metni bırakıyoruz
            message_placeholder.markdown(expert_header + full_response)
            
            # Hafızaya kaydet
            full_memory_text = expert_header + full_response
            st.session_state.messages.append({"role": "assistant", "content": full_memory_text})
else:
    st.info("👈 Lütfen sol menüden bir GitHub URL'si girerek analiz sistemini başlatın.")