"""
Moteur de Recherche Hybride pour MedFlow CTI.
Combine recherche exacte (pour identifiants MITRE) et recherche sémantique (pour questions naturelles).
"""
import re
import chromadb
from sentence_transformers import SentenceTransformer

# ============================================================
# CONFIGURATION
# ============================================================
EMBEDDING_MODEL = "BAAI/bge-base-en-v1.5"
CHROMA_PATH = "./chroma_data"

# Pattern regex pour détecter les identifiants MITRE ATT&CK
# Matche : T1489, T1059.001, G0034, S0604, etc.
MITRE_ID_PATTERN = re.compile(r'^[TGS]\d{4}(\.\d{3})?$', re.IGNORECASE)

# Liste de toutes les bases à interroger
ALL_COLLECTIONS = ["attack_db", "redteam_db", "actor_db", "detection_db"]

print("🔄 Chargement du modèle d'embedding local...")
embedder = SentenceTransformer(EMBEDDING_MODEL)
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)


# ============================================================
# FONCTION 1 : Détection du type de requête
# ============================================================
def detect_query_type(query: str) -> dict:
    """
    Analyse la requête utilisateur pour déterminer si c'est :
    - Un identifiant MITRE exact (T1489, G0034, S0604)
    - Une question en langage naturel
    """
    query_clean = query.strip()
    
    # Cas 1 : Identifiant MITRE exact
    if MITRE_ID_PATTERN.match(query_clean):
        return {
            "type": "exact_id",
            "id": query_clean.upper(),
            "original": query
        }
    
    # Cas 2 : Recherche sémantique
    return {
        "type": "semantic",
        "original": query
    }


# ============================================================
# FONCTION 2 : Recherche EXACTE par identifiant MITRE
# ============================================================
def search_exact_id(mitre_id: str, collection_name: str = None, n_results: int = 10):
    """
    Recherche exacte d'un identifiant MITRE dans ChromaDB.
    Utilise les métadonnées pour un filtrage précis.
    """
    results = []
    collections_to_search = [collection_name] if collection_name else ALL_COLLECTIONS
    
    for coll_name in collections_to_search:
        try:
            collection = chroma_client.get_collection(coll_name)
            
            # Stratégie 1 : Recherche par métadonnées (si disponible)
            # Cela nécessite que les métadonnées contiennent "technique_id"
            try:
                meta_results = collection.get(
                    where={"technique_id": mitre_id},
                    limit=n_results
                )
                if meta_results["documents"]:
                    for i, doc in enumerate(meta_results["documents"]):
                        results.append({
                            "collection": coll_name,
                            "document": doc,
                            "metadata": meta_results["metadatas"][i] if meta_results["metadatas"] else {},
                            "score": 1.0,  # Match exact = score parfait
                            "match_type": "exact_metadata"
                        })
            except Exception:
                pass  # Pas de métadonnées, on passe à la stratégie 2
            
            # Stratégie 2 : Recherche textuelle dans les documents
            # On cherche l'ID dans le texte brut
            all_docs = collection.get(limit=10000)
            for i, doc in enumerate(all_docs["documents"]):
                if mitre_id in doc:
                    results.append({
                        "collection": coll_name,
                        "document": doc,
                        "metadata": all_docs["metadatas"][i] if all_docs["metadatas"] else {},
                        "score": 1.0,  # Match exact
                        "match_type": "exact_text"
                    })
                    
        except Exception as e:
            print(f"⚠️ Erreur dans {coll_name}: {e}")
    
    return results


# ============================================================
# FONCTION 3 : Recherche SÉMANTIQUE (votre code original amélioré)
# ============================================================
def search_semantic(query: str, collection_name: str = None, n_results: int = 10):
    """
    Recherche sémantique par similarité cosinus dans ChromaDB.
    """
    results = []
    collections_to_search = [collection_name] if collection_name else ALL_COLLECTIONS
    
    # Convertir la requête en vecteur une seule fois
    query_embedding = embedder.encode([query], normalize_embeddings=True).tolist()
    
    for coll_name in collections_to_search:
        try:
            collection = chroma_client.get_collection(coll_name)
            
            # Interroger la base
            chroma_results = collection.query(
                query_embeddings=query_embedding,
                n_results=n_results
            )
            
            documents = chroma_results["documents"][0]
            metadatas = chroma_results["metadatas"][0] if chroma_results["metadatas"] else [{}] * len(documents)
            distances = chroma_results["distances"][0]
            
            for doc, meta, dist in zip(documents, metadatas, distances):
                # ChromaDB retourne des distances, on convertit en similarité
                # Distance L2 → Similarité cosinus (approximation)
                similarity = max(0, 1 - (dist / 2))
                
                results.append({
                    "collection": coll_name,
                    "document": doc,
                    "metadata": meta,
                    "score": similarity,
                    "match_type": "semantic"
                })
                
        except Exception as e:
            print(f"⚠️ Erreur dans {coll_name}: {e}")
    
    return results


# ============================================================
# FONCTION 4 : Recherche HYBRIDE (la fonction principale)
# ============================================================
def hybrid_search(query: str, collection_name: str = None, n_results: int = 10):
    """
    Recherche intelligente qui combine exact + sémantique.
    """
    print("\n" + "="*70)
    print(f"🔍 RECHERCHE HYBRIDE MEDFLOW CTI")
    print(f"❓ Requête : '{query}'")
    print("="*70)
    
    # Étape 1 : Détecter le type de requête
    query_info = detect_query_type(query)
    print(f"🎯 Type de requête détecté : {query_info['type'].upper()}")
    
    all_results = []
    
    # Étape 2 : Exécuter la recherche appropriée
    if query_info["type"] == "exact_id":
        mitre_id = query_info["id"]
        print(f"🔑 Identifiant MITRE détecté : {mitre_id}")
        print("📌 Recherche EXACTE prioritaire...\n")
        
        # Recherche exacte d'abord
        exact_results = search_exact_id(mitre_id, collection_name, n_results)
        all_results.extend(exact_results)
        
        print(f"✅ {len(exact_results)} correspondances exactes trouvées")
        
        # Si pas assez de résultats, compléter avec sémantique
        if len(exact_results) < n_results:
            print(f"🔄 Complément avec recherche sémantique...\n")
            semantic_results = search_semantic(query, collection_name, n_results - len(exact_results))
            
            # Filtrer les doublons
            existing_docs = {r["document"] for r in all_results}
            for r in semantic_results:
                if r["document"] not in existing_docs:
                    all_results.append(r)
                    existing_docs.add(r["document"])
    
    else:
        print("📝 Recherche SÉMANTIQUE...\n")
        semantic_results = search_semantic(query, collection_name, n_results)
        all_results.extend(semantic_results)
    
    # Étape 3 : Trier par score (les exacts en premier)
    all_results.sort(key=lambda x: (x["match_type"] != "exact_text", -x["score"]))
    
    # Étape 4 : Afficher les résultats
    display_results(all_results[:n_results], query)
    
    return all_results[:n_results]


# ============================================================
# FONCTION 5 : Affichage amélioré des résultats
# ============================================================
def display_results(results: list, query: str):
    """
    Affichage formaté et professionnel des résultats.
    """
    if not results:
        print("\n⚠️ Aucun résultat trouvé pour cette requête.")
        return
    
    print(f"\n{'='*70}")
    print(f"🎯 {len(results)} RÉSULTATS TROUVÉS")
    print(f"{'='*70}\n")
    
    for idx, result in enumerate(results, 1):
        # Badge de type de match
        if result["match_type"] in ["exact_text", "exact_metadata"]:
            badge = "🎯 EXACT"
            color_score = "🟢"
        else:
            badge = "🔍 SÉMANTIQUE"
            color_score = "🔵"
        
        print(f"📄 [{idx}] {badge} | Base : {result['collection'].upper()}")
        print(f"   Score de correspondance : {color_score} {result['score']:.4f}")
        
        if result["metadata"]:
            print(f"   📌 Métadonnées : {result['metadata']}")
        
        # Affichage du texte (tronqué si trop long)
        doc_preview = result["document"][:500]
        if len(result["document"]) > 500:
            doc_preview += "..."
        
        print(f"   📝 Extrait :")
        for line in doc_preview.split('\n'):
            print(f"      {line}")
        
        print("-" * 70)


# ============================================================
# POINT D'ENTRÉE PRINCIPAL
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("  🛡️  MEDFLOW CTI - MOTEUR DE RECHERCHE HYBRIDE")
    print("="*70)
    
    # ============================================================
    # TEST 1 : Recherche d'un identifiant MITRE EXACT (le cas problématique)
    # ============================================================
    print("\n\n" + "🔥"*35)
    print("TEST 1 : Recherche exacte de T1489")
    print("🔥"*35)
    
    hybrid_search(
        query="T1489",
        collection_name="redteam_db",
        n_results=5
    )
    
    # ============================================================
    # TEST 2 : Autre identifiant MITRE
    # ============================================================
    print("\n\n" + "🔥"*35)
    print("TEST 2 : Recherche exacte de T1059.001")
    print("🔥"*35)
    
    hybrid_search(
        query="T1059.001",
        collection_name="redteam_db",
        n_results=3
    )
    
    # ============================================================
    # TEST 3 : Recherche sémantique (langage naturel)
    # ============================================================
    print("\n\n" + "🔥"*35)
    print("TEST 3 : Recherche sémantique - question en langage naturel")
    print("🔥"*35)
    
    hybrid_search(
        query="How to detect lateral movement via Remote Desktop Protocol?",
        collection_name="detection_db",
        n_results=3
    )
    
    # ============================================================
    # TEST 4 : Recherche d'un groupe APT
    # ============================================================
    print("\n\n" + "🔥"*35)
    print("TEST 4 : Recherche exacte du groupe APT28")
    print("🔥"*35)
    
    hybrid_search(
        query="G0007",
        collection_name="actor_db",
        n_results=3
    )