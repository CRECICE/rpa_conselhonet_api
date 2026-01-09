from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from app.api.v1 import scraper_routes
import uvicorn

app = FastAPI(
    title="RPA Cobrança CRECI",
    description="API para automação de coleta de cartas de cobrança.",
    version="1.0.0"
)
origins = [
    "http://localhost:3000", # React padrão
    "http://localhost:5173", # Vite padrão
    "*"                      # Ou "*" para liberar para todos (apenas dev)
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Inclui as rotas
app.include_router(scraper_routes.router, prefix="/api/v1", tags=["Scraper"])

@app.get("/")
def health_check():
    return {"status": "ok", "service": "RPA Cobrança está rodando 🚀"}

if __name__ == "__main__":
    # Permite rodar como script python direto se necessário (para debug)
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)