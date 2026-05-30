import subprocess

class StaticAnalysisAgent:
    def __init__(self):
        self.name = "Static Analysis Agent"

    async def analyze(self, workspace_dir: str):
        # Eğer çalışma alanı (indirilen kodlar) yoksa hata dön
        if not workspace_dir:
            return {"status": "error", "message": "Çalışma alanı bulunamadı."}

        try:
            # İşletim sisteminin terminalinde şu komutu arka planda çalıştırıyoruz: ruff check <klasör>
            result = subprocess.run(
                ["ruff", "check", workspace_dir],
                capture_output=True,
                text=True,
                check=False # Ruff hata bulduğunda sistemin çökmesini istemiyoruz, çünkü zaten amacı hataları bulmak!
            )
            
            # Ruff'ın bulduğu sonuçları alıyoruz
            output = result.stdout if result.stdout else result.stderr
            
            # Bulunan sorun sayısını (kabaca satır sayısından) hesaplıyoruz
            issues_count = len(output.strip().split('\n')) if output else 0

            return {
                "status": "success",
                "tools_used": ["ruff"],
                "issues_found": issues_count,
                # Çıktı çok uzunsa Swagger'ı dondurmamak için ilk 500 karakteri alıyoruz
                "raw_output": output[:500] + "..." if len(output) > 500 else output,
                "message": "Gerçek ruff analizi tamamlandı."
            }
        except Exception as e:
            return {"status": "error", "message": f"Ruff çalıştırılamadı: {str(e)}"}