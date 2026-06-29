import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification


class ManualReranker:
    def __init__(self, model_path: str, cache_dir: str = None, use_fp16: bool = True):
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_path,
            use_fast=False,        # явно slow tokenizer
            cache_dir=cache_dir,
        )
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_path,
            cache_dir=cache_dir,
        )
        if use_fp16:
            self.model = self.model.half()
        self.model.eval()
        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.model.to(device)
        self.device = device

    def compute_score(
        self,
        pairs: list[tuple[str, str]],
        max_length: int = 512,
        normalize: bool = False,
    ) -> list[float]:
        with torch.no_grad():
            inputs = self.tokenizer(
                pairs,
                padding=True,
                truncation=True,
                max_length=max_length,
                return_tensors="pt",
            ).to(self.device)
            
            scores = self.model(**inputs).logits.view(-1).float().cpu().numpy()
            
        if normalize:
            scores = 1 / (1 + np.exp(-scores))
            
        return scores.tolist()