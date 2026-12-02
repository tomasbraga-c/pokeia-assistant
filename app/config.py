"""Configurações centrais da aplicação (variáveis de ambiente e constantes)."""
import os

from dotenv import load_dotenv

load_dotenv()

# Credenciais e modelo de IA
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_REASONING_EFFORT = os.getenv("GROQ_REASONING_EFFORT", "medium")  # low, medium ou high

# PokéAPI
POKEAPI_BASE_URL = "https://pokeapi.co/api/v2"

# CORS
CORS_ALLOW_ORIGINS = ["*"]
CORS_ALLOW_METHODS = ["*"]
CORS_ALLOW_HEADERS = ["*"]
