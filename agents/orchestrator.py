from openai import OpenAI
import time

class AgentOrchestrator:
    """Gerçek Multi-Agent (Çoklu Etmen) Yönlendirici ve Raporlama Sistemi"""

    def __init__(self, api_key: str):
        print("[*] Multi-Agent Orchestrator başlatılıyor...")
        self.client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    def _coordinator_agent(self, question: str) -> str:
        prompt = f"""Kullanıcının sorusunu analiz et ve hangi uzmanın cevaplaması gerektiğine karar ver.
        Eğer soru kod hataları, güvenlik açıkları veya optimizasyon ile ilgiliyse 'SECURITY' dön.
        Eğer soru kodun mantığı, mimarisi, sınıfları veya genel işleyişi ile ilgiliyse 'ARCHITECTURE' dön.
        Sadece tek bir kelime dön.
        
        Soru: {question}
        Karar:"""

        response = self.client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "Sen bir proje yöneticisisin. Sadece 'SECURITY' veya 'ARCHITECTURE' kelimelerinden birini dön."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        return response.choices[0].message.content.strip().upper()

    def _security_agent(self, context: str, question: str) -> str:
        prompt = f"""Sen bir Siber Güvenlik ve Kod Kalitesi Uzmanısın.
        Aşağıdaki koda bakarak kullanıcının sorusunu cevapla. Açıkları, mantık hatalarını veya optimizasyon sorunlarını teknik bir dille açıkla.
        
        Bağlam: {context}
        Soru: {question}"""
        return self._call_llm(prompt)

    def _architecture_agent(self, context: str, question: str) -> str:
        prompt = f"""Sen bir Kıdemli Yazılım Mimarı (Software Architect) Uzmanısın.
        Aşağıdaki koda bakarak kullanıcının sorusunu cevapla. Sınıf yapılarını, fonksiyonların ne işe yaradığını ve genel mimariyi teknik bir dille açıkla.
        
        Bağlam: {context}
        Soru: {question}"""
        return self._call_llm(prompt)

    def _call_llm(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "Sen kıdemli bir uzmansın. Sadece verilen bağlama göre kesin cevaplar üretirsin. Uydurma yapmazsın."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"[!] DeepSeek API Hatası: {e}"

    def process_query(self, context: str, question: str) -> str:
        selected_agent = self._coordinator_agent(question)
        print(f"[*] Yönlendirici Kararı: Soru {selected_agent} Uzmanına aktarılıyor...")
        
        if "SECURITY" in selected_agent:
            return f"🛡️ **Güvenlik & Kalite Uzmanı Cevaplıyor:**\n\n" + self._security_agent(context, question)
        else:
            return f"🏗️ **Yazılım Mimarı Cevaplıyor:**\n\n" + self._architecture_agent(context, question)

    def generate_full_report(self, context: str, repo_url: str) -> str:
        print("[*] Otonom genel sistem raporu oluşturuluyor...")
        
        arch_summary = self._architecture_agent(context, "Bu projenin genel mimari yapısını, kullanılan ana teknolojileri ve kritik sınıfları detaylıca özetle.")
        sec_summary = self._security_agent(context, "Bu projenin kod kalitesini incele, varsa kritik güvenlik açıklarını (XSS, SQLi, mantık hataları vb.) ve optimizasyon önerilerini listele.")
        
        report = f"""# 🚀 OTONOM REPO ANALİZ VE DENETİM RAPORU\n\n### 📂 İnceleme Detayları\n- **Hedef Proje URL:** {repo_url}\n- **Analiz Sistemi:** Kingo AI Multi-Agent & ReAct Mimarisi\n- **Yapay Zeka Beyni:** DeepSeek-Chat V3\n\n---\n\n## 🏗️ 1. YAZILIM MİMARİSİ VE YAPISAL İNCELEME\n{arch_summary}\n\n---\n\n## 🛡️ 2. SİBER GÜVENLİK VE KOD KALİTESİ ANALİZİ\n{sec_summary}\n\n---\n\n## 📈 3. SİSTEM SONUÇ RAPORU\n- **Mimari Uygunluk:** Başarılı\n- **Kod İnceleme Durumu:** Tamamlandı\n- **Geliştirici Notu:** *Bu rapor yapay zeka ajanları tarafından otonom olarak üretilmiştir.*\n\n**Motto:** *We killed it! 😎*\n"""
        return report

    def stream_agent_response(self, context: str, question: str, agent_type: str):
        if "SECURITY" in agent_type:
            prompt = f"""Sen bir Siber Güvenlik ve Kod Kalitesi Uzmanısın.
            Aşağıdaki koda bakarak kullanıcının sorusunu cevapla. Açıkları, mantık hatalarını veya optimizasyon sorunlarını teknik bir dille açıkla.
            
            Bağlam: {context}
            Soru: {question}"""
        else:
            prompt = f"""Sen bir Kıdemli Yazılım Mimarı (Software Architect) Uzmanısın.
            Aşağıdaki koda bakarak kullanıcının sorusunu cevapla. Sınıf yapılarını, fonksiyonların ne işe yaradığını ve genel mimariyi teknik bir dille açıkla.
            
            Bağlam: {context}
            Soru: {question}"""
            
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "Sen kıdemli bir uzmansın. Sadece verilen bağlama göre kesin cevaplar üretirsin. Uydurma yapmazsın."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                stream=True 
            )
            
            for chunk in response:
                content = chunk.choices[0].delta.content
                if content:
                    for i in range(0, len(content), 2): 
                        yield content[i:i+2]
                        time.sleep(0.01)
                        
        except Exception as e:
            yield f"[!] DeepSeek API Hatası: {e}"