"""
api_client.py
FULL Production Pterodactyl Application + Client API
Updated for Pterodactyl Panel 2.0 (nests → tags, top-level eggs)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import aiohttp

from config import PTERODACTYL_URL, PTERODACTYL_API_KEY


# ═══════════════════════════════════════════════════════════════
# ERROR
# ═══════════════════════════════════════════════════════════════

class PterodactylError(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message
        super().__init__(f"[HTTP {status}] {message}")


# ═══════════════════════════════════════════════════════════════
# APPLICATION API CLIENT
# ═══════════════════════════════════════════════════════════════

class PterodactylClient:
    """Application API client (ptla_ keys). Used for admin operations."""

    def __init__(self):
        self._base = f"{PTERODACTYL_URL}/api/application"
        self._session: Optional[aiohttp.ClientSession] = None
        self._is_v2: Optional[bool] = None  # cached panel version detection

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {PTERODACTYL_API_KEY}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers=self._headers(),
                timeout=aiohttp.ClientTimeout(total=30),
            )
        return self._session

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()

    async def _request(
        self,
        method: str,
        endpoint: str,
        payload: Optional[Dict] = None,
        params: Optional[Dict] = None,
    ) -> Any:
        session = await self._get_session()
        url = f"{self._base}{endpoint}"

        async with session.request(method, url, json=payload, params=params) as resp:
            if resp.status == 204:
                return {}

            text = await resp.text()
            if not text.strip():
                return {}

            try:
                data = await resp.json(content_type=None)
            except Exception:
                raise PterodactylError(resp.status, text[:500])

            if resp.status >= 400:
                errors = data.get("errors", []) if isinstance(data, dict) else []
                if errors:
                    message = errors[0].get("detail") or errors[0].get("code") or str(errors[0])
                else:
                    message = str(data)[:500]
                raise PterodactylError(resp.status, message)

            return data

    async def _paginate(self, endpoint: str, params: Optional[Dict] = None) -> List[Dict]:
        params = dict(params or {})
        params.setdefault("per_page", 100)
        results: List[Dict] = []
        page = 1
        while True:
            params["page"] = page
            data = await self._request("GET", endpoint, params=params)
            chunk = data.get("data", []) if isinstance(data, dict) else []
            results.extend(chunk)
            meta = data.get("meta", {}).get("pagination", {}) if isinstance(data, dict) else {}
            total_pages = meta.get("total_pages", 1)
            if page >= total_pages or not chunk:
                break
            page += 1
        return results

    # ── Panel version detection (auto V1 / V2 for ALL commands) ─
    #
    # Official Panel 2.0 removed Application /nests and added /tags + /eggs.
    # We probe once per process and cache the result. Optional override:
    #   PANEL_VERSION=1   or   PANEL_VERSION=2   in .env

    async def is_panel_v2(self) -> bool:
        """True when panel is 2.x (tags/eggs API). False for 1.x (nests API)."""
        if self._is_v2 is not None:
            return self._is_v2

        import os
        forced = (os.getenv("PANEL_VERSION") or "").strip()
        if forced in ("2", "v2", "2.0", "2.x"):
            self._is_v2 = True
            return True
        if forced in ("1", "v1", "1.0", "1.x"):
            self._is_v2 = False
            return False

        tags_status = None
        nests_status = None

        # Probe /tags (exists only on 2.0)
        try:
            await self._request("GET", "/tags", params={"per_page": 1})
            tags_status = 200
        except PterodactylError as e:
            tags_status = e.status

        # Probe /nests (exists on 1.x; 404 on 2.0)
        try:
            await self._request("GET", "/nests", params={"per_page": 1})
            nests_status = 200
        except PterodactylError as e:
            nests_status = e.status

        # Decision matrix
        if tags_status == 200:
            self._is_v2 = True
        elif nests_status == 200:
            self._is_v2 = False
        elif tags_status == 404 and nests_status == 404:
            # Neither — unlikely; prefer v1 path for broader compatibility
            self._is_v2 = False
        elif tags_status in (401, 403) and nests_status == 404:
            # Tags endpoint exists (auth) but nests gone → 2.0
            self._is_v2 = True
        elif nests_status in (401, 403) and tags_status == 404:
            self._is_v2 = False
        else:
            # Default: if tags is not 404, treat as v2
            self._is_v2 = tags_status != 404

        return self._is_v2

    async def panel_version_label(self) -> str:
        return "2.0 (tags/eggs)" if await self.is_panel_v2() else "1.x (nests/eggs)"

    # ═══════════════════════════════════════════════════════════
    # NODES
    # ═══════════════════════════════════════════════════════════

    async def list_nodes(self) -> List[Dict]:
        return await self._paginate("/nodes")

    async def get_node(self, node_id: int) -> Dict:
        return await self._request("GET", f"/nodes/{node_id}")

    async def create_node(self, payload: Dict) -> Dict:
        return await self._request("POST", "/nodes", payload)

    async def update_node(self, node_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/nodes/{node_id}", payload)

    async def delete_node(self, node_id: int) -> Dict:
        return await self._request("DELETE", f"/nodes/{node_id}")

    async def list_allocations(self, node_id: int) -> List[Dict]:
        return await self._paginate(f"/nodes/{node_id}/allocations")

    async def create_allocation(self, node_id: int, payload: Dict) -> Dict:
        return await self._request("POST", f"/nodes/{node_id}/allocations", payload)

    async def delete_allocation(self, node_id: int, allocation_id: int) -> Dict:
        return await self._request("DELETE", f"/nodes/{node_id}/allocations/{allocation_id}")

    # ═══════════════════════════════════════════════════════════
    # TAGS (Panel 2.0) / NESTS (Panel 1.x)
    # ═══════════════════════════════════════════════════════════

    async def list_tags(self) -> List[Dict]:
        """Panel 2.0: list tags that group eggs."""
        return await self._paginate("/tags")

    async def get_tag(self, tag_id: int) -> Dict:
        return await self._request("GET", f"/tags/{tag_id}", params={"include": "eggs,nodes"})

    async def list_nests(self) -> List[Dict]:
        """
        Compatibility helper.
        On Panel 2.0 nests endpoints return 404 — map tags to a nest-like shape
        so existing cogs keep working.
        """
        if await self.is_panel_v2():
            tags = await self.list_tags()
            adapted = []
            for t in tags:
                a = t.get("attributes", {})
                adapted.append({
                    "object": "nest",
                    "attributes": {
                        "id": a.get("id"),
                        "uuid": a.get("uuid", str(a.get("id"))),
                        "author": a.get("author", ""),
                        "name": a.get("name", a.get("slug", "Unknown")),
                        "description": a.get("description") or f"Tag slug: {a.get('slug', '')}",
                        "created_at": a.get("created_at"),
                        "updated_at": a.get("updated_at"),
                        "slug": a.get("slug"),
                        "color": a.get("color"),
                        "legacy_nest_id": a.get("legacy_nest_id"),
                        "is_predefined": a.get("is_predefined"),
                    },
                })
            return adapted
        return await self._paginate("/nests")

    async def get_nest(self, nest_id: int) -> Dict:
        if await self.is_panel_v2():
            return await self.get_tag(nest_id)
        return await self._request("GET", f"/nests/{nest_id}")

    # ═══════════════════════════════════════════════════════════
    # EGGS
    # ═══════════════════════════════════════════════════════════

    async def list_eggs(self, nest_or_tag_id: Optional[int] = None) -> List[Dict]:
        """
        Auto-routes by panel version:
          V2 → GET /api/application/eggs  (+ filter[tag]=slug when tag id given)
          V1 → GET /api/application/nests/{id}/eggs
        """
        if await self.is_panel_v2():
            params: Dict[str, Any] = {"include": "tags"}
            if nest_or_tag_id is not None:
                try:
                    tag = await self.get_tag(nest_or_tag_id)
                    slug = (tag.get("attributes") or {}).get("slug")
                    if slug:
                        params["filter[tag]"] = slug
                except PterodactylError:
                    pass
            eggs = await self._paginate("/eggs", params=params)
            # If tag filter returned nothing, fall back to all eggs (user still picks)
            if nest_or_tag_id is not None and not eggs:
                eggs = await self._paginate("/eggs", params={"include": "tags"})
            return eggs
        if nest_or_tag_id is None:
            return await self.list_all_eggs()
        return await self._paginate(f"/nests/{nest_or_tag_id}/eggs")

    async def get_egg(self, egg_id: int, nest_id: Optional[int] = None) -> Dict:
        """
        Auto-routes by panel version:
          V2 → GET /api/application/eggs/{egg_id}
          V1 → GET /api/application/nests/{nest_id}/eggs/{egg_id}
               (falls back to /eggs/{id} if nest path fails)
        """
        if await self.is_panel_v2():
            return await self._request(
                "GET",
                f"/eggs/{egg_id}",
                params={"include": "variables,servers,config,script,tags"},
            )
        # Panel 1.x
        if nest_id is not None:
            try:
                return await self._request(
                    "GET",
                    f"/nests/{nest_id}/eggs/{egg_id}",
                    params={"include": "variables,nest,servers,config,script"},
                )
            except PterodactylError as e:
                if e.status != 404:
                    raise
        return await self._request(
            "GET",
            f"/eggs/{egg_id}",
            params={"include": "variables,nest,servers,config,script"},
        )

    async def list_all_eggs(self) -> List[Dict]:
        if await self.is_panel_v2():
            return await self._paginate("/eggs", params={"include": "tags"})
        nests = await self.list_nests()
        eggs: List[Dict] = []
        for nest in nests:
            nid = nest["attributes"]["id"]
            eggs.extend(await self.list_eggs(nid))
        return eggs

    # ═══════════════════════════════════════════════════════════
    # MOUNTS
    # ═══════════════════════════════════════════════════════════

    async def list_mounts(self) -> List[Dict]:
        return await self._paginate("/mounts")

    async def get_mount(self, mount_id: int) -> Dict:
        return await self._request("GET", f"/mounts/{mount_id}")

    async def create_mount(self, payload: Dict) -> Dict:
        return await self._request("POST", "/mounts", payload)

    async def update_mount(self, mount_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/mounts/{mount_id}", payload)

    async def delete_mount(self, mount_id: int) -> Dict:
        return await self._request("DELETE", f"/mounts/{mount_id}")

    # ═══════════════════════════════════════════════════════════
    # DATABASE HOSTS
    # ═══════════════════════════════════════════════════════════

    async def list_database_hosts(self) -> List[Dict]:
        return await self._paginate("/database-hosts")

    async def get_database_host(self, host_id: int) -> Dict:
        return await self._request("GET", f"/database-hosts/{host_id}")

    async def create_database_host(self, payload: Dict) -> Dict:
        return await self._request("POST", "/database-hosts", payload)

    async def update_database_host(self, host_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/database-hosts/{host_id}", payload)

    async def delete_database_host(self, host_id: int) -> Dict:
        return await self._request("DELETE", f"/database-hosts/{host_id}")

    # ═══════════════════════════════════════════════════════════
    # USERS
    # ═══════════════════════════════════════════════════════════

    async def list_users(self) -> List[Dict]:
        return await self._paginate("/users")

    async def get_user(self, user_id: int) -> Dict:
        return await self._request("GET", f"/users/{user_id}")

    async def create_user(self, payload: Dict) -> Dict:
        return await self._request("POST", "/users", payload)

    async def update_user(self, user_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/users/{user_id}", payload)

    async def delete_user(self, user_id: int) -> Dict:
        return await self._request("DELETE", f"/users/{user_id}")

    # ═══════════════════════════════════════════════════════════
    # SERVERS
    # ═══════════════════════════════════════════════════════════

    async def list_servers(self) -> List[Dict]:
        return await self._paginate("/servers")

    async def get_server(self, server_id: int) -> Dict:
        return await self._request(
            "GET",
            f"/servers/{server_id}",
            params={
                "include": "allocations,user,egg,variables,location,node,databases"
            },
        )

    async def create_server(self, payload: Dict) -> Dict:
        return await self._request("POST", "/servers", payload)

    async def update_server_details(self, server_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/servers/{server_id}/details", payload)

    async def update_server_build(self, server_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/servers/{server_id}/build", payload)

    async def update_server_startup(self, server_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/servers/{server_id}/startup", payload)

    async def suspend_server(self, server_id: int) -> Dict:
        return await self._request("POST", f"/servers/{server_id}/suspend")

    async def unsuspend_server(self, server_id: int) -> Dict:
        return await self._request("POST", f"/servers/{server_id}/unsuspend")

    async def reinstall_server(self, server_id: int) -> Dict:
        return await self._request("POST", f"/servers/{server_id}/reinstall")

    async def delete_server(self, server_id: int, force: bool = False) -> Dict:
        endpoint = f"/servers/{server_id}/force" if force else f"/servers/{server_id}"
        return await self._request("DELETE", endpoint)

    async def list_server_databases(self, server_id: int) -> List[Dict]:
        return await self._paginate(f"/servers/{server_id}/databases")

    async def create_server_database(self, server_id: int, payload: Dict) -> Dict:
        return await self._request("POST", f"/servers/{server_id}/databases", payload)

    async def delete_server_database(self, server_id: int, database_id: int) -> Dict:
        return await self._request("DELETE", f"/servers/{server_id}/databases/{database_id}")

    # ═══════════════════════════════════════════════════════════
    # ROLES
    # ═══════════════════════════════════════════════════════════

    async def list_roles(self) -> List[Dict]:
        return await self._paginate("/roles")

    async def get_role(self, role_id: int) -> Dict:
        return await self._request("GET", f"/roles/{role_id}")

    async def create_role(self, payload: Dict) -> Dict:
        return await self._request("POST", "/roles", payload)

    async def update_role(self, role_id: int, payload: Dict) -> Dict:
        return await self._request("PATCH", f"/roles/{role_id}", payload)

    async def delete_role(self, role_id: int) -> Dict:
        return await self._request("DELETE", f"/roles/{role_id}")


# ═══════════════════════════════════════════════════════════════
# CLIENT API  (per-user or admin client keys — ptlc_)
# ═══════════════════════════════════════════════════════════════

class ClientAPI:
    """
    Client API wrapper. Each instance is bound to one Client API key.
    Used by /manage-your (user keys) and optionally by admin /manage.
    Never log or expose the key.
    """

    def __init__(self, api_key: str, base_url: Optional[str] = None):
        if not api_key or not api_key.strip():
            raise ValueError("Client API key is required")
        self._key = api_key.strip()
        self._base = f"{(base_url or PTERODACTYL_URL).rstrip('/')}/api/client"
        self._session: Optional[aiohttp.ClientSession] = None

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self._key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers=self._headers(),
                timeout=aiohttp.ClientTimeout(total=30),
            )
        return self._session

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    async def _request(
        self,
        method: str,
        endpoint: str,
        payload: Optional[Dict] = None,
        params: Optional[Dict] = None,
    ) -> Any:
        session = await self._get_session()
        url = f"{self._base}{endpoint}"
        async with session.request(method, url, json=payload, params=params) as resp:
            if resp.status == 204:
                return {}
            text = await resp.text()
            if not text.strip():
                return {}
            try:
                data = await resp.json(content_type=None)
            except Exception:
                raise PterodactylError(resp.status, text[:500])
            if resp.status >= 400:
                errors = data.get("errors", []) if isinstance(data, dict) else []
                if errors:
                    message = errors[0].get("detail") or errors[0].get("code") or str(errors[0])
                else:
                    message = str(data)[:500]
                raise PterodactylError(resp.status, message)
            return data

    async def _paginate(self, endpoint: str, params: Optional[Dict] = None) -> List[Dict]:
        params = dict(params or {})
        params.setdefault("per_page", 100)
        results: List[Dict] = []
        page = 1
        while True:
            params["page"] = page
            data = await self._request("GET", endpoint, params=params)
            chunk = data.get("data", []) if isinstance(data, dict) else []
            results.extend(chunk)
            meta = data.get("meta", {}).get("pagination", {}) if isinstance(data, dict) else {}
            total_pages = meta.get("total_pages", 1)
            if page >= total_pages or not chunk:
                break
            page += 1
        return results

    # ── Account ─────────────────────────────────────────────────

    async def get_account(self) -> Dict:
        """GET /api/client/account — validates the key and returns account info."""
        return await self._request("GET", "/account")

    # ── Servers ─────────────────────────────────────────────────

    async def list_servers(self) -> List[Dict]:
        """Servers the key owner can access."""
        return await self._paginate("/")

    async def get_server(self, identifier: str) -> Dict:
        """identifier = short UUID (e.g. 1a2b3c4d)."""
        return await self._request(
            "GET",
            f"/servers/{identifier}",
            params={"include": "allocations,egg"},
        )

    async def get_resources(self, identifier: str) -> Dict:
        return await self._request("GET", f"/servers/{identifier}/resources")

    async def send_power(self, identifier: str, signal: str) -> Dict:
        """signal: start | stop | restart | kill"""
        return await self._request(
            "POST",
            f"/servers/{identifier}/power",
            payload={"signal": signal},
        )

    async def validate_key(self) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """
        Returns (ok, account_attributes_or_None, error_message_or_None).
        """
        try:
            data = await self.get_account()
            attrs = data.get("attributes", data) if isinstance(data, dict) else {}
            return True, attrs, None
        except PterodactylError as e:
            return False, None, e.message
        except Exception as e:
            return False, None, str(e)
