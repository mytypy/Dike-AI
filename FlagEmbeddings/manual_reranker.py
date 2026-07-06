import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


class ManualReranker:
    def __init__(self, model_path: str, cache_dir: str = None, use_fp16: bool = True):
        print(f'CUDA IS AVAILABLE: {torch.cuda.is_available()}')
        print(f'CUDA DEVICE COUNT {torch.cuda.device_count()}')
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_path,
            use_fast=True,
            cache_dir=cache_dir,
        )

        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_path,
            cache_dir=cache_dir,
        )

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = self.model.to(self.device)

        if use_fp16 and self.device.type == "cuda":
            self.model = self.model.half()

        self.model.eval()

    def compute_score(self, pairs, max_length=512, batch_size=32):
        scores = []

        with torch.no_grad():
            for i in range(0, len(pairs), batch_size):
                batch = pairs[i:i+batch_size]

                inputs = self.tokenizer(
                    batch,
                    padding=True,
                    truncation=True,
                    max_length=max_length,
                    return_tensors="pt",
                ).to(self.device)

                logits = self.model(**inputs).logits.view(-1)

                scores.extend(logits.float().cpu().tolist())

        return scores