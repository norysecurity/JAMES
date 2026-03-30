import chromadb
from chromadb.config import Settings
from datetime import datetime
from pathlib import Path
import uuid

# JAMES GLOBAL - Core/MemoryEngine.py
# Memoria semantica de longo prazo do James.
# Usa ChromaDB (banco de dados vetorial) para armazenar e buscar
# memorias por SIGNIFICADO, nao apenas por palavras exatas.
# Ex: Perguntar "aquela loja de sapatos" vai encontrar a memoria
# de "entramos em uma sapataria vermelha" automaticamente.

class MemoryEngine:
    def __init__(self, persist_path: str = None):
        if persist_path is None:
            persist_path = str(Path(__file__).parent.parent / "Dev" / "memory" / "brain_db")

        # Inicializa ChromaDB com persistencia em disco
        self.client = chromadb.PersistentClient(path=persist_path)

        # Colecao principal de memorias do James
        self.collection = self.client.get_or_create_collection(
            name="james_memories",
            metadata={"description": "Memorias de longo prazo do James"}
        )
        print(f"[MEMORY] Banco vetorial carregado. Total de memorias: {self.collection.count()}")

    def save(self, document: str, metadata: dict = None):
        """
        Salva uma nova memoria no banco vetorial.
        - document: o texto da memoria (conversa, evento, observacao)
        - metadata: informacoes extras (tipo, data, etc.)
        """
        if metadata is None:
            metadata = {}

        # Adiciona timestamp automaticamente
        metadata["timestamp"] = datetime.now().isoformat()
        metadata["date"] = datetime.now().strftime("%Y-%m-%d")

        self.collection.add(
            documents=[document],
            metadatas=[metadata],
            ids=[str(uuid.uuid4())]
        )

    def search(self, query: str, n_results: int = 5) -> list:
        """
        Busca memorias relevantes por significado semantico.
        Retorna as N memorias mais proximas da query.
        """
        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(n_results, self.collection.count())
        )

        memories = []
        if results and results["documents"]:
            for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
                memories.append({"document": doc, "metadata": meta})
        return memories

    def save_observation(self, text: str):
        """Atalho para salvar uma observacao rapida do James."""
        self.save(document=text, metadata={"type": "observation"})

    def save_task(self, task: str, status: str = "pending"):
        """Salva uma tarefa na memoria para acompanhamento futuro."""
        self.save(
            document=f"TAREFA: {task}",
            metadata={"type": "task", "status": status}
        )

    def get_all(self, limit: int = 50) -> list:
        """Retorna as ultimas memorias salvas."""
        if self.collection.count() == 0:
            return []
        results = self.collection.get(limit=limit)
        return results
