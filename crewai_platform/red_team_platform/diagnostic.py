#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MedFlow Red Team Platform - Model Configuration Diagnostic Tool
Verifie que les modeles sont correctement configures et accessibles.

Usage:
  python diagnostic.py
"""
import os
import sys
import json
from pathlib import Path
from dotenv import load_dotenv

# Force UTF-8 output on Windows (evite UnicodeEncodeError avec les emojis)
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass  # Python < 3.7 fallback

# Charger le .env depuis le dossier parent (crewai_platform/)
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    load_dotenv()  # Fallback: chercher .env dans le cwd

# Ajouter le répertoire courant au path pour les imports locaux
sys.path.insert(0, os.path.dirname(__file__))


def check_environment():
    """Vérifie les variables d'environnement."""
    print("\n📋 Environment Variables:")
    print("-" * 60)

    groq_key = os.environ.get("GROQ_API_KEY")
    groq_model = os.environ.get("GROQ_MODEL")
    groq_list = os.environ.get("GROQ_MODEL_LIST")

    if groq_key:
        masked_key = groq_key[:10] + "..." + groq_key[-4:]
        print(f"✅ GROQ_API_KEY: {masked_key}")
    else:
        print("❌ GROQ_API_KEY: NOT SET")

    if groq_model:
        print(f"✅ GROQ_MODEL: {groq_model}")
    else:
        print("⚠️  GROQ_MODEL: NOT SET (using defaults from llm_factory.py)")

    if groq_list:
        print(f"✅ GROQ_MODEL_LIST: {groq_list}")
    else:
        print("⚠️  GROQ_MODEL_LIST: NOT SET (using STABLE_MODELS defaults)")


def check_llm_factory():
    """Vérifie la configuration de llm_factory."""
    print("\n🔧 LLM Factory Configuration:")
    print("-" * 60)

    try:
        # Import direct (le script est dans red_team_platform/)
        from llm_factory import (
            get_model_list,
            get_current_model_info,
            STABLE_MODELS,
            DEPRECATED_MODELS,
        )

        print("✅ LLM Factory imported successfully")

        info = get_current_model_info()
        print(f"\n  Available models ({len(info['available_models'])}):")
        for i, model in enumerate(info["available_models"], 1):
            print(f"    {i}. {model}")

        print(f"\n  Primary model: {info['primary_model']}")
        print(f"  Stable models tracked: {info['total_stable']}")
        print(f"  Deprecated models (blocked): {info['total_deprecated']}")

        print("\n  ❌ Deprecated (will be skipped):")
        for m in DEPRECATED_MODELS:
            print(f"    - {m}")

    except ImportError as e:
        print(f"❌ Error importing LLM Factory: {e}")
        return False

    return True


def check_tool_generator():
    """Vérifie la configuration du tool generator."""
    print("\n🛠️  Tool Generator Configuration:")
    print("-" * 60)

    results_dir = Path("/app/results") if Path("/app").exists() else Path("./results")

    if results_dir.exists():
        print(f"✅ Results directory exists: {results_dir}")

        # Compter les fichiers par agent
        agents: dict = {}
        for file in results_dir.glob("*_step*.py"):
            agent = file.name.split("_step")[0]
            agents[agent] = agents.get(agent, 0) + 1

        if agents:
            print("\n  Files by agent:")
            for agent, count in sorted(agents.items()):
                print(f"    - {agent}: {count} file(s)")
            total = sum(agents.values())
            print(f"  Total: {total} tool file(s)")
        else:
            print("  (no tool files yet — will be created on first agent run)")
    else:
        print(f"⚠️  Results directory not found: {results_dir}")
        print("   (it will be created automatically on first run)")


def check_env_file():
    """Vérifie le fichier .env."""
    print("\n📄 .env Configuration:")
    print("-" * 60)

    # Chercher .env dans le dossier parent (crewai_platform/)
    search_paths = [
        Path(__file__).parent.parent / ".env",  # ../crewai_platform/.env
        Path(".env"),                             # cwd fallback
    ]

    for env_path in search_paths:
        if env_path.exists():
            print(f"✅ .env found: {env_path.resolve()}")
            try:
                with open(env_path, encoding="utf-8") as f:
                    lines = f.readlines()

                for line in lines:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        key, value = line.split("=", 1)
                        if "API_KEY" in key.upper() or "PASSWORD" in key.upper():
                            masked = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
                            print(f"  {key}: {masked}")
                        else:
                            print(f"  {key}: {value}")
            except Exception as e:
                print(f"❌ Error reading .env: {e}")
            return

    print("❌ .env not found. Checked:")
    for p in search_paths:
        print(f"   - {p.resolve()}")


def check_groq_connectivity():
    """Test rapide de connectivité Groq API."""
    print("\n🌐 Groq API Connectivity:")
    print("-" * 60)

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("⏭️  Skipped (GROQ_API_KEY not set)")
        return

    try:
        import requests
        resp = requests.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            data = resp.json()
            model_ids = [m["id"] for m in data.get("data", [])]
            print(f"✅ Groq API reachable — {len(model_ids)} model(s) available")

            # Vérifier nos modèles
            from llm_factory import get_model_list
            our_models = get_model_list()
            print("\n  Our models availability:")
            for m in our_models:
                # Les IDs Groq n'ont pas le préfixe "groq/" dans l'API /models
                bare_id = m.replace("groq/", "")
                status = "✅" if bare_id in model_ids else "❌ (NOT FOUND in API)"
                print(f"    {status}  {m}")
        else:
            print(f"⚠️  Groq API returned HTTP {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"❌ Cannot reach Groq API: {e}")


def main():
    """Run all diagnostics."""
    print("=" * 60)
    print("[DIAG] MedFlow Red Team Platform -- Model Diagnostic")
    print("=" * 60)

    check_environment()
    check_env_file()
    check_llm_factory()
    check_tool_generator()
    check_groq_connectivity()

    print("\n" + "=" * 60)
    print("[OK] Diagnostic complete!")
    print("=" * 60)
    print("\n[INFO] Next steps:")
    print("1. Rebuild Docker: docker-compose down; docker-compose up --build -d")
    print("2. Check logs:     docker-compose logs -f red_team_platform")
    print("3. Test nmap:      curl -X POST http://localhost:9000/nmap/execute")
    print("4. Test web:       curl -X POST http://localhost:9000/web/execute")
    print()


if __name__ == "__main__":
    main()
