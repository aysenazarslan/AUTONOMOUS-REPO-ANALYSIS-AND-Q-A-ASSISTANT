import httpx

class RepoScoutAgent:
    def __init__(self):
        self.name = "Repo Scout Agent"

    async def scout(self, repo_url: str):
        # GitHub linkini API linkine dönüştürüyoruz
        # Örnek: https://github.com/pallets/flask -> https://api.github.com/repos/pallets/flask
        api_url = repo_url.replace("https://github.com/", "https://api.github.com/repos/")
        
        # GitHub'a gidip deponun temel bilgilerini çekiyoruz
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "success",
                    "language": data.get("language", "Bilinmiyor"),
                    "description": data.get("description", ""),
                    "stars": data.get("stargazers_count", 0),
                    "message": "Depo yapisi basariyla incelendi."
                }
            else:
                return {
                    "status": "error", 
                    "message": "Depo bulunamadi veya gizli olabilir."
                }