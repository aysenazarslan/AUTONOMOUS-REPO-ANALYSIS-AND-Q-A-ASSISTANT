import os
import ast
import uuid
import chromadb

class PythonASTChunker(ast.NodeVisitor):
    def __init__(self, source_code, file_path):
        self.source_code = source_code
        self.file_path = file_path
        self.chunks = []
        self.lines = source_code.splitlines()

    def extract_code(self, node):
        start = node.lineno - 1
        end = getattr(node, 'end_lineno', len(self.lines))
        return "\n".join(self.lines[start:end])

    def visit_FunctionDef(self, node):
        code_block = self.extract_code(node)
        self.chunks.append({
            "text": f"File: {self.file_path}\nFunction: {node.name}\n```python\n{code_block}\n```",
            "metadata": {"type": "function", "name": node.name, "file": self.file_path}
        })
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        code_block = self.extract_code(node)
        self.chunks.append({
            "text": f"File: {self.file_path}\nClass: {node.name}\n```python\n{code_block}\n```",
            "metadata": {"type": "class", "name": node.name, "file": self.file_path}
        })
        self.generic_visit(node)

class RAGEngine:
    def __init__(self):
        print("[*] Akıllı RAG Engine Başlatılıyor...")
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        self.fallback_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        
        print("[*] ChromaDB Vektör Veritabanına Bağlanılıyor...")
        self.chroma_client = chromadb.PersistentClient(path="chroma_db")
        try:
            self.chroma_client.delete_collection(name="repo_collection")
            print("[*] Eski veritabanı koleksiyonu temizlendi.")
        except Exception:
            print("[*] Yeni veritabanı koleksiyonu oluşturuluyor.")
        
        self.collection = self.chroma_client.create_collection(name="repo_collection")
        print("[*] Veritabanı Hazır!")

    def ingest_workspace(self, repo_path: str):
        print(f"[*] {repo_path} klasöründeki dosyalar taranıyor (Akıllı Filtreleme Aktif)...")
        
        # 1. GÖRMEZDEN GELİNECEK KLASÖRLER (Kara Liste)
        ignore_dirs = {".git", "tests", "docs", "locale", "po", "venv", "env", "images", "assets", "examples"}
        
        # 2. İZİN VERİLEN DOSYA UZANTILARI (Beyaz Liste)
        allowed_extensions = (".py", ".md", ".txt")
        
        for root, dirs, files in os.walk(repo_path):
            # DÜZELTME: Kısmi metin ("po" in "repo") yerine tam klasör adı eşleşmesi yapıyoruz
            path_parts = set(root.replace("\\", "/").split("/"))
            if not ignore_dirs.isdisjoint(path_parts):
                continue
                
            for file in files:
                if not file.endswith(allowed_extensions):
                    continue
                
                if file.startswith("test_"):
                    continue
                    
                file_path = os.path.join(root, file)
                print(f" -> İşleniyor: {file}") 
                
                if file.endswith(".py"):
                    self._ingest_python_file(file_path)
                else:
                    self._ingest_generic_file(file_path)
                    
        print("[*] Tüm GEREKLİ dosyalar başarıyla vektör veritabanına kaydedildi!")

    def _ingest_python_file(self, file_path: str):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            tree = ast.parse(content)
            chunker = PythonASTChunker(content, file_path)
            chunker.visit(tree)
            
            for chunk in chunker.chunks:
                unique_id = str(uuid.uuid4())
                self.collection.add(
                    documents=[chunk["text"]],
                    metadatas=[chunk["metadata"]],
                    ids=[unique_id]
                )
        except Exception as e:
            print(f" [!] Hata atlandı ({file_path}): {e}")

    def _ingest_generic_file(self, file_path: str):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            chunks = self.fallback_splitter.split_text(content)
            for chunk in chunks:
                unique_id = str(uuid.uuid4())
                self.collection.add(
                    documents=[f"File: {file_path}\n{chunk}"],
                    metadatas=[{"file": file_path, "type": "generic"}],
                    ids=[unique_id]
                )
        except Exception:
            pass
            
    def retrieve_context(self, query: str, n_results: int = 10) -> str:
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            # DÜZELTME: Gelen sonuçların gerçekten dolu olup olmadığını daha sıkı kontrol ediyoruz
            if results and "documents" in results and results["documents"] and len(results["documents"][0]) > 0:
                context_str = "\n\n---\n\n".join(results["documents"][0])
                if context_str.strip():
                    return context_str
            return "İlgili kod bağlamı bulunamadı."
        except Exception as e:
            return f"RAG Arama Hatası: {e}"