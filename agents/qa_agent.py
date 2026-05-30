from openai import OpenAI

class QAAgent:
    """Handles natural language questions using the DeepSeek API."""

    def __init__(self, api_key: str):
        print("[*] Q&A Agent başlatılıyor... Ücretli DeepSeek API'sine bağlanıldı.")
        # DeepSeek API'si, OpenAI kütüphanesi ile tam uyumlu çalışır
        self.client = OpenAI(
            api_key=api_key, 
            base_url="https://api.deepseek.com"
        )

    def answer_question(self, context: str, question: str) -> str:
        """Generates an answer based on the provided code context."""
        
        prompt = f"""Aşağıdaki bağlamı (kod parçalarını) dikkatlice incele ve kullanıcının sorusunu teknik, net ve Türkçe olarak cevapla. Eğer cevap bağlamda yoksa uydurma.

Bağlam (Kodlar):
{context}

Soru: {question}"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat", # Kodlama için çok güçlüdür
                messages=[
                    {"role": "system", "content": "Sen kıdemli bir yazılım mimarısın ve sadece verilen bağlama göre kesin cevaplar üretirsin."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.1 # Kesinlik odaklı, halüsinasyonu sıfıra indiren ayar
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"[!] DeepSeek API Hatası: {e}"