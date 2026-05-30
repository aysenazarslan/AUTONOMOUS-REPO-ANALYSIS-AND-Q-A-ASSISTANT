import os
import asyncio
from core.rag_engine import RAGEngine
from agents.qa_agent import QAAgent
# Eğer workspace_manager.py dosyan hazır değilse, test için direkt kendi proje klasörümüzü vereceğiz!

async def main():
    print("==================================================")
    print("🚀 OTONOM REPO ANALİZ VE Q&A ASİSTANINA HOŞ GELDİN")
    print("==================================================\n")

    # 1. Etmenleri Başlat
    rag = RAGEngine()
    # Sadece bu satırı değiştiriyorsun
    qa = QAAgent(api_key="sk-e36482d37d6d47f78c6b5ba0f5ca9236")

    # 2. Test İçin Çalışma Alanı Belirle
    # Şimdilik GitHub'dan indirmek yerine, ajanlara kendi yazdığımız kodları okutalım!
    # Kendi klasörümüzü (root directory) workspace olarak veriyoruz.
    workspace_dir = os.path.dirname(os.path.abspath(__file__)) 
    
    print(f"\n[*] Çalışma alanı ayarlandı: {workspace_dir}")
    print("[*] RAG Engine kodları okumaya başlıyor...\n")
    
    # 3. Kodları Vektör Veritabanına Yükle
    rag.ingest_workspace(workspace_dir)

    print("\n✅ Sistem Hazır! (Çıkmak için 'q' veya 'exit' yazın)")
    print("==================================================\n")

    # 4. İnteraktif Soru-Cevap Döngüsü
    while True:
        user_query = input("Kingo, repo hakkında ne öğrenmek istersin? \n> ")
        
        if user_query.lower() in ['q', 'exit', 'çıkış']:
            print("Görüşmek üzere! We killed it! 😎")
            break
            
        if not user_query.strip():
            continue

        print("\n[*] RAG Engine veritabanında kodları tarıyor...")
        # Sorunla ilgili en iyi 3 kod parçasını bul
        context = rag.retrieve_context(user_query, n_results=10)
        
        print("[*] deepseek düşünüyor...\n")
        # Bulunan kodları ve soruyu Ollama'ya gönder
        answer = qa.answer_question(context, user_query)
        
        print("🤖 ASİSTAN CEVABI:")
        print("-" * 50)
        print(answer)
        print("-" * 50 + "\n")

if __name__ == "__main__":
    # Windows'ta asyncio hatalarını önlemek için ufak bir ayar
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())