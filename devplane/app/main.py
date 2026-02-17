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
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # DigitalOcean
    digitalocean_api_token: str
    digitalocean_vpc_uuid: str = ""
    digitalocean_region: str = "nyc1"
    
    # Hetzner
    hetzner_api_token: str = ""
    hetzner_region: str = "nbg1"
    
    # Guacamole
    guacamole_url: str = "http://guacamole:8080/guacamole"
    guacamole_db_host: str = "postgres"
    guacamole_db_name: str = "guacamole_db"
    guacamole_db_user: str = "guacamole_user"
    guacamole_db_password: str
    
    # Reserved IP
    reserved_ip: str = "129.212.241.7"
    
    class Config:
        env_file = ".env"


class DropletManager:
    """Manages droplets via cloud provider APIs"""
    
    def __init__(self, provider: str, api_token: str, region: str):
        self.provider = provider  # 'digitalocean' or 'hetzner'
        self.api_token = api_token
        self.region = region
        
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
                return response.json().get("droplets", [])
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
    
    async def create_room_droplet(self, room_number: int) -> dict:
        """Create a desktop room droplet"""
        async with httpx.AsyncClient() as client:
            if self.provider == "digitalocean":
                payload = {
                    "name": f"room{room_number}",
                    "region": self.region,
                    "size": "s-2vcpu-2gb",
                    "image": "ubuntu-22-04-x64",
                    "tags": [f"devplane-room", f"room{room_number}"],
                    "user_data": self._get_room_cloud_init(room_number),
                    "monitoring": True,
                }
                
                response = await client.post(
                    f"{self.base_url}/droplets",
                    headers=self._headers(),
                    json=payload
                )
                response.raise_for_status()
                return response.json().get("droplet", {})
            
            elif self.provider == "hetzner":
                payload = {
                    "name": f"room{room_number}",
                    "server_type": "cx21",  # 2 vCPU, 4GB RAM
                    "location": self.region,
                    "image": "ubuntu-22.04",
                    "labels": {
                        "type": "devplane-room",
                        "room": f"room{room_number}"
                    },
                    "user_data": self._get_room_cloud_init(room_number),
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
        """Generate cloud-init for desktop room droplet"""
        return f"""#cloud-config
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

runcmd:
  # Set up VNC server
  - su - room -c "mkdir -p ~/.vnc"
  - su - room -c "echo 'devplane2026' | vncpasswd -f > ~/.vnc/passwd"
  - su - room -c "chmod 600 ~/.vnc/passwd"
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
    
    def __init__(self, db_host: str, db_name: str, db_user: str, db_password: str):
        self.db_host = db_host
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
    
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
                "password": "devplane2026",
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


# Initialize FastAPI app
app = FastAPI(title="Dev Plane", version="1.0.0")
settings = Settings()

# Initialize managers
do_manager = DropletManager("digitalocean", settings.digitalocean_api_token, settings.digitalocean_region)
hetzner_manager = None
if settings.hetzner_api_token:
    hetzner_manager = DropletManager("hetzner", settings.hetzner_api_token, settings.hetzner_region)

guac_manager = GuacamoleManager(
    settings.guacamole_db_host,
    settings.guacamole_db_name,
    settings.guacamole_db_user,
    settings.guacamole_db_password
)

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
    
    # DigitalOcean droplets
    try:
        do_droplets = await do_manager.list_droplets()
        for d in do_droplets:
            droplets.append({
                "id": d.get("id"),
                "name": d.get("name"),
                "status": d.get("status"),
                "ip": d.get("networks", {}).get("v4", [{}])[0].get("ip_address"),
                "provider": "digitalocean",
                "region": d.get("region", {}).get("slug"),
                "size": d.get("size", {}).get("slug"),
                "created_at": d.get("created_at"),
            })
    except Exception as e:
        print(f"Error fetching DO droplets: {e}")
    
    # Hetzner servers
    if hetzner_manager:
        try:
            hetzner_droplets = await hetzner_manager.list_droplets()
            droplets.extend(hetzner_droplets)
        except Exception as e:
            print(f"Error fetching Hetzner servers: {e}")
    
    return {"droplets": droplets}


@app.post("/api/rooms/create")
async def create_room(provider: str = "digitalocean", room_number: int = 1):
    """Create a new desktop room"""
    manager = do_manager if provider == "digitalocean" else hetzner_manager
    
    if not manager:
        raise HTTPException(400, f"Provider {provider} not configured")
    
    try:
        # Create droplet
        droplet = await manager.create_room_droplet(room_number)
        droplet_id = droplet.get("id")
        
        # Wait for IP assignment (simplified - should poll)
        await asyncio.sleep(30)
        
        # Get IP address
        droplets = await manager.list_droplets()
        room_droplet = next((d for d in droplets if d.get("id") == droplet_id), None)
        
        if not room_droplet:
            raise HTTPException(500, "Room created but IP not found")
        
        ip_address = room_droplet.get("ip_address")
        
        # Create Guacamole connection
        connection_id = guac_manager.create_vnc_connection(room_number, ip_address)
        
        return {
            "status": "created",
            "droplet_id": droplet_id,
            "connection_id": connection_id,
            "ip_address": ip_address,
            "room_number": room_number,
            "provider": provider,
        }
        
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
