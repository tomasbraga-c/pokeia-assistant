"""Ponto de entrada da aplicação.

A implementação foi organizada no pacote ``app/``. Este arquivo apenas
reexporta a instância ``app`` para manter o comando de start do deploy
(``uvicorn main:app`` no Procfile / Render) funcionando sem alterações.
"""
from app.main import app

__all__ = ["app"]
