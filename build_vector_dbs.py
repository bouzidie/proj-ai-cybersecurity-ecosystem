import os
from agents import ask_agent, AGENT_PROMPTS

def afficher_menu():
    print("\n" + "="*60)
    print("  🛡️  MEDFLOW AI CYBERSECURITY ECOSYSTEM - CHATBOT TERMINAL")
    print("="*60)
    print("Choisissez l'agent avec lequel vous voulez parler :")
    print("1. RED TEAM      (Simulation d'attaques / Kill Chains)")
    print("2. CTI ANALYST   (Analyse des menaces secteur Santé)")
    print("3. ATTRIBUTION   (Identification des groupes d'attaquants/APT)")
    print("4. DETECTION     (Règles SIEM, Logs & Réponse aux incidents)")
    print("5. Quitter le programme")
    print("="*60)

def main():
    # Dictionnaire pour lier le choix de l'utilisateur aux clés de vos agents
    mapping_agents = {
        "1": "red_team",
        "2": "cti_analyst",
        "3": "attribution",
        "4": "detection"
    }

    while True:
        afficher_menu()
        choix = input("Entrez votre choix (1-5) : ").strip()

        if choix == "5":
            print("\n👋 Fermeture de la plateforme MedFlow AI. Bon courage pour votre stage !")
            break
        
        if choix not in mapping_agents:
            print("\n❌ Choix invalide. Veuillez entrer un nombre entre 1 et 5.")
            continue

        agent_actif = mapping_agents[choix]
        print(f"\n🔄 Connexion établie avec l'Agent : [{agent_actif.upper()}]")
        print("💡 Tapez 'menu' pour changer d'agent ou 'exit' pour quitter.")

        # Boucle de discussion avec l'agent sélectionné
        while True:
            user_question = input(f"\n[Vous ({agent_actif.upper()})] > ").strip()

            if not user_question:
                continue

            if user_question.lower() == 'menu':
                break  # Revient au menu principal pour changer d'agent
            
            if user_question.lower() == 'exit':
                print("\n👋 Fermeture de la plateforme MedFlow AI.")
                return

            print(f"🤖 L'Agent {agent_actif.upper()} analyse ChromaDB et interroge Groq...")
            
            try:
                # Appel de votre fonction RAG existante dans agents.py
                reponse = ask_agent(agent_actif, user_question)
                
                print("\n" + "-"*40)
                print(reponse)
                print("-"*40)
            except Exception as e:
                print(f"\n❌ Une erreur est survenue : {e}")

if __name__ == "__main__":
    # Vérification que la clé API est bien présente avant de lancer
    if "GROQ_API_KEY" not in os.environ:
        from dotenv import load_dotenv
        load_dotenv()
        
    main()