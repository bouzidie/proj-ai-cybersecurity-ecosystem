"""
Parseur STIX 2.0 pour les données MITRE ATT&CK (repo mitre/cti).
Transforme les objets STIX bruts en chunks de texte prêts à être embeddés,
en s'appuyant sur les types d'objets STIX standards :
- attack-pattern   -> techniques / sous-techniques
- intrusion-set    -> groupes d'attaquants
- malware / tool   -> logiciels malveillants et outils
- course-of-action -> mitigations
- relationship     -> liens entre tous ces objets (qui utilise quoi, qui mitige quoi)
"""
import json
from typing import Optional


def load_bundle(filepath: str) -> dict:
    """Charge un fichier STIX bundle (JSON) issu du repo mitre/cti."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def _get_attack_id(obj: dict) -> Optional[str]:
    """Extrait l'identifiant MITRE (ex: T1059, T1059.001) depuis external_references."""
    for ref in obj.get("external_references", []):
        if ref.get("source_name") == "mitre-attack":
            return ref.get("external_id")
    return None


def _get_tactics(obj: dict) -> list:
    """Extrait les tactiques (kill chain phases) associées à une technique."""
    return [
        phase["phase_name"]
        for phase in obj.get("kill_chain_phases", [])
        if phase.get("kill_chain_name") == "mitre-attack"
    ]


def extract_techniques(bundle: dict) -> list:
    """Extrait toutes les techniques et sous-techniques (objects type attack-pattern)."""
    techniques = []
    for obj in bundle.get("objects", []):
        if obj.get("type") != "attack-pattern":
            continue
        if obj.get("revoked") or obj.get("x_mitre_deprecated"):
            continue
        attack_id = _get_attack_id(obj)
        if not attack_id:
            continue
        techniques.append({
            "stix_id": obj["id"],
            "attack_id": attack_id,
            "name": obj.get("name", ""),
            "description": obj.get("description", ""),
            "tactics": _get_tactics(obj),
            "platforms": obj.get("x_mitre_platforms", []),
            "is_subtechnique": obj.get("x_mitre_is_subtechnique", False),
        })
    return techniques


def extract_groups(bundle: dict) -> list:
    """Extrait les groupes d'attaquants (objects type intrusion-set)."""
    groups = []
    for obj in bundle.get("objects", []):
        if obj.get("type") != "intrusion-set":
            continue
        groups.append({
            "stix_id": obj["id"],
            "name": obj.get("name", ""),
            "description": obj.get("description", ""),
            "aliases": obj.get("aliases", []),
        })
    return groups


def extract_software(bundle: dict) -> list:
    """Extrait malwares et outils (objects type malware / tool)."""
    software = []
    for obj in bundle.get("objects", []):
        if obj.get("type") not in ("malware", "tool"):
            continue
        software.append({
            "stix_id": obj["id"],
            "name": obj.get("name", ""),
            "type": obj["type"],
            "description": obj.get("description", ""),
        })
    return software


def extract_mitigations(bundle: dict) -> list:
    """Extrait les mitigations (objects type course-of-action)."""
    mitigations = []
    for obj in bundle.get("objects", []):
        if obj.get("type") != "course-of-action":
            continue
        mitigations.append({
            "stix_id": obj["id"],
            "name": obj.get("name", ""),
            "description": obj.get("description", ""),
        })
    return mitigations


def extract_relationships(bundle: dict) -> list:
    """
    Extrait les liens entre objets (relationship objects).
    Types courants : 'uses' (groupe/malware -> technique), 'mitigates' (mitigation -> technique).
    C'est CE qui permet de construire redteam_db (procédures réelles) et actor_db (qui utilise quoi).
    """
    relationships = []
    for obj in bundle.get("objects", []):
        if obj.get("type") != "relationship":
            continue
        relationships.append({
            "relationship_type": obj.get("relationship_type", ""),
            "source_ref": obj.get("source_ref", ""),
            "target_ref": obj.get("target_ref", ""),
            "description": obj.get("description", ""),
        })
    return relationships


def build_technique_chunk(tech: dict) -> str:
    """Construit le texte qui sera embeddé pour attack_db."""
    tactics = ", ".join(tech["tactics"]) if tech["tactics"] else "non spécifiée"
    platforms = ", ".join(tech["platforms"]) if tech["platforms"] else "non spécifiées"
    return (
        f"Technique {tech['attack_id']}: {tech['name']}\n"
        f"Tactique(s): {tactics}\n"
        f"Plateformes: {platforms}\n"
        f"Description: {tech['description']}"
    )


def build_procedure_chunk(tech: dict, actor_or_software_name: str, rel_description: str) -> str:
    """
    Construit le texte d'une PROCÉDURE réelle pour redteam_db :
    comment un acteur/malware précis exécute cette technique, d'après la relation STIX.
    """
    detail = rel_description or "détails non documentés dans cette relation STIX"
    return (
        f"Procédure observée pour {tech['attack_id']} ({tech['name']}), "
        f"utilisée par {actor_or_software_name}.\n"
        f"Détails: {detail}"
    )


if __name__ == "__main__":
    # Exemple après `git clone https://github.com/mitre/cti.git`
    bundle = load_bundle("cti/enterprise-attack/enterprise-attack.json")
    techniques = extract_techniques(bundle)
    relationships = extract_relationships(bundle)
    print(f"{len(techniques)} techniques trouvées")
    print(f"{len(relationships)} relations trouvées")
    print(build_technique_chunk(techniques[0]))
