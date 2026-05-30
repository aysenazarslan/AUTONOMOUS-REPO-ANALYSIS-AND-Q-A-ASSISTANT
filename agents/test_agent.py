import subprocess

class TestAgent:
    def __init__(self):
        self.name = "Test Agent"

    async def run_tests(self, workspace_dir: str):
        if not workspace_dir:
            return {"status": "error", "message": "Çalışma alanı bulunamadı."}

        try:
            # İşletim sisteminin terminalinde pytest'i indirilen kodların klasöründe çalıştırıyoruz
            # cwd=workspace_dir parametresi, komutun doğrudan o klasörün İÇİNDE çalışmasını sağlar
            result = subprocess.run(
                ["pytest", "--cov=.", "-v"],
                cwd=workspace_dir, 
                capture_output=True,
                text=True,
                check=False # Testler başarısız olsa bile sistem çökmeyecek, sadece sonuçları alacağız
            )
            
            output = result.stdout if result.stdout else result.stderr
            
            return {
                "status": "success",
                "tools_used": ["pytest", "pytest-cov"],
                # Çıktı çok uzunsa Swagger'ı dondurmamak için ilk 1000 karakteri alıyoruz
                "raw_output": output[:1000] + "...\n(Çıktı kısaltıldı)" if len(output) > 1000 else output,
                "message": "Gerçek Pytest ve Coverage analizi tamamlandı."
            }
        except Exception as e:
            return {"status": "error", "message": f"Pytest çalıştırılamadı: {str(e)}"}