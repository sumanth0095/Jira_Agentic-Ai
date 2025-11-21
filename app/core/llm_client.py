import json
import re
import requests
from app.core.logger import get_logger
from app.config import (
    OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT,
    API_VERSION,
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    LLM_PROVIDER,
)


class LLMClient:
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self.provider = LLM_PROVIDER.lower()

        # Azure config
        self.azure_api_key = OPENAI_API_KEY
        self.azure_endpoint = AZURE_OPENAI_ENDPOINT
        self.azure_deployment = AZURE_OPENAI_DEPLOYMENT

        # OpenRouter config
        self.openrouter_api_key = OPENROUTER_API_KEY
        self.openrouter_model = OPENROUTER_MODEL


    # ------------------------------------------------------------------
    # Public API - Smart LLM Selector
    # ------------------------------------------------------------------
    def chat_completion(self, system_prompt: str, user_prompt: str) -> dict:
        try:
            if self.provider == "azure":
                return self._call_azure(system_prompt, user_prompt)

            if self.provider == "openrouter":
                return self._call_openrouter(system_prompt, user_prompt)

            raise ValueError(f"Invalid LLM Provider: {self.provider}")

        except Exception as ex:
            self.logger.error(f"LLM call failed: {str(ex)}")
            return {"error": str(ex)}

    # ------------------------------------------------------------------
    # JSON Cleaner (Upgraded)
    # ------------------------------------------------------------------
    @staticmethod
    def safe_parse_json(text: str):
        """
        Extract JSON object from messy LLM output.
        """

        # Remove markdown
        text = text.replace("```json", "").replace("```", "")
        text = text.strip()

        # Extract the first {...} structure
        match = re.search(r"{[\s\S]*}", text)
        if not match:
            return {}

        json_str = match.group()

        # Fix common JSON issues
        json_str = (
            json_str
            .replace("\n", " ")
            .replace("\t", " ")
            .replace("'", '"')
        )

        try:
            return json.loads(json_str)
        except Exception:
            return {}


    # ------------------------------------------------------------------
    # Azure OpenAI Chat Completion
    # ------------------------------------------------------------------
    def _call_azure(self, system_prompt, user_prompt):
        try:
            url = (
                f"{self.azure_endpoint}/openai/deployments/"
                f"{self.azure_deployment}/chat/completions?api-version={API_VERSION}"
            )

            headers = {
                "Content-Type": "application/json",
                "api-key": self.azure_api_key,
            }

            payload = {
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.2,
                "response_format": {"type": "json_object"},
            }

            response = requests.post(url, headers=headers, json=payload)
            self.logger.debug(f"[AZURE RAW RESPONSE] {response.text}")

            response.raise_for_status()
            result = response.json()
            raw_content = result["choices"][0]["message"]["content"]

            self.logger.debug(f"[AZURE RAW STRING] {raw_content}")
            return self.safe_parse_json(raw_content)

        except Exception as ex:
            self.logger.error(f"Azure LLM error: {ex}")
            return {"error": str(ex)}


    # ------------------------------------------------------------------
    # OpenRouter Chat Completion
    # ------------------------------------------------------------------
    def _call_openrouter(self, system_prompt, user_prompt):
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.openrouter_api_key}",
            }

            payload = {
                "model": self.openrouter_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": 0.2,
                # ❗ OpenRouter may ignore this — parsing still required
                "response_format": {"type": "json_object"},
            }

            response = requests.post(url, headers=headers, json=payload)
            self.logger.debug(f"[OPENROUTER RAW RESPONSE] {response.text}")

            response.raise_for_status()
            result = response.json()
            raw_content = result["choices"][0]["message"]["content"]

            self.logger.debug(f"[OPENROUTER RAW STRING] {raw_content}")
            return self.safe_parse_json(raw_content)

        except Exception as ex:
            self.logger.error(f"OpenRouter LLM error: {ex}")
            return {"error": str(ex)}
