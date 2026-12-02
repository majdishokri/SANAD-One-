"""Optional local Falcon adapter. No model weights or credentials in this repository."""
import re
from .agent import Generation

MODEL_ID = 'tiiuae/Falcon-H1-1.5B-Deep-Instruct'

class FalconPlanner:
    name = MODEL_ID
    def __init__(self, revision: str, device: str = 'auto'):
        if not re.fullmatch(r'[0-9a-f]{40}', revision):
            raise ValueError('pin an exact model commit SHA')
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        self.device = ('cuda' if torch.cuda.is_available() else 'cpu') if device == 'auto' else device
        self.revision = revision
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=revision, trust_remote_code=False)
        self.model = AutoModelForCausalLM.from_pretrained(
            MODEL_ID, revision=revision, trust_remote_code=False,
            torch_dtype=torch.float16 if self.device.startswith('cuda') else torch.float32)
        self.parameters = sum(p.numel() for p in self.model.parameters())
        if self.parameters > 3_000_000_000:
            raise ValueError('model exceeds configured parameter limit')
        self.model.to(self.device).eval()

    def generate(self, prompt: str, max_new_tokens: int) -> Generation:
        rendered = self.tokenizer.apply_chat_template(
            [{'role': 'user', 'content': prompt}], tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(rendered, return_tensors='pt', add_special_tokens=False).to(self.device)
        with self.torch.inference_mode():
            out = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
                                      pad_token_id=self.tokenizer.eos_token_id)
        suffix = out[0, inputs['input_ids'].shape[1]:]
        text = self.tokenizer.decode(suffix, skip_special_tokens=True).strip()
        # Deep reasoning checkpoints may precede the response with a thought block.
        if '</think>' in text:
            text = text.rsplit('</think>',1)[1].strip()
        return Generation(text, int(suffix.numel()))
