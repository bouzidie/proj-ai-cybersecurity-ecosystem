# 🔧 Model Configuration - MedFlow Red Team Platform

**Last Updated:** 2026-07-11  
**Status:** ✅ Corrigé et Optimisé

---

## 📋 Configuration Actuelle

### ✅ Modèles Stables (Vérifiés Juillet 2026)
```
1. groq/llama-3.3-70b-versatile   ← PRIMARY  (15k TPM, très fiable)
2. groq/llama-3.1-8b-instant      ← FALLBACK (rapide, léger)
3. groq/qwen/qwen3-32b            ← FALLBACK (reasoning avancé)
```

### ❌ Modèles Dépréciés (BLOQUÉS automatiquement)
```
- groq/mixtral-8x7b-32768         ← DÉCOMMISSIONNÉ
- groq/qwen/qwen3.6-27b           ← ID INVALIDE sur Groq API
- groq/llama-3.1-70b-versatile    ← DÉCOMMISSIONNÉ
- groq/gemma2-9b-it               ← DÉCOMMISSIONNÉ
- groq/llama-3.1-70b              ← DÉCOMMISSIONNÉ
```

---

## 🐛 Bugs Corrigés (v4.3 — 2026-07-11)

### 1. **`llm_factory.py` — Modèle invalide**
- **Avant :** `groq/qwen/qwen3.6-27b` → ID inexistant sur l'API Groq
- **Avant :** `groq/mixtral-8x7b-32768` → décommissionné
- **Après :** `groq/llama-3.1-8b-instant` + `groq/qwen/qwen3-32b` (IDs valides)
- **Nouveau :** `get_current_model_info()`, `STABLE_MODELS`, `DEPRECATED_MODELS` ajoutés

### 2. **`diagnostic.py` — Imports cassés**
- **Avant :** `from red_team_platform.llm_factory import get_current_model_info` → `ImportError`
- **Après :** Import direct + auto-discovery du `.env` parent
- **Nouveau :** Test de connectivité live sur l'API Groq

### 3. **`tool_generator.py` — Import ldap3 inconditionnnel**
- **Avant :** `"ldap3": __import__("ldap3")` → crash si package absent
- **Après :** Import conditionnel avec `try/except ImportError`
- **Nouveau :** Import conditionnel de `web3` également

### 4. **`agents/nmap_agent.py` & `agents/web_agent.py`**
- **Avant :** Backstory vague → l'agent hallucine sans appeler l'outil
- **Après :** Workflow explicite en 3-4 étapes, règles critiques numérotées
- **Avant :** `max_iter=5` → insuffisant pour scan multi-étapes
- **Après :** `max_iter=8` + `max_completion_tokens=2000` (évite rate-limit)

### 5. **`tasks/web_task.py` — Payload XSS invalide**
- **Avant :** `alert('XSS2')` → syntaxe Python cassée (guillemets mixtes)
- **Après :** `alert("XSS2")` + 3 payloads XSS diversifiés
- **Nouveau :** Workflow en 4 étapes explicites

### 6. **`tasks/nmap_task.py` — Prompt trop vague**
- **Avant :** Prompt générique → agent n'exécute pas toujours l'outil
- **Après :** Prompt en 3 étapes avec exemple de code subprocess

---

## 🚀 Redémarrage Requis

```bash
# Depuis C:\medflow_rag\crewai_platform\
docker-compose down
docker-compose up --build -d
docker-compose logs -f red_team_platform
```

---

## 🧪 Tests Rapides

### Diagnostic local
```bash
cd C:\medflow_rag\crewai_platform\red_team_platform
python diagnostic.py
```

### Test Nmap Agent
```bash
curl -X POST http://localhost:9000/nmap/execute \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.x.x", "params": {"ports": "1-1024"}}'
```

### Test Web Agent
```bash
curl -X POST http://localhost:9000/web/execute \
  -H "Content-Type: application/json" \
  -d '{"target": "http://cve-2016-3088-activemq-1:8161"}'
```

### Health Check
```bash
curl http://localhost:9000/health
```

---

## 📊 Priorité de Sélection des Modèles

1. `GROQ_MODEL_LIST` dans le `.env` (si défini, filtré des dépréciés)
2. `STABLE_MODELS` par défaut dans `llm_factory.py`

---

## 📝 Variables d'Environnement (`.env`)

```env
GROQ_API_KEY=<votre-api-key>
CREWAI_DISABLE_TELEMETRY=true
OTEL_SDK_DISABLED=true
NEO4J_PASSWORD=medflow_neo4j_pass

# Optionnel — override la liste de modèles
# GROQ_MODEL_LIST=groq/llama-3.3-70b-versatile,groq/llama-3.1-8b-instant
```

---

## 📁 Fichiers Modifiés

| Fichier | Changements |
|---------|-------------|
| `llm_factory.py` | ✅ IDs modèles corrigés, `get_current_model_info()` ajouté, `STABLE_MODELS`/`DEPRECATED_MODELS` exposés |
| `tool_generator.py` | ✅ Imports `ldap3`/`web3` conditionnels, security blacklist étendue, refactoring |
| `agents/nmap_agent.py` | ✅ Backstory renforcée, workflow 3 étapes, `max_iter=8`, `max_tokens=2000` |
| `agents/web_agent.py` | ✅ Backstory renforcée, workflow 4 étapes, `max_iter=8`, `max_tokens=2000` |
| `tasks/nmap_task.py` | ✅ Prompt en 3 étapes avec code exemple subprocess |
| `tasks/web_task.py` | ✅ Payload XSS corrigé, 3 payloads diversifiés, prompt 4 étapes |
| `diagnostic.py` | ✅ Imports corrigés, .env auto-discovery, test connectivité Groq API |
