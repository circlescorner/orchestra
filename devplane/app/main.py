"""
Dev Plane - Multi-Cloud Orchestration Dashboard
Unified control panel for DigitalOcean + Hetzner with embedded desktop rooms via Guacamole
"""

import os
import asyncio
from typing import Optional, List
from datetime import datetime

import httpx
import psycopg2
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings

# Budget controller for programmatic cap enforcement
# from budget import BudgetController, BudgetExceeded, ApprovalRequired


class Settings(BaseSettings):
    # DigitalOcean
    digitalocean_api_token: str
    digitalocean_vpc_uuid: str = "c74d0317-09fa-4a59-b641-8ecdb7c7f44f"  # sandbox-vpc in ATL1
    digitalocean_region: str = "atl1"  # Default to ATL1
    
    # Hetzner
    hetzner_api_token: str = ""
    hetzner_region: str = "nbg1"
    
    # Guacamole
    guacamole_url: str = "http://guacamole:8080/guacamole"
    guacamole_db_host: str = "postgres"
    guacamole_db_name: str = "guacamole_db"
    guacamole_db_user: str = "guacamole_user"
    guacamole_db_password: str
    
    # VNC
    vnc_password: str = "devplane"
    
    # Reserved IP
    reserved_ip: str = "YOUR.SERVER.IP.HERE"
    
    # OpenRouter API (for AI spending tracking)
    openrouter_api_key: str = ""
    
    class Config:
        env_file = ".env"


class PathPrefixMiddleware:
    """Strip a fixed URL prefix (e.g., /devplane) before routing."""

    def __init__(self, app, prefix: str):
        self.app = app
        self.prefix = prefix.rstrip("/")

    async def __call__(self, scope, receive, send):
        if scope["type"] in ("http", "websocket"):
            path = scope.get("path", "")
            if self.prefix and (path == self.prefix or path.startswith(self.prefix + "/")):
                new_scope = dict(scope)
                new_scope["root_path"] = scope.get("root_path", "") + self.prefix
                new_scope["path"] = path[len(self.prefix):] or "/"
                return await self.app(new_scope, receive, send)
        return await self.app(scope, receive, send)


# Compatibility env names for older configs
if not os.environ.get("DIGITALOCEAN_API_TOKEN") and os.environ.get("DO_API_TOKEN"):
    os.environ["DIGITALOCEAN_API_TOKEN"] = os.environ["DO_API_TOKEN"]
if not os.environ.get("RESERVED_IP") and os.environ.get("SERVER_IP"):
    os.environ["RESERVED_IP"] = os.environ["SERVER_IP"]
if not os.environ.get("GUACAMOLE_DB_PASSWORD") and os.environ.get("POSTGRES_PASSWORD"):
    os.environ["GUACAMOLE_DB_PASSWORD"] = os.environ["POSTGRES_PASSWORD"]


class DropletManager:
    """Manages droplets via cloud provider APIs"""
    
    def __init__(self, provider: str, api_token: str, region: str, vpc_uuid: str = "", vnc_password: str = "devplane"):
        self.provider = provider  # 'digitalocean' or 'hetzner'
        self.api_token = api_token
        self.region = region
        self.vpc_uuid = vpc_uuid
        self.vnc_password = vnc_password
        
        if provider == "digitalocean":
            self.base_url = "https://api.digitalocean.com/v2"
        elif provider == "hetzner":
            self.base_url = "https://api.hetzner.cloud/v1"
        else:
            raise ValueError(f"Unknown provider: {provider}")
    
    def _headers(self) -> dict:
        if self.provider == "digitalocean":
            return {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json",
            }
        elif self.provider == "hetzner":
            return {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json",
            }
    
    async def list_droplets(self) -> List[dict]:
        """List all droplets"""
        async with httpx.AsyncClient() as client:
            if self.provider == "digitalocean":
                response = await client.get(
                    f"{self.base_url}/droplets",
                    headers=self._headers()
                )
                response.raise_for_status()
                droplets = response.json().get("droplets", [])
                # Normalize: extract public IPv4 into top-level 'ip' key
                for d in droplets:
                    networks = d.get("networks", {}).get("v4", [])
                    public_ip = None
                    for net in networks:
                        if net.get("type") == "public":
                            public_ip = net.get("ip_address")
                            break
                    if not public_ip and networks:
                        public_ip = networks[0].get("ip_address")
                    d["ip"] = public_ip
                return droplets
            elif self.provider == "hetzner":
                response = await client.get(
                    f"{self.base_url}/servers",
                    headers=self._headers()
                )
                response.raise_for_status()
                servers = response.json().get("servers", [])
                # Normalize Hetzner response to match DO format
                return [
                    {
                        "id": s["id"],
                        "name": s["name"],
                        "status": s["status"],
                        "region": s["datacenter"]["location"]["name"],
                        "size": s["server_type"]["name"],
                        "ip_address": s["public_net"]["ipv4"]["ip"],
                        "created_at": s["created"],
                        "provider": "hetzner",
                    }
                    for s in servers
                ]
    
    async def list_sizes(self) -> List[dict]:
        """List available droplet sizes"""
        async with httpx.AsyncClient() as client:
            if self.provider == "digitalocean":
                response = await client.get(
                    f"{self.base_url}/sizes",
                    headers=self._headers()
                )
                response.raise_for_status()
                sizes = response.json().get("sizes", [])
                return [
                    {
                        "slug": s["slug"],
                        "name": s["slug"].upper(),
                        "vcpus": s["vcpus"],
                        "memory": s["memory"],
                        "disk": s["disk"],
                        "price_hourly": float(s["price_hourly"]),
                        "price_monthly": float(s["price_monthly"]),
                        "regions": s.get("regions", []),
                    }
                    for s in sizes
                    if s.get("available", False)
                ]
            elif self.provider == "hetzner":
                response = await client.get(
                    f"{self.base_url}/server_types",
                    headers=self._headers()
                )
                response.raise_for_status()
                types = response.json().get("server_types", [])
                return [
                    {
                        "slug": t["name"],
                        "name": t["description"],
                        "vcpus": t["cores"],
                        "memory": t["memory"],
                        "disk": t["disk"],
                        "price_hourly": float(t["prices"][0]["price_hourly"]["gross"]) if t.get("prices") else 0,
                        "price_monthly": float(t["prices"][0]["price_monthly"]["gross"]) if t.get("prices") else 0,
                        "regions": [],
                    }
                    for t in types
                ]
        return []
    
    async def create_room_droplet(self, room_number: int, size: str = "s-2vcpu-2gb", project_id: int = None) -> dict:
        """Create a desktop room droplet.
        
        The VNC password is injected into the user_data as a secrets block
        that cloud-init fetches from metadata at boot time.
        """
        # Get cloud-init template (no secrets embedded)
        cloud_init = self._get_room_cloud_init(room_number)
        
        # Prepend secrets block to user_data
        # The cloud-init will fetch this from metadata and extract the VNC password
        secrets_block = f"""__ROOM_SECRETS_START__
VNC_PASSWORD={self.vnc_password}
__ROOM_SECRETS_END__

"""
        user_data = secrets_block + cloud_init
        
        async with httpx.AsyncClient() as client:
            if self.provider == "digitalocean":
                payload = {
                    "name": f"room{room_number}",
                    "region": self.region,
                    "size": size,
                    "image": "ubuntu-22-04-x64",
                    "tags": [f"devplane-room", f"room{room_number}"],
                    "user_data": user_data,  # Contains secrets block + cloud-init
                    "monitoring": True,
                }
                
                # Add project tag if specified
                if project_id:
                    payload["tags"].append(f"project-{project_id}")
                
                # Add VPC if configured
                if self.vpc_uuid:
                    payload["vpc_uuid"] = self.vpc_uuid
                
                response = await client.post(
                    f"{self.base_url}/droplets",
                    headers=self._headers(),
                    json=payload
                )
                response.raise_for_status()
                return response.json().get("droplet", {})
            
            elif self.provider == "hetzner":
                labels = {
                    "type": "devplane-room",
                    "room": f"room{room_number}"
                }
                if project_id:
                    labels["project"] = str(project_id)
                
                payload = {
                    "name": f"room{room_number}",
                    "server_type": size,
                    "location": self.region,
                    "image": "ubuntu-22.04",
                    "labels": labels,
                    "user_data": user_data,  # Contains secrets block + cloud-init
                }
                
                response = await client.post(
                    f"{self.base_url}/servers",
                    headers=self._headers(),
                    json=payload
                )
                response.raise_for_status()
                return response.json().get("server", {})
    
    async def delete_droplet(self, droplet_id: int) -> bool:
        """Delete a droplet"""
        async with httpx.AsyncClient() as client:
            if self.provider == "digitalocean":
                endpoint = f"{self.base_url}/droplets/{droplet_id}"
            elif self.provider == "hetzner":
                endpoint = f"{self.base_url}/servers/{droplet_id}"
            
            response = await client.delete(endpoint, headers=self._headers())
            return response.status_code == 204
    
    def _get_room_cloud_init(self, room_number: int) -> str:
        """Generate cloud-init for desktop room droplet.
        
        This cloud-init fetches the VNC password from DigitalOcean metadata
        at boot time, rather than having it embedded in the code.
        """
        return f"""#cloud-config
package_update: true
packages:
  - xfce4
  - xfce4-goodies
  - tightvncserver
  - firefox
  - git
  - curl
  - docker.io

users:
  - name: room
    groups: sudo, docker
    shell: /bin/bash
    sudo: ['ALL=(ALL) NOPASSWD:ALL']

write_files:
  # Script to fetch VNC password from metadata
  - path: /opt/fetch-vnc-password.sh
    permissions: "0755"
    content: |
      #!/bin/bash
      set -e
      
      # Fetch user_data from DigitalOcean metadata
      METADATA_URL="http://169.254.169.254/metadata/v1/user_data"
      USER_DATA=$(curl -s --max-time 30 "$METADATA_URL" 2>/dev/null || echo "")
      
      if [ -z "$USER_DATA" ]; then
        echo "ERROR: No user_data in metadata"
        exit 1
      fi
      
      # Extract VNC password from secrets block
      VNC_PASSWORD=$(echo "$USER_DATA" | sed -n '/__ROOM_SECRETS_START__/,/__ROOM_SECRETS_END__/p' | grep "VNC_PASSWORD=" | cut -d= -f2)
      
      if [ -z "$VNC_PASSWORD" ]; then
        echo "ERROR: No VNC_PASSWORD found in user_data"
        exit 1
      fi
      
      # Write VNC password file
      echo "$VNC_PASSWORD" > /home/room/.vnc/passwd
      chmod 600 /home/room/.vnc/passwd
      echo "VNC password configured from metadata"

runcmd:
  # Set up VNC directory
  - su - room -c "mkdir -p ~/.vnc"
  
  # Fetch VNC password from metadata and configure VNC
  - bash /opt/fetch-vnc-password.sh
  - su - room -c "vncserver :1 -geometry 1920x1080 -depth 24"
   
  # Enable Docker
  - systemctl enable docker
  - systemctl start docker
   
  # Create workspace
  - su - room -c "mkdir -p ~/workspace"
   
  - echo "Room {room_number} ready" > /opt/ready

final_message: "Dev Plane Room {room_number} is ready!"
"""


class GuacamoleManager:
    """Manages Guacamole connections via PostgreSQL"""
    
    def __init__(self, db_host: str, db_name: str, db_user: str, db_password: str, vnc_password: str = "devplane"):
        self.db_host = db_host
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
        self.vnc_password = vnc_password
    
    def _get_connection(self):
        """Get database connection"""
        return psycopg2.connect(
            host=self.db_host,
            database=self.db_name,
            user=self.db_user,
            password=self.db_password
        )
    
    def create_vnc_connection(self, room_number: int, ip_address: str) -> int:
        """Create a VNC connection in Guacamole"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Insert connection
            cursor.execute("""
                INSERT INTO guacamole_connection (connection_name, protocol)
                VALUES (%s, 'vnc')
                RETURNING connection_id
            """, (f"Room {room_number}",))
            
            connection_id = cursor.fetchone()[0]
            
            # Insert connection parameters
            params = {
                "hostname": ip_address,
                "port": "5901",  # VNC :1
                "password": self.vnc_password,
            }
            
            for param_name, param_value in params.items():
                cursor.execute("""
                    INSERT INTO guacamole_connection_parameter 
                    (connection_id, parameter_name, parameter_value)
                    VALUES (%s, %s, %s)
                """, (connection_id, param_name, param_value))
            
            conn.commit()
            return connection_id
            
        finally:
            cursor.close()
            conn.close()
    
    def delete_connection(self, connection_id: int):
        """Delete a Guacamole connection"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "DELETE FROM guacamole_connection WHERE connection_id = %s",
                (connection_id,)
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()
    
    def list_connections(self) -> List[dict]:
        """List all Guacamole connections"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT connection_id, connection_name, protocol
                FROM guacamole_connection
                ORDER BY connection_id
            """)
            
            connections = []
            for row in cursor.fetchall():
                connections.append({
                    "id": row[0],
                    "name": row[1],
                    "protocol": row[2],
                })
            
            return connections
            
        finally:
            cursor.close()
            conn.close()
    
    def get_connection_by_name(self, name: str) -> Optional[dict]:
        """Get a Guacamole connection by name"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT connection_id, connection_name, protocol
                FROM guacamole_connection
                WHERE connection_name = %s
            """, (name,))
            
            row = cursor.fetchone()
            if row:
                return {
                    "id": row[0],
                    "name": row[1],
                    "protocol": row[2],
                }
            return None
            
        finally:
            cursor.close()
            conn.close()
    
    def get_connection_token(self, connection_id: int) -> str:
        """Generate a Guacamole connection token for iframe embedding.
        
        The token format is: base64("c/{connection_id}\x00c\x00postgresql")
        This tells Guacamole to use the PostgreSQL connection with the given ID.
        """
        import base64
        token_data = f"c/{connection_id}\x00c\x00postgresql"
        return base64.b64encode(token_data.encode()).decode()


class KasmManager:
    """Manages Kasm Workspaces sessions via Kasm API"""
    
    def __init__(self, kasm_url: str = "", kasm_api_key: str = "", kasm_api_secret: str = ""):
        self.kasm_url = kasm_url or os.environ.get("KASM_URL", "")
        self.kasm_api_key = kasm_api_key or os.environ.get("KASM_API_KEY", "")
        self.kasm_api_secret = kasm_api_secret or os.environ.get("KASM_API_SECRET", "")
    
    def is_configured(self) -> bool:
        """Check if Kasm is properly configured"""
        return bool(self.kasm_url and self.kasm_api_key and self.kasm_api_secret)
    
    async def create_session(self, room_number: int, ip_address: str, vnc_password: str = "devplane") -> dict:
        """Create a Kasm session for a room desktop.
        
        This creates a Kasm session that connects to the VNC server on the room droplet.
        Returns the session URL for iframe embedding.
        """
        if not self.is_configured():
            return {"error": "Kasm not configured"}
        
        import hashlib
        import time
        
        # Kasm API authentication
        timestamp = int(time.time())
        sign_string = f"{self.kasm_api_key}{timestamp}{self.kasm_api_secret}"
        signature = hashlib.sha256(sign_string.encode()).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-API-KEY": self.kasm_api_key,
            "X-API-TIMESTAMP": str(timestamp),
            "X-API-SIGNATURE": signature,
        }
        
        # Create session payload
        # Using Kasm's VNC session type to connect to the room's VNC server
        payload = {
            "name": f"Room {room_number}",
            "type": "vnc",
            "config": {
                "hostname": ip_address,
                "port": 5901,
                "password": vnc_password,
            },
            "user": {
                "username": f"room{room_number}",
            },
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.kasm_url}/api/public/session",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()
                
                return {
                    "session_id": data.get("session_id"),
                    "session_url": f"{self.kasm_url}/#/client/{data.get('session_id')}",
                    "status": "created",
                }
            except httpx.HTTPStatusError as e:
                return {"error": f"Kasm API error: {e.response.status_code}", "detail": e.response.text}
            except Exception as e:
                return {"error": str(e)}
    
    async def list_sessions(self) -> List[dict]:
        """List all Kasm sessions"""
        if not self.is_configured():
            return []
        
        import hashlib
        import time
        
        timestamp = int(time.time())
        sign_string = f"{self.kasm_api_key}{timestamp}{self.kasm_api_secret}"
        signature = hashlib.sha256(sign_string.encode()).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-API-KEY": self.kasm_api_key,
            "X-API-TIMESTAMP": str(timestamp),
            "X-API-SIGNATURE": signature,
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.kasm_url}/api/public/sessions",
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json().get("sessions", [])
            except Exception as e:
                print(f"Error listing Kasm sessions: {e}")
                return []
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete a Kasm session"""
        if not self.is_configured():
            return False
        
        import hashlib
        import time
        
        timestamp = int(time.time())
        sign_string = f"{self.kasm_api_key}{timestamp}{self.kasm_api_secret}"
        signature = hashlib.sha256(sign_string.encode()).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-API-KEY": self.kasm_api_key,
            "X-API-TIMESTAMP": str(timestamp),
            "X-API-SIGNATURE": signature,
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.delete(
                    f"{self.kasm_url}/api/public/session/{session_id}",
                    headers=headers,
                    timeout=30.0
                )
                return response.status_code == 200
            except Exception as e:
                print(f"Error deleting Kasm session: {e}")
                return False


# Initialize FastAPI app
app = FastAPI(title="Dev Plane", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prefix = os.environ.get("DEVPLANE_PREFIX", "/devplane").rstrip("/")
if prefix and prefix != "/":
    app.add_middleware(PathPrefixMiddleware, prefix=prefix)
settings = Settings()

# Initialize managers
do_manager = DropletManager(
    "digitalocean", 
    settings.digitalocean_api_token, 
    settings.digitalocean_region,
    settings.digitalocean_vpc_uuid,
    settings.vnc_password
)
hetzner_manager = None
if settings.hetzner_api_token:
    hetzner_manager = DropletManager("hetzner", settings.hetzner_api_token, settings.hetzner_region)

guac_manager = GuacamoleManager(
    settings.guacamole_db_host,
    settings.guacamole_db_name,
    settings.guacamole_db_user,
    settings.guacamole_db_password,
    settings.vnc_password
)

# Initialize Kasm manager (optional - for Kasm Workspaces integration)
kasm_manager = KasmManager()

# Initialize budget controller with same database
# def get_budget_db_connection():
#     """Get database connection for budget controller"""
#     return psycopg2.connect(
#         host=settings.guacamole_db_host,
#         database=settings.guacamole_db_name,
#         user=settings.guacamole_db_user,
#         password=settings.guacamole_db_password
#     )

# budget_controller = BudgetController(get_budget_db_connection)

# Templates
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard - the ONE PAGE to view everything"""
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "reserved_ip": settings.reserved_ip,
    })


@app.get("/api/droplets")
async def get_droplets():
    """Get all droplets from all clouds"""
    droplets = []
    errors = []
    
    # DigitalOcean droplets
    try:
        do_droplets = await do_manager.list_droplets()
        for d in do_droplets:
            # Get the first public IPv4 address
            networks = d.get("networks", {}).get("v4", [])
            public_ip = None
            for net in networks:
                if net.get("type") == "public":
                    public_ip = net.get("ip_address")
                    break
            if not public_ip and networks:
                public_ip = networks[0].get("ip_address")
            
            droplets.append({
                "id": d.get("id"),
                "name": d.get("name"),
                "status": d.get("status"),
                "ip": public_ip,
                "provider": "digitalocean",
                "region": d.get("region", {}).get("slug"),
                "size": d.get("size", {}).get("slug"),
                "created_at": d.get("created_at"),
            })
    except httpx.HTTPStatusError as e:
        error_msg = f"DO API error: {e.response.status_code}"
        if e.response.status_code == 401:
            error_msg = "DigitalOcean API token is invalid or expired"
        elif e.response.status_code == 429:
            error_msg = "DigitalOcean API rate limit exceeded"
        errors.append(error_msg)
        print(f"Error fetching DO droplets: {error_msg}")
    except httpx.RequestError as e:
        errors.append(f"DO API connection error: {str(e)}")
        print(f"Error fetching DO droplets: {e}")
    except Exception as e:
        errors.append(f"DO API error: {str(e)}")
        print(f"Error fetching DO droplets: {e}")
    
    # Hetzner servers
    if hetzner_manager:
        try:
            hetzner_droplets = await hetzner_manager.list_droplets()
            droplets.extend(hetzner_droplets)
        except httpx.HTTPStatusError as e:
            error_msg = f"Hetzner API error: {e.response.status_code}"
            if e.response.status_code == 401:
                error_msg = "Hetzner API token is invalid or expired"
            elif e.response.status_code == 429:
                error_msg = "Hetzner API rate limit exceeded"
            errors.append(error_msg)
            print(f"Error fetching Hetzner servers: {error_msg}")
        except httpx.RequestError as e:
            errors.append(f"Hetzner API connection error: {str(e)}")
            print(f"Error fetching Hetzner servers: {e}")
        except Exception as e:
            errors.append(f"Hetzner API error: {str(e)}")
            print(f"Error fetching Hetzner servers: {e}")
    
    return {"droplets": droplets, "errors": errors}


@app.get("/api/sizes/{provider}")
async def get_sizes(provider: str):
    """Get available droplet sizes for a provider"""
    manager = do_manager if provider == "digitalocean" else hetzner_manager
    
    if not manager:
        raise HTTPException(400, f"Provider {provider} not configured")
    
    try:
        sizes = await manager.list_sizes()
        return {"sizes": sizes}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/api/rooms/create")
async def create_room(
    provider: str = "digitalocean", 
    room_number: int = 1, 
    size: str = "s-2vcpu-2gb",
    project_id: int = None
):
    """Create a new desktop room"""
    manager = do_manager if provider == "digitalocean" else hetzner_manager
    
    if not manager:
        raise HTTPException(400, f"Provider {provider} not configured")
    
    try:
        # Budget checking disabled for debugging
        # try:
        #     budget_controller.check_and_record(
        #         0.01, 
        #         f"room-{room_number}-create", 
        #         "droplet_create",
        #         project_id=project_id,
        #         resource_id=f"room-{room_number}"
        #     )
        # except BudgetExceeded as e:
        #     raise HTTPException(402, f"Budget exceeded: {e}")
        # except ApprovalRequired as e:
        #     raise HTTPException(403, f"Approval required: {e}")
        
        # Create droplet
        droplet = await manager.create_room_droplet(room_number, size, project_id)
        droplet_id = droplet.get("id")
        
        # Wait for IP assignment (poll for up to 2 minutes)
        ip_address = None
        for _ in range(12):  # 12 * 10s = 2 minutes
            await asyncio.sleep(10)
            droplets = await manager.list_droplets()
            room_droplet = next((d for d in droplets if d.get("id") == droplet_id), None)
            if room_droplet:
                # list_droplets() now normalizes IP into 'ip' key for both DO and Hetzner
                ip_address = room_droplet.get("ip")
                if ip_address:
                    print(f"[create_room] Room {room_number} got IP: {ip_address}")
                    break
        
        if not ip_address:
            # Droplet created but no IP yet - return partial success
            return {
                "status": "creating",
                "droplet_id": droplet_id,
                "connection_id": None,
                "ip_address": None,
                "room_number": room_number,
                "provider": provider,
                "message": "Droplet created, waiting for IP. Refresh in 60 seconds.",
            }
        
        # Create Guacamole connection
        connection_id = guac_manager.create_vnc_connection(room_number, ip_address)
        
        return {
            "status": "created",
            "droplet_id": droplet_id,
            "connection_id": connection_id,
            "ip_address": ip_address,
            "room_number": room_number,
            "provider": provider,
            "size": size,
            "project_id": project_id,
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))


@app.delete("/api/rooms/{room_id}")
async def delete_room(room_id: int, provider: str = "digitalocean"):
    """Delete a desktop room"""
    manager = do_manager if provider == "digitalocean" else hetzner_manager
    
    if not manager:
        raise HTTPException(400, f"Provider {provider} not configured")
    
    try:
        # Delete droplet
        await manager.delete_droplet(room_id)
        
        # Note: Guacamole connection cleanup would need room<->connection mapping
        # For now, connections can be deleted manually via Guacamole UI
        
        return {"status": "deleted", "droplet_id": room_id}
        
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/api/guacamole/connections")
async def get_guacamole_connections():
    """List all Guacamole connections"""
    try:
        connections = guac_manager.list_connections()
        return {"connections": connections}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/api/guacamole/token/{room_number}")
async def get_guacamole_token(room_number: int):
    """Get a Guacamole connection token for iframe embedding.
    
    Returns the connection ID and a token that can be used to embed
    the desktop in an iframe. The token format is base64 encoded
    connection identifier for Guacamole's PostgreSQL auth.
    """
    try:
        # Find the connection for this room
        connection = guac_manager.get_connection_by_name(f"Room {room_number}")
        if not connection:
            raise HTTPException(404, f"No Guacamole connection found for Room {room_number}")
        
        # Generate the token
        token = guac_manager.get_connection_token(connection["id"])
        
        return {
            "connection_id": connection["id"],
            "token": token,
            "iframe_url": f"/guacamole/#/client/{token}",
            "room_number": room_number,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))


# ============================================================================
# Kasm Workspaces API Endpoints
# ============================================================================

@app.get("/api/kasm/status")
async def get_kasm_status():
    """Check if Kasm is configured and available"""
    return {
        "configured": kasm_manager.is_configured(),
        "url": kasm_manager.kasm_url if kasm_manager.is_configured() else None,
    }


@app.get("/api/kasm/sessions")
async def get_kasm_sessions():
    """List all Kasm sessions"""
    if not kasm_manager.is_configured():
        return {"sessions": [], "error": "Kasm not configured"}
    
    try:
        sessions = await kasm_manager.list_sessions()
        return {"sessions": sessions}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/api/kasm/sessions/create")
async def create_kasm_session(room_number: int, ip_address: str = None):
    """Create a Kasm session for a room.
    
    If ip_address is not provided, it will be looked up from existing droplets.
    """
    if not kasm_manager.is_configured():
        raise HTTPException(400, "Kasm not configured. Set KASM_URL, KASM_API_KEY, KASM_API_SECRET env vars.")
    
    # If no IP provided, look it up from droplets
    if not ip_address:
        droplets = await do_manager.list_droplets()
        room = next((d for d in droplets if d.get("name") == f"room{room_number}"), None)
        if not room:
            raise HTTPException(404, f"Room {room_number} not found")
        ip_address = room.get("ip")
        if not ip_address:
            raise HTTPException(400, f"Room {room_number} has no IP address yet")
    
    try:
        result = await kasm_manager.create_session(room_number, ip_address, settings.vnc_password)
        if "error" in result:
            raise HTTPException(500, result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))


@app.delete("/api/kasm/sessions/{session_id}")
async def delete_kasm_session(session_id: str):
    """Delete a Kasm session"""
    if not kasm_manager.is_configured():
        raise HTTPException(400, "Kasm not configured")
    
    try:
        success = await kasm_manager.delete_session(session_id)
        if success:
            return {"status": "deleted", "session_id": session_id}
        else:
            raise HTTPException(500, "Failed to delete session")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))


# ============================================================================
# Budget Controller API Endpoints (STUB - Budget Feature Disabled)
# ============================================================================

@app.get("/api/budget/status")
async def get_budget_status():
    """Get current budget status - stub implementation"""
    return {
        "hourly_spend": 0,
        "daily_spend": 0,
        "weekly_spend": 0,
        "monthly_spend": 0,
        "hourly_remaining": 0.50,
        "daily_remaining": 5.00,
        "weekly_remaining": 25.00,
        "monthly_remaining": 100.00,
        "hourly_ok": True,
        "daily_ok": True,
        "weekly_ok": True,
        "monthly_ok": True,
    }

@app.get("/api/budget/recent")
async def get_budget_recent(limit: int = 20, project_id: int = None):
    """Get recent spend records - stub implementation"""
    return []

@app.get("/api/budget/by-category")
async def get_budget_by_category(days: int = 30, project_id: int = None):
    """Get spend totals grouped by category - stub implementation"""
    return {}

@app.get("/api/budget/by-source")
async def get_budget_by_source(days: int = 30):
    """Get spend totals grouped by source - stub implementation"""
    return {}

@app.post("/api/budget/check")
async def check_budget_action(estimated_cost: float, project_id: int = None):
    """Check if an action is allowed under budget constraints - stub implementation"""
    return {"allowed": True, "reason": "Budget feature disabled"}

@app.post("/api/budget/record")
async def record_budget_spend(
    amount: float, 
    category: str, 
    description: str = None,
    project_id: int = None,
    resource_id: str = None,
    source: str = "internal"
):
    """Record a spend - stub implementation"""
    return {"status": "recorded", "id": None}

@app.post("/api/budget/projects")
async def create_project(
    name: str,
    description: str = None,
    hourly_budget: float = None,
    daily_budget: float = None,
    weekly_budget: float = None,
    monthly_budget: float = None
):
    """Create a new project with optional budgets - stub implementation"""
    return {"status": "disabled", "message": "Budget feature is disabled"}

@app.get("/api/budget/projects")
async def list_projects(active_only: bool = True):
    """List all projects - stub implementation"""
    return []

@app.get("/api/budget/projects/{project_id}")
async def get_project(project_id: int):
    """Get a specific project - stub implementation"""
    raise HTTPException(404, "Budget feature is disabled")

@app.get("/api/budget/projects/{project_id}/status")
async def get_project_budget_status(project_id: int):
    """Get budget status for a specific project - stub implementation"""
    raise HTTPException(404, "Budget feature is disabled")

@app.put("/api/budget/projects/{project_id}")
async def update_project(
    project_id: int,
    name: str = None,
    description: str = None,
    hourly_budget: float = None,
    daily_budget: float = None,
    weekly_budget: float = None,
    monthly_budget: float = None,
    is_active: bool = None
):
    """Update a project's settings - stub implementation"""
    return {"status": "disabled", "message": "Budget feature is disabled"}


# ============================================================================
# OpenRouter Integration
# ============================================================================
#     """Get current budget status (hourly, daily, weekly, monthly spend and remaining)"""
#     try:
#         status = budget_controller.get_status()
#         return {
#             "hourly_spend": status.hourly_spend,
#             "daily_spend": status.daily_spend,
#             "weekly_spend": status.weekly_spend,
#             "monthly_spend": status.monthly_spend,
#             "hourly_remaining": status.hourly_remaining,
#             "daily_remaining": status.daily_remaining,
#             "weekly_remaining": status.weekly_remaining,
#             "monthly_remaining": status.monthly_remaining,
#             "hourly_ok": status.hourly_ok,
#             "daily_ok": status.daily_ok,
#             "weekly_ok": status.weekly_ok,
#             "monthly_ok": status.monthly_ok,
#         }
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.get("/api/budget/recent")
# async def get_budget_recent(limit: int = 20, project_id: int = None):
#     """Get recent spend records"""
#     try:
#         records = budget_controller.get_recent_spend(limit, project_id)
#         return [
#             {
#                 "id": r.id,
#                 "amount": r.amount,
#                 "category": r.category,
#                 "description": r.description,
#                 "project_id": r.project_id,
#                 "resource_id": r.resource_id,
#                 "created_at": r.created_at.isoformat(),
#             }
#             for r in records
#         ]
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.get("/api/budget/by-category")
# async def get_budget_by_category(days: int = 30, project_id: int = None):
#     """Get spend totals grouped by category"""
#     try:
#         return budget_controller.get_spend_by_category(days, project_id)
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.get("/api/budget/by-source")
# async def get_budget_by_source(days: int = 30):
#     """Get spend totals grouped by source (internal, openrouter, kilocode)"""
#     try:
#         return budget_controller.get_spend_by_source(days)
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.post("/api/budget/check")
# async def check_budget_action(estimated_cost: float, project_id: int = None):
#     """Check if an action is allowed under budget constraints"""
#     try:
#         allowed, reason = budget_controller.check_action(estimated_cost, project_id)
#         return {"allowed": allowed, "reason": reason}
#     except ApprovalRequired as e:
#         return JSONResponse(
#             status_code=402,  # Payment Required
#             content={
#                 "allowed": False,
#                 "reason": str(e),
#                 "requires_approval": True,
#                 "estimated_cost": e.estimated_cost,
#                 "threshold": e.threshold,
#             }
#         )
#     except BudgetExceeded as e:
#         return JSONResponse(
#             status_code=429,  # Too Many Requests
#             content={
#                 "allowed": False,
#                 "reason": str(e),
#                 "cap_type": e.cap_type,
#                 "current": e.current,
#                 "cap": e.cap,
#             }
#         )


# @app.post("/api/budget/record")
# async def record_budget_spend(
#     amount: float, 
#     category: str, 
#     description: str = None,
#     project_id: int = None,
#     resource_id: str = None,
#     source: str = "internal"
# ):
#     """Record a spend after a successful action"""
#     try:
#         record_id = budget_controller.record_spend(amount, category, description, project_id, resource_id, source)
#         return {"status": "recorded", "id": record_id}
#     except Exception as e:
#         raise HTTPException(500, str(e))


# ============================================================================
# Budget Controller API Endpoints (DISABLED)
# ============================================================================

# @app.post("/api/budget/projects")
# async def create_project(
#     name: str,
#     description: str = None,
#     hourly_budget: float = None,
#     daily_budget: float = None,
#     weekly_budget: float = None,
#     monthly_budget: float = None
# ):
#     """Create a new project with optional budgets"""
#     try:
#         project_id = budget_controller.create_project(
#             name, description, hourly_budget, daily_budget, weekly_budget, monthly_budget
#         )
#         return {"status": "created", "id": project_id}
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.get("/api/budget/projects")
# async def list_projects(active_only: bool = True):
#     """List all projects"""
#     try:
#         projects = budget_controller.list_projects(active_only)
#         return [
#             {
#                 "id": p.id,
#                 "name": p.name,
#                 "description": p.description,
#                 "hourly_budget": p.hourly_budget,
#                 "daily_budget": p.daily_budget,
#                 "weekly_budget": p.weekly_budget,
#                 "monthly_budget": p.monthly_budget,
#                 "is_active": p.is_active,
#                 "created_at": p.created_at.isoformat(),
#             }
#             for p in projects
#         ]
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.get("/api/budget/projects/{project_id}")
# async def get_project(project_id: int):
#     """Get a specific project"""
#     try:
#         project = budget_controller.get_project(project_id)
#         if not project:
#             raise HTTPException(404, "Project not found")
#         return {
#             "id": project.id,
#             "name": project.name,
#             "description": project.description,
#             "hourly_budget": project.hourly_budget,
#             "daily_budget": project.daily_budget,
#             "weekly_budget": project.weekly_budget,
#             "monthly_budget": project.monthly_budget,
#             "is_active": project.is_active,
#             "created_at": project.created_at.isoformat(),
#         }
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.get("/api/budget/projects/{project_id}/status")
# async def get_project_budget_status(project_id: int):
#     """Get budget status for a specific project"""
#     try:
#         status = budget_controller.get_project_budget_status(project_id)
#         if not status:
#             raise HTTPException(404, "Project not found")
#         return {
#             "project_id": status.project_id,
#             "project_name": status.project_name,
#             "hourly_spend": status.hourly_spend,
#             "daily_spend": status.daily_spend,
#             "weekly_spend": status.weekly_spend,
#             "monthly_spend": status.monthly_spend,
#             "hourly_budget": status.hourly_budget,
#             "daily_budget": status.daily_budget,
#             "weekly_budget": status.weekly_budget,
#             "monthly_budget": status.monthly_budget,
#         }
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(500, str(e))


# @app.put("/api/budget/projects/{project_id}")
# async def update_project(
#     project_id: int,
#     name: str = None,
#     description: str = None,
#     hourly_budget: float = None,
#     daily_budget: float = None,
#     weekly_budget: float = None,
#     monthly_budget: float = None,
#     is_active: bool = None
# ):
#     """Update a project's settings"""
#     try:
#         success = budget_controller.update_project(
#             project_id, name, description, hourly_budget, daily_budget, weekly_budget, monthly_budget, is_active
#         )
#         if not success:
#             raise HTTPException(404, "Project not found or no changes made")
#         return {"status": "updated"}
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(500, str(e))


# ============================================================================
# OpenRouter Integration
# ============================================================================

@app.get("/api/openrouter/usage")
async def get_openrouter_usage():
    """Get OpenRouter API usage and costs"""
    if not settings.openrouter_api_key:
        return {"error": "OpenRouter API key not configured"}
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://openrouter.ai/api/v1/auth/key",
                headers={
                    "Authorization": f"Bearer {settings.openrouter_api_key}",
                }
            )
            response.raise_for_status()
            data = response.json()
            return {
                "usage": data.get("data", {}).get("usage", 0),
                "limit": data.get("data", {}).get("limit", None),
                "is_free_tier": data.get("data", {}).get("is_free_tier", True),
            }
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/openrouter/sync-spend")
async def sync_openrouter_spend(days: int = 1):
    """Sync OpenRouter spending to budget tracker"""
    if not settings.openrouter_api_key:
        return {"error": "OpenRouter API key not configured"}
    
    try:
        # OpenRouter doesn't have a direct spend API, so we'll track via generation logs
        # For now, return a placeholder - in production, you'd parse OpenRouter logs
        return {
            "status": "synced",
            "message": "OpenRouter spend sync requires log parsing - implement based on your needs"
        }
    except Exception as e:
        raise HTTPException(500, str(e))


# ============================================================================
# Health Check
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
