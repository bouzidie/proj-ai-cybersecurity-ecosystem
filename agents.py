"""
Red Team & Threat Intelligence Agents: query ChromaDB vector databases,
build a context-augmented prompt, and call the Groq LLM API.
"""
import os
import re
import chromadb
from sentence_transformers import SentenceTransformer
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL = "BAAI/bge-base-en-v1.5"
CHROMA_PATH = "./chroma_data"

# ---------- Available LLM Models ----------
AVAILABLE_MODELS = {
    "llama-3.3-70b-versatile": {
        "label": "LLaMA 3.3 70B (Meta)",
        "description": "Primary model — 70B parameters, highly accurate on complex instructions"
    },
    "qwen/qwen3-32b": {
        "label": "Qwen 3 32B (Alibaba)",
        "description": "Alternative model — 32B parameters, advanced reasoning, multilingual"
    },
}

DEFAULT_MODEL = "llama-3.3-70b-versatile"

embedder = SentenceTransformer(EMBEDDING_MODEL)
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])


# ---------- System Prompts ----------
RED_TEAM_SYSTEM_PROMPT = """Red Team agent for healthcare (MedFlow).
Respond ONLY from provided MITRE ATT&CK context.
Provide: precise sub-techniques (T____.___), real tools, complete kill chains, real procedures.
If information not in context, state: "Cannot find in ATT&CK database."
NEVER invent identifiers or procedures."""

CTI_ANALYST_SYSTEM_PROMPT = """CTI analyst for healthcare sector.
Respond ONLY from provided context.
Structure: technique definition + tactic, healthcare context, detection + mitigation.
If identifier/technique not in context, state clearly. NEVER invent."""

ATTRIBUTION_SYSTEM_PROMPT = """Threat attribution agent.
Based on TTPs and ATT&CK context, provide:
- Ranked threat groups with confidence (low/medium/high)
- Justification by technique/tool overlap
- Healthcare targeting history if available
NEVER propose actors not in context. If uncertain, state attribution inconclusive."""

DETECTION_SYSTEM_PROMPT = """Incident detection/response agent for healthcare.
Based on ATT&CK context, provide:
- SIEM rules/detection logic (standard syntax only)
- Data sources (Windows logs, EDR, proxy, AD)
- Healthcare-specific IOCs
- Mitigation/response actions
If no detection/mitigation in context, state clearly."""

AGENT_PROMPTS = {
    "red_team": RED_TEAM_SYSTEM_PROMPT,
    "cti_analyst": CTI_ANALYST_SYSTEM_PROMPT,
    "attribution": ATTRIBUTION_SYSTEM_PROMPT,
    "detection": DETECTION_SYSTEM_PROMPT,
}

AGENT_COLLECTIONS = {
    "red_team": ["redteam_db", "attack_db"],
    "cti_analyst": ["attack_db"],
    "attribution": ["actor_db", "redteam_db"],
    "detection": ["detection_db", "attack_db"],
}

# ========== AMÉLIORÉ : Patterns exhaustifs pour détecter TOUTES les réponses "not found" ==========
NOT_FOUND_PATTERNS = [
    r"cannot find",
    r"can't find",
    r"not found",
    r"does not exist",
    r"doesn't exist",
    r"no information",
    r"no data",
    r"no technique",
    r"no actor",
    r"no group",
    r"no malware",
    r"no tool",
    r"not present",
    r"not available",
    r"not in the context",
    r"not in the database",
    r"not in att&ck",
    r"not in mitre",
    r"not mentioned",
    r"not listed",
    r"not documented",
    r"not described",
    r"unable to find",
    r"could not find",
    r"did not find",
    r"no results",
    r"no match",
    r"no relevant",
    r"not available in",
    r"not part of",
    r"not included",
    r"not covered",
    
    
    # Patterns spécifiques aux identifiants MITRE
    r"unknown technique",
    r"unknown identifier",
    r"unknown group",
    r"unknown actor",
    r"invalid technique",
    r"invalid identifier",
    r"unrecognized",
    r"unrecognized technique",
    r"unrecognized identifier",
    
    # Formulations plus complexes
    r"i don't have information",
    r"i don't have data",
    r"i cannot provide",
    r"i am unable to",
    r"the context does not",
    r"the database does not",
    r"the provided context",
    r"based on the context.*not",
    r"according to.*not",
]


def is_not_found_response(response_text: str) -> bool:
    """
    Détecte si la réponse du LLM indique que l'information n'a pas été trouvée.
    Fonctionne pour TOUTES les requêtes non trouvées, pas seulement T9999.
    
    Retourne True si la réponse est un "not found", False sinon.
    """
    if not response_text:
        return False
    
    response_lower = response_text.lower()
    
    for pattern in NOT_FOUND_PATTERNS:
        if re.search(pattern, response_lower, re.IGNORECASE):
            return True
    
    return False


def retrieve_context_detailed(question: str, collection_names: list, n_results: int = 5) -> list:
    """
    Embed the question, query the specified collections,
    return chunks with score, collection name and metadata.
    """
    query_embedding = embedder.encode([question], normalize_embeddings=True).tolist()
    chunks = []
    for name in collection_names:
        try:
            collection = chroma_client.get_collection(name)
            results = collection.query(query_embeddings=query_embedding, n_results=n_results)
            docs = results["documents"][0]
            metas = results["metadatas"][0] if results["metadatas"] else [{}] * len(docs)
            dists = results["distances"][0]
            for doc, meta, dist in zip(docs, metas, dists):
                chunks.append({
                    "text": doc, 
                    "collection": name, 
                    "metadata": meta, 
                    "score": 1 - dist,
                    "distance": dist
                })
        except Exception as e:
            print(f"⚠️ Warning: Could not query collection {name}: {e}")
    return chunks


def retrieve_context(question: str, collection_names: list, n_results: int = 5) -> str:
    """Embed the question, query collections, return concatenated context string."""
    chunks = retrieve_context_detailed(question, collection_names, n_results)
    return "\n---\n".join(c["text"] for c in chunks)


def ask_agent(agent_type: str, question: str, model: str = DEFAULT_MODEL) -> str:
    """Full RAG pipeline for a given agent: retrieval + generation."""
    answer, _ = ask_agent_with_sources(agent_type, question, model)
    return answer


def ask_agent_with_sources(agent_type: str, question: str, model: str = DEFAULT_MODEL):
    """
    Same as ask_agent, but also returns the context chunks used.
    
    🎯 CORRECTION : Si le LLM répond que l'information n'est pas trouvée
    (pour N'IMPORTE QUELLE requête, pas seulement T9999), on retourne 
    une liste vide de sources pour éviter d'afficher des sources non utilisées.
    """
    if agent_type not in AGENT_PROMPTS:
        raise ValueError(f"Unknown agent: {agent_type}")
    if model not in AVAILABLE_MODELS:
        raise ValueError(f"Unknown model: {model}. Choose from: {list(AVAILABLE_MODELS.keys())}")

    sources = retrieve_context_detailed(question, AGENT_COLLECTIONS[agent_type])
    context = "\n---\n".join(c["text"] for c in sources)

    response = groq_client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": AGENT_PROMPTS[agent_type]},
            {"role": "user", "content": f"Retrieved context:\n{context}\n\nQuestion: {question}"},
        ],
        temperature=0.2,
    )
    
    answer = response.choices[0].message.content
    
    # 🎯 CORRECTION CLÉ : Si "not found" détecté pour N'IMPORTE QUELLE requête,
    # on retourne une liste vide de sources
    if is_not_found_response(answer):
        return answer, []  # ← Liste vide pour TOUTES les réponses "not found"
    
    return answer, sources


if __name__ == "__main__":
    print("="*70)
    print("  TESTS DE DÉTECTION 'NOT FOUND' - TOUS LES CAS")
    print("="*70)
    
    # Test 1: Technique inexistante (T9999)
    print("\n🧪 TEST 1: Technique inexistante T9999")
    answer, sources = ask_agent_with_sources("cti_analyst", "What is T9999?", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) == 0 else '❌'}")
    
    # Test 2: Autre technique inexistante (T9998)
    print("\n🧪 TEST 2: Technique inexistante T9998")
    answer, sources = ask_agent_with_sources("cti_analyst", "What is T9998?", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) == 0 else '❌'}")
    
    # Test 3: Groupe inexistant (G9999)
    print("\n🧪 TEST 3: Groupe inexistant G9999")
    answer, sources = ask_agent_with_sources("attribution", "Tell me about G9999", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) == 0 else '❌'}")
    
    # Test 4: Logiciel inexistant (S9999)
    print("\n🧪 TEST 4: Logiciel inexistant S9999")
    answer, sources = ask_agent_with_sources("red_team", "What does S9999 do?", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) == 0 else '❌'}")
    
    # Test 5: Question hors sujet
    print("\n🧪 TEST 5: Question hors sujet")
    answer, sources = ask_agent_with_sources("cti_analyst", "How to make a cake?", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) == 0 else '❌'}")
    
    # Test 6: Technique VALIDE (T1489)
    print("\n🧪 TEST 6: Technique VALIDE T1489")
    answer, sources = ask_agent_with_sources("cti_analyst", "What is T1489?", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) > 0 else '❌'}")
    
    # Test 7: Technique VALIDE (T1059.001)
    print("\n🧪 TEST 7: Technique VALIDE T1059.001")
    answer, sources = ask_agent_with_sources("red_team", "Explain T1059.001", model="llama-3.3-70b-versatile")
    print(f"Réponse: {answer[:100]}...")
    print(f"Sources retournées: {len(sources)} {'✅' if len(sources) > 0 else '❌'}")
    
    print("\n" + "="*70)
    print("  TESTS TERMINÉS")
    print("="*70)