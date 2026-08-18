"""
Local Open-Source LLM Engine (7B / 8B Models).
Loads models such as Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct, or Mistral-7B-Instruct
using Hugging Face Transformers with 4-bit / 8-bit quantization for GPU execution.
Zero authentication tokens required.
"""

import os
import warnings
from typing import Optional, List, Dict
import torch
from config.settings import settings
from src.utils.logger import logger

# Suppress Hugging Face warnings
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
warnings.filterwarnings("ignore")


class LocalLLMEngine:
    """Singleton caching engine for local open-source LLM inference."""

    _instance: Optional["LocalLLMEngine"] = None
    _pipeline = None
    _tokenizer = None
    _model = None

    def __init__(
        self,
        model_name: str = settings.LOCAL_LLM_MODEL,
        quantization: str = settings.LOCAL_LLM_QUANTIZATION
    ):
        self.model_name = model_name
        self.quantization = quantization
        self._initialize_pipeline()

    def _initialize_pipeline(self) -> None:
        """Initializes the local Hugging Face model and tokenizer with GPU acceleration."""
        if LocalLLMEngine._pipeline is not None:
            return

        import transformers
        transformers.logging.set_verbosity_error()
        from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"⚡ Initializing Local LLM '{self.model_name}' on {device} ({self.quantization} quantized)...")

        tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
            trust_remote_code=True
        )

        model_kwargs = {
            "trust_remote_code": True
        }

        if device == "cuda":
            if self.quantization == "4bit":
                from transformers import BitsAndBytesConfig
                bnb_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_compute_dtype=torch.float16
                )
                model_kwargs["quantization_config"] = bnb_config
                model_kwargs["device_map"] = "auto"
            elif self.quantization == "8bit":
                model_kwargs["load_in_8bit"] = True
                model_kwargs["device_map"] = "auto"
            else:
                model_kwargs["torch_dtype"] = torch.float16
                model_kwargs["device_map"] = "auto"
        else:
            model_kwargs["torch_dtype"] = torch.float32

        model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            **model_kwargs
        )

        LocalLLMEngine._tokenizer = tokenizer
        LocalLLMEngine._model = model
        LocalLLMEngine._pipeline = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer
        )
        logger.info(f"✅ Local LLM '{self.model_name}' loaded successfully!")

    def generate(self, prompt: str, max_new_tokens: int = settings.LOCAL_LLM_MAX_NEW_TOKENS) -> Optional[str]:
        """Generates text from prompt using chat templating."""
        if LocalLLMEngine._pipeline is None:
            self._initialize_pipeline()

        try:
            tokenizer = LocalLLMEngine._tokenizer
            pipe = LocalLLMEngine._pipeline

            messages = [{"role": "user", "content": prompt}]
            if hasattr(tokenizer, "apply_chat_template") and tokenizer.chat_template:
                formatted_prompt = tokenizer.apply_chat_template(
                    messages,
                    tokenize=False,
                    add_generation_prompt=True
                )
            else:
                formatted_prompt = prompt

            logger.debug("Generating response from Local LLM...")
            outputs = pipe(
                formatted_prompt,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                return_full_text=False,
                pad_token_id=tokenizer.eos_token_id
            )

            response_text = outputs[0]["generated_text"].strip()
            return response_text
        except Exception as e:
            logger.error(f"Local LLM generation encountered error: {e}")
            return None
