import httpx
from typing import Optional
from config import CRM_API_BASE


class ApiClient:
    def __init__(self, base_url: str = CRM_API_BASE):
        self.base_url = base_url.rstrip("/")
        self._token: Optional[str] = None
        self._sync_client: Optional[httpx.Client] = None
        self._async_client: Optional[httpx.AsyncClient] = None

    @property
    def token(self) -> Optional[str]:
        return self._token

    @token.setter
    def token(self, value: Optional[str]):
        self._token = value

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def _sync_http_client(self) -> httpx.Client:
        if self._sync_client is None:
            self._sync_client = httpx.Client()
        return self._sync_client

    async def _async_http_client(self) -> httpx.AsyncClient:
        if self._async_client is None:
            self._async_client = httpx.AsyncClient()
        return self._async_client

    async def get(self, path: str, params: Optional[dict] = None):
        client = await self._async_http_client()
        resp = await client.get(f"{self.base_url}{path}", headers=self._headers(), params=params)
        resp.raise_for_status()
        return resp.json()

    def sync_get(self, path: str, params: Optional[dict] = None):
        client = self._sync_http_client()
        resp = client.get(f"{self.base_url}{path}", headers=self._headers(), params=params)
        resp.raise_for_status()
        return resp.json()

    async def post(self, path: str, data: dict):
        client = await self._async_http_client()
        resp = await client.post(f"{self.base_url}{path}", headers=self._headers(), json=data)
        resp.raise_for_status()
        return resp.json()

    def sync_post(self, path: str, data: dict):
        client = self._sync_http_client()
        resp = client.post(f"{self.base_url}{path}", headers=self._headers(), json=data)
        resp.raise_for_status()
        return resp.json()

    async def patch(self, path: str, data: dict):
        client = await self._async_http_client()
        resp = await client.patch(f"{self.base_url}{path}", headers=self._headers(), json=data)
        resp.raise_for_status()
        return resp.json()

    def sync_patch(self, path: str, data: dict):
        client = self._sync_http_client()
        resp = client.patch(f"{self.base_url}{path}", headers=self._headers(), json=data)
        resp.raise_for_status()
        return resp.json()

    async def delete(self, path: str):
        client = await self._async_http_client()
        resp = await client.delete(f"{self.base_url}{path}", headers=self._headers())
        resp.raise_for_status()
        return resp.json()

    def sync_delete(self, path: str):
        client = self._sync_http_client()
        resp = client.delete(f"{self.base_url}{path}", headers=self._headers())
        resp.raise_for_status()
        return resp.json()

    async def login(self, email: str, password: str):
        client = await self._async_http_client()
        resp = await client.post(f"{self.base_url}/api/auth/token", json={
            "email": email,
            "password": password,
        })
        resp.raise_for_status()
        data = resp.json()
        self.token = data.get("token") or data.get("access_token")
        return data

    def sync_login(self, email: str, password: str):
        client = self._sync_http_client()
        resp = client.post(f"{self.base_url}/api/auth/token", json={
            "email": email,
            "password": password,
        })
        resp.raise_for_status()
        data = resp.json()
        self.token = data.get("token") or data.get("access_token")
        return data

    async def get_session(self):
        return await self.get("/api/auth/session")

    # --- Accounts ---
    async def get_accounts(self, search: Optional[str] = None, limit: int = 50):
        params = {"q": search, "limit": limit} if search else {"limit": limit}
        return await self.get("/api/accounts", params=params)

    def sync_get_accounts(self, search: Optional[str] = None, limit: int = 50):
        params = {"q": search, "limit": limit} if search else {"limit": limit}
        return self.sync_get("/api/accounts", params=params)

    async def get_account(self, id: str):
        return await self.get(f"/api/accounts/{id}")

    def sync_get_account(self, id: str):
        return self.sync_get(f"/api/accounts/{id}")

    async def create_account(self, data: dict):
        return await self.post("/api/accounts", data=data)

    def sync_create_account(self, data: dict):
        return self.sync_post("/api/accounts", data=data)

    async def update_account(self, id: str, data: dict):
        return await self.patch(f"/api/accounts/{id}", data=data)

    def sync_update_account(self, id: str, data: dict):
        return self.sync_patch(f"/api/accounts/{id}", data=data)

    async def delete_account(self, id: str):
        return await self.delete(f"/api/accounts/{id}")

    def sync_delete_account(self, id: str):
        return self.sync_delete(f"/api/accounts/{id}")

    # --- Contacts ---
    async def get_contacts_by_account(self, account_id: str):
        return await self.get(f"/api/accounts/{account_id}/contacts")

    def sync_get_contacts_by_account(self, account_id: str):
        return self.sync_get(f"/api/accounts/{account_id}/contacts")

    async def create_contact(self, data: dict):
        return await self.post("/api/contacts", data=data)

    def sync_create_contact(self, data: dict):
        return self.sync_post("/api/contacts", data=data)

    async def update_contact(self, id: str, data: dict):
        return await self.patch(f"/api/contacts/{id}", data=data)

    def sync_update_contact(self, id: str, data: dict):
        return self.sync_patch(f"/api/contacts/{id}", data=data)

    async def delete_contact(self, id: str):
        return await self.delete(f"/api/contacts/{id}")

    def sync_delete_contact(self, id: str):
        return self.sync_delete(f"/api/contacts/{id}")

    # --- All Contacts (list/search) ---
    async def get_contacts(self, search: Optional[str] = None, limit: int = 100):
        params = {"q": search, "limit": limit} if search else {"limit": limit}
        return await self.get("/api/contacts", params=params)

    def sync_get_contacts(self, search: Optional[str] = None, limit: int = 100):
        params = {"q": search, "limit": limit} if search else {"limit": limit}
        return self.sync_get("/api/contacts", params=params)

    # --- Opportunities ---
    async def get_opportunities(self, stage: Optional[str] = None):
        params = {"stage": stage} if stage else None
        return await self.get("/api/opportunities", params=params)

    def sync_get_opportunities(self, stage: Optional[str] = None):
        params = {"stage": stage} if stage else None
        return self.sync_get("/api/opportunities", params=params)

    async def get_opportunity(self, id: str):
        return await self.get(f"/api/opportunities/{id}")

    def sync_get_opportunity(self, id: str):
        return self.sync_get(f"/api/opportunities/{id}")

    async def create_opportunity(self, data: dict):
        return await self.post("/api/opportunities", data=data)

    def sync_create_opportunity(self, data: dict):
        return self.sync_post("/api/opportunities", data=data)

    async def update_opportunity(self, id: str, data: dict):
        return await self.patch(f"/api/opportunities/{id}", data=data)

    def sync_update_opportunity(self, id: str, data: dict):
        return self.sync_patch(f"/api/opportunities/{id}", data=data)

    async def transition_stage(self, id: str, new_stage: str):
        return await self.patch(f"/api/opportunities/{id}/stage", {"stage": new_stage})

    def sync_transition_stage(self, id: str, new_stage: str):
        return self.sync_patch(f"/api/opportunities/{id}/stage", {"stage": new_stage})

    # --- Activities ---
    async def get_activities(self, opportunity_id: str):
        return await self.get(f"/api/opportunities/{opportunity_id}/activities")

    def sync_get_activities(self, opportunity_id: str):
        return self.sync_get(f"/api/opportunities/{opportunity_id}/activities")

    async def create_activity(self, data: dict):
        return await self.post("/api/activities", data=data)

    def sync_create_activity(self, data: dict):
        return self.sync_post("/api/activities", data=data)

    async def update_activity(self, id: str, data: dict):
        return await self.patch(f"/api/activities/{id}", data=data)

    def sync_update_activity(self, id: str, data: dict):
        return self.sync_patch(f"/api/activities/{id}", data=data)

    async def delete_activity(self, id: str):
        return await self.delete(f"/api/activities/{id}")

    def sync_delete_activity(self, id: str):
        return self.sync_delete(f"/api/activities/{id}")

    # --- Dashboard ---
    async def get_dashboard_stats(self):
        return await self.get("/api/dashboard/stats")

    def sync_get_dashboard_stats(self):
        return self.sync_get("/api/dashboard/stats")


api = ApiClient()