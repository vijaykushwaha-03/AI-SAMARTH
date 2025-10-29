from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests

from app.config import CKAN_BASE_URL


@dataclass
class CKANClient:
    api_base: str = CKAN_BASE_URL
    api_key: str = ""

    def _headers(self) -> Dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["api-key"] = self.api_key
        return headers

    def _params(self) -> Dict[str, str]:
        return {"api-key": self.api_key} if self.api_key else {}

    def _json(self, resp: requests.Response) -> Dict[str, Any]:
        try:
            return resp.json()
        except Exception:
            snippet = resp.text[:300].replace("\n", " ")
            raise RuntimeError(f"CKAN returned non-JSON (status {resp.status_code}): {snippet}")

    def search_datasets(self, query: str, rows: int = 10) -> Dict[str, Any]:
        url = f"{self.api_base}/action/package_search"
        params = {"q": query, "rows": rows}
        params.update(self._params())
        resp = requests.get(url, params=params, headers=self._headers(), timeout=60)
        resp.raise_for_status()
        return self._json(resp)

    def get_package(self, dataset_id: str) -> Dict[str, Any]:
        url = f"{self.api_base}/action/package_show"
        params = {"id": dataset_id}
        params.update(self._params())
        resp = requests.get(url, params=params, headers=self._headers(), timeout=60)
        resp.raise_for_status()
        return self._json(resp)

    def download_resource(self, resource_url: str, dest_path: str) -> None:
        with requests.get(resource_url, headers=self._headers(), timeout=300, stream=True) as r:
            r.raise_for_status()
            with open(dest_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
