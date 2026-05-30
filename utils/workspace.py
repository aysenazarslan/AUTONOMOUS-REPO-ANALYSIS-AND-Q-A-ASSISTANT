import subprocess
import tempfile
import shutil
import os

class WorkspaceManager:
    def __init__(self):
        # İşletim sisteminin geçici dosyalar (temp) klasöründe bize özel bir alan açar
        self.work_dir = tempfile.mkdtemp(prefix="multi_agent_repo_")

    def clone_repo(self, repo_url: str):
        """GitHub deposunu geçici klasöre indirir."""
        try:
            # git clone <repo_url> <hedef_klasor> komutunu arka planda çalıştırıyoruz
            subprocess.run(
                ["git", "clone", repo_url, self.work_dir],
                check=True,
                capture_output=True,
                text=True
            )
            return self.work_dir
        except subprocess.CalledProcessError as e:
            return None

    def cleanup(self):
        """İşimiz bittiğinde indirilen dosyaları tamamen siler."""
        if os.path.exists(self.work_dir):
            shutil.rmtree(self.work_dir, ignore_errors=True)