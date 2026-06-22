import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
from agents import ask_agent, AGENT_PROMPTS
import threading

def gerer_envoi():
    question = entree_texte.get().strip()
    if not question:
        return
    
    agent = liste_agents.get()
    

    
    # Affichage de la question de l'utilisateur
    zone_chat.insert(tk.END, f"\n[Vous -> {agent.upper()}] : {question}\n")
    entree_texte.delete(0, tk.END)
    zone_chat.insert(tk.END, f"🤖 L'Agent {agent.upper()} réfléchit...\n")
    zone_chat.yview(tk.END)
    
    # Lancement de l'appel API dans un thread séparé pour éviter de bloquer l'interface
    def executer_rag():
        try:
            reponse = ask_agent(agent, question)
            zone_chat.insert(tk.END, f"\n[{agent.upper()}] :\n{reponse}\n")
            zone_chat.insert(tk.END, "="*50 + "\n")
        except Exception as e:
            zone_chat.insert(tk.END, f"\n❌ Erreur : {e}\n")
        zone_chat.yview(tk.END)

    threading.Thread(target=executer_rag, daemon=True).start()

# --- Création de la Fenêtre Principale ---
fenetre = tk.Tk()
fenetre.title("MedFlow AI - Interface Simple")
fenetre.geometry("700x550")

# 1. Sélection de l'agent
cadre_haut = tk.Frame(fenetre)
cadre_haut.pack(pady=10, fill=tk.X, padx=10)

tk.Label(cadre_haut, text="Choisir l'Agent :", font=("Arial", 11, "bold")).pack(side=tk.LEFT, padx=5)
liste_agents = ttk.Combobox(cadre_haut, values=list(AGENT_PROMPTS.keys()), state="readonly")
liste_agents.set("red_team")  # Agent par défaut
liste_agents.pack(side=tk.LEFT, padx=5)

# 2. Zone d'affichage du Chat
zone_chat = scrolledtext.ScrolledText(fenetre, wrap=tk.WORD, font=("Arial", 10))
zone_chat.pack(pady=10, fill=tk.BOTH, expand=True, padx=10)
zone_chat.insert(tk.END, "Système MedFlow AI prêt. Posez vos questions ci-dessous.\n" + "-"*50 + "\n")

# 3. Zone d'écriture et Bouton d'envoi
cadre_bas = tk.Frame(fenetre)
cadre_bas.pack(pady=10, fill=tk.X, padx=10)

entree_texte = tk.Entry(cadre_bas, font=("Arial", 11))
entree_texte.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
entree_texte.bind("<Return>", lambda event: gerer_envoi()) # Permet d'envoyer en appuyant sur la touche Entrée

bouton_envoyer = tk.Button(cadre_bas, text="Envoyer", command=gerer_envoi, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
bouton_envoyer.pack(side=tk.RIGHT, padx=5)

fenetre.mainloop()