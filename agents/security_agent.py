import subprocess

class SecurityAgent:
    def __init__(self):
        self.name = "Security Agent"

    async def scan(self, workspace_dir: str):
        if not workspace_dir:
            return {"status": "error", "message": "Çalışma alanı bulunamadı."}

        try:
            # İşletim sisteminin terminalinde şu komutu çalıştırıyoruz: bandit -r <klasör>
            result = subprocess.run(
                ["bandit", "-r", workspace_dir],
                capture_output=True,
                text=True,
                check=False # Bandit açık bulursa sistem çökmesin diye False yapıyoruz
            )
            
            output = result.stdout if result.stdout else result.stderr
            
            return {
                "status": "success",
                "tools_used": ["bandit"],
                # Çıktı çok uzunsa Swagger'ı dondurmamak için ilk 500 karakteri alıyoruz
                "raw_output": output[:500] + "..." if len(output) > 500 else output,
                "message": "Gerçek Bandit güvenlik taraması tamamlandı."
            }
        except Exception as e:
            return {"status": "error", "message": f"Bandit çalıştırılamadı: {str(e)}"}