import json
import time
from openai import OpenAI
from core.rag_engine import RAGEngine
from agents.orchestrator import AgentOrchestrator

API_KEY = "sk-e36482d37d6d47f78c6b5ba0f5ca9236"
# Sol menündeki klasör adını buraya otomatik tanımladım!
REPO_PATH = "downloaded_repo_39f33a02" 

def evaluate_answer(client, question, expected, actual):
    """LLM-as-a-Judge: Ajanın verdiği cevabı, Ground Truth ile karşılaştırıp puanlar."""
    prompt = f"""Sen acımasız ve tarafsız bir hakemsin. 
    Soru: {question}
    Beklenen Kesin Cevap (Ground Truth): {expected}
    Ajanın Verdiği Cevap: {actual}
    
    Ajanın cevabı beklenen cevabı tam karşılıyorsa 'DOĞRU', eksik ama biraz mantıklıysa 'KISMEN', alakasız veya yanlışsa 'YANLIŞ' kelimesini dön. Sadece bu 3 kelimeden birini dön."""
    
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "system", "content": "Sen bir hakemsin."}, {"role": "user", "content": prompt}],
            temperature=0.1
        )
        return response.choices[0].message.content.strip().upper()
    except:
        return "HATA"

def run_benchmark():
    print("============================================================")
    print("🚀 KINGO AI - OTONOM BENCHMARK TESTİ BAŞLIYOR...")
    print("============================================================")
    
    # 1. Sistemleri Başlat
    rag = RAGEngine()
    qa = AgentOrchestrator(api_key=API_KEY)
    judge_client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")
    
    print("\n[*] RAG Veritabanı Dolduruluyor...")
    rag.ingest_workspace(REPO_PATH)
    
    # 2. Soruları Yükle
    with open("benchmark_data.json", "r", encoding="utf-8") as f:
        questions = json.load(f)
        
    results = {"DOĞRU": 0, "KISMEN": 0, "YANLIŞ": 0}
    total_time = 0
    report_lines = []
    
    print("\nID | Kategori     | Zorluk | Sonuç   | Süre (sn)")
    print("------------------------------------------------------------")
    
    # 3. Testi Ateşle!
    for q in questions:
        start_time = time.time()
        
        # Ajanı çalıştır
        context = rag.retrieve_context(q["question"], n_results=5)
        agent_answer = qa.process_query(context, q["question"])
        
        end_time = time.time()
        latency = round(end_time - start_time, 2)
        total_time += latency
        
        # Hakeme sor
        evaluation = evaluate_answer(judge_client, q["question"], q["ground_truth"], agent_answer)
        if evaluation in results:
            results[evaluation] += 1
            
        # Terminale bas
        line = f"{q['id']:<2} | {q['category']:<12} | {q['difficulty']:<6} | {evaluation:<7} | {latency}"
        print(line)
        report_lines.append(line)
        
    # 4. Raporu Çıkar
    accuracy = (results["DOĞRU"] + (results["KISMEN"] * 0.5)) / len(questions) * 100
    avg_time = round(total_time / len(questions), 2)
    
    print("============================================================")
    print(f"[+] Toplam Soru: {len(questions)}")
    print(f"[+] Doğru Yanıt: {results['DOĞRU']}")
    print(f"[+] Kısmen Doğru: {results['KISMEN']}")
    print(f"[+] Yanlış Yanıt: {results['YANLIŞ']}")
    print(f"[+] Başarı Oranı (Accuracy): %{accuracy:.1f}")
    print(f"[+] Ortalama Yanıt Süresi: {avg_time} Saniye")
    print("============================================================")
    
    # Markdown'a Kaydet
    with open("benchmark_raporu.md", "w", encoding="utf-8") as f:
        f.write("# 🚀 KINGO AI - BENCHMARK RAPORU\n\n")
        f.write(f"- **Başarı Oranı:** %{accuracy:.1f}\n")
        f.write(f"- **Ortalama Süre:** {avg_time} sn\n\n")
        f.write("```text\n")
        f.write("ID | Kategori     | Zorluk | Sonuç   | Süre (sn)\n")
        f.write("------------------------------------------------------------\n")
        f.write("\n".join(report_lines))
        f.write("\n```")

if __name__ == "__main__":
    run_benchmark()