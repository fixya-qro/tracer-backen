from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio, aiohttp, subprocess, json, re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class CorreoReq(BaseModel):
    correo: str
    nombre: str = ""

class UsernameReq(BaseModel):
    username: str

class TelReq(BaseModel):
    numero: str
    prefijo: str = "+52"

@app.get("/")
def root():
    return {"status": "TRACER Backend activo"}

@app.post("/buscar/correo")
async def buscar_correo(req: CorreoReq):
    try:
        result = subprocess.run(
            ["holehe", "--only-used", "--no-color", req.correo],
            capture_output=True, text=True, timeout=60
        )
        encontradas = []
        for line in result.stdout.splitlines():
            if "[+]" in line:
                plat = line.split("[+]")[-1].strip().split(" ")[0]
                if plat:
                    encontradas.append(plat)
        return {"ok": True, "plataformas": encontradas, "total_revisadas": 120}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/buscar/username")
async def buscar_username(req: UsernameReq):
    try:
        result = subprocess.run(
            ["sherlock", req.username, "--print-found", "--no-color"],
            capture_output=True, text=True, timeout=90
        )
        encontradas = []
        for line in result.stdout.splitlines():
            if "[+]" in line:
                # Extraer nombre del sitio
                match = re.search(r'\[.\]\s+(\w[\w\s]+):', line)
                if match:
                    encontradas.append(match.group(1).strip())
        return {"ok": True, "plataformas": encontradas}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/buscar/telefono")
async def buscar_telefono(req: TelReq):
    numero_completo = req.prefijo + req.numero
    encontradas = []
    async with aiohttp.ClientSession() as session:
        # WhatsApp
        try:
            async with session.get(f"https://wa.me/{numero_completo.replace('+','')}", timeout=aiohttp.ClientTimeout(total=8)) as r:
                if r.status == 200:
                    encontradas.append("WhatsApp")
        except: pass
        # Telegram (via t.me)
        try:
            async with session.get(f"https://t.me/+{numero_completo.replace('+','')}", timeout=aiohttp.ClientTimeout(total=8)) as r:
                if r.status in [200, 302]:
                    encontradas.append("Telegram")
        except: pass
    return {"ok": True, "plataformas": encontradas}
