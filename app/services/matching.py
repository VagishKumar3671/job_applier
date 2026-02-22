from sentence_transformers import SentenceTransformer, util
import torch
from typing import List, Optional
from app.core.config import settings

class MatchingService:
    def __init__(self):
        # We initialize the model. In production, this should be done at startup
        # and reused to avoid memory overhead.
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)

    def get_embedding(self, text: str) -> List[float]:
        return self.model.encode(text).tolist()

    def compute_similarity(self, resume_embedding: List[float], job_embedding: List[float]) -> float:
        # Cosine similarity using torch
        sim = util.cos_sim(torch.tensor(resume_embedding), torch.tensor(job_embedding))
        return float(sim.item()) * 100

    async def score_job(self, resume_text: str, job_description: str) -> float:
        # High-level method to score a job against a resume
        resume_emb = self.model.encode(resume_text)
        job_emb = self.model.encode(job_description)
        sim = util.cos_sim(resume_emb, job_emb)
        return float(sim.item()) * 100
