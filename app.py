import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="Gest'Chauffeurs VTC", layout="wide", page_icon="🚖")

# --- 🛡️ PATCH ANTI-TRADUCTION ---
st.markdown(
    """
    <meta name="google" content="notranslate" />
    <style>
    html, body {
        translate: no;
    }
    /* Style pour les boutons de lien */
    div.stButton > button:first-child {
        width: 100%;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- GESTION INTELLIGENTE DES CHEMINS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_FOLDER = os.path.join(BASE_DIR, "photos_chauffeurs")
DOCS_FOLDER = os.path.join(BASE_DIR, "documents_admin")
FILE_CHAUFFEURS = os.path.join(BASE_DIR, "db_chauffeurs.csv")
FILE_EVALS = os.path.join(BASE_DIR, "db_evaluations.csv")
FILE_USERS = os.path.join(BASE_DIR, "db_users.csv")
FILE_AGENTS = os.path.join(BASE_DIR, "db_agents.csv")
LOGO_FILE = os.path.join(BASE_DIR, "logo.png") 

# Création automatique des dossiers
if not os.path.exists(IMG_FOLDER): os.makedirs(IMG_FOLDER)
if not os.path.exists(DOCS_FOLDER): os.makedirs(DOCS_FOLDER)

# --- INITIALISATION SESSION ---
if 'logged_in' not in st.session_state: st.session_state.logged_in = False
if 'user_role' not in st.session_state: st.session_state.user_role = ""
if 'username' not in st.session_state: st.session_state.username = ""
if 'selected_driver' not in st.session_state: st.session_state.selected_driver = None
if 'nav_selection' not in st.session_state: st.session_state.nav_selection = "📊 Statistiques & Classement"
if 'uploader_key' not in st.session_state: st.session_state.uploader_key = 0 

# --- FONCTIONS GESTION ---
def load_agents():
    defaults = ["Admin", "Moussa", "Fatou", "Jean"]
    if os.path.exists(FILE_AGENTS):
        try:
            df = pd.read_csv(FILE_AGENTS)
            if not df.empty and "Nom" in df.columns: return df["Nom"].tolist()
        except: pass
    return defaults

def save_agents(agent_list):
    df = pd.DataFrame(agent_list, columns=["Nom"])
    df.to_csv(FILE_AGENTS, index=False)

def load_users():
    if os.path.exists(FILE_USERS):
        try:
            return pd.read_csv(FILE_USERS)
        except:
            return pd.DataFrame(columns=["User", "Password", "Role"])
    else:
        # --- CORRECTION MOT DE PASSE ICI ---
        df = pd.DataFrame([{"User": "admin", "Password": "admin123", "Role": "Admin"}])
        df.to_csv(FILE_USERS, index=False)
        return df

def save_users(df):
    df.to_csv(FILE_USERS, index=False)

def check_login(user, password):
    df = load_users()
    user_row = df[(df["User"] == user) & (df["Password"] == password)]
    if not user_row.empty:
        return True, user_row.iloc[0]["Role"]
    return False, None

def load_chauffeurs():
    if os.path.exists(FILE_CHAUFFEURS):
        try:
            df = pd.read_csv(FILE_CHAUFFEURS)
            df = df.fillna("") 
            df['Telephone'] = df['Telephone'].astype(str).str.strip()
            df['Permis'] = df['Permis'].astype(str).str.strip()
            new_cols = {
                "Categorie": "Non défini", "Partenaire": "Non précisé", "Agent_Formateur": "Admin",
                "Experience_Type": "", "Apps_VTC": "", "Langues": "", "Loisirs": "", 
                "Sante": "", "Documents_Path": "", "Sait_Lire_Ecrire": "Non précisé", "Date_Validation": "" 
            }
            for col, default in new_cols.items():
                if col not in df.columns: df[col] = default
            return df
        except Exception as e:
            st.error(f"Erreur fichier : {e}")
            return pd.DataFrame()
    cols = ["ID", "Nom", "Telephone", "Permis", "Photo_Path", "Statut", "Categorie", "Partenaire", "Agent_Formateur",
            "Date_Inscription", "Date_Validation", "Experience_Type", "Apps_VTC", "Langues", "Loisirs", 
            "Sante", "Documents_Path", "Sait_Lire_Ecrire"]
    return pd.DataFrame(columns=cols)

def load_evals():
    if os.path.exists(FILE_EVALS):
        try:
            df = pd.read_csv(FILE_EVALS)
            if not df.empty: df['Date_Eval'] = pd.to_datetime(df['Date_Eval'])
            return df
        except: return pd.DataFrame(columns=["ID_Chauffeur", "Nom", "Date_Eval", "Total", "Moyenne", "Commentaires"])
    return pd.DataFrame(columns=["ID_Chauffeur", "Nom", "Date_Eval", "Total", "Moyenne", "Commentaires"])

def save_data(df, filename):
    df.to_csv(filename, index=False)

# ==============================================================================
# 🔓 PAGE DE CONNEXION
# ==============================================================================
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        if os.path.exists(LOGO_FILE): st.image(LOGO_FILE, use_container_width=True)
        st.title("🔐 Accès Sécurisé SyNdongo")
        with st.form("login_form"):
            user_input = st.text_input("Identifiant")
            pass_input = st.text_input("Mot de passe", type="password")
            if st.form_submit_button("Se connecter"):
                success, role = check_login(user_input, pass_input)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.username = user_input
                    st.session_state.user_role = role
                    st.success("Connexion réussie !")
                    st.rerun()
                else:
                    st.error("Identifiant ou mot de passe incorrect.")
    st.stop()

# ==============================================================================
# 🚀 APPLICATION PRINCIPALE
# ==============================================================================
df_chauffeurs = load_chauffeurs()
df_evals = load_evals()
liste_agents = load_agents()

def go_to_dossier(driver_name):
    st.session_state.selected_driver = driver_name
    st.session_state.nav_selection = "👤 Dossiers Chauffeurs"

# --- BARRE LATÉRALE ---
st.sidebar.title("🚖 SyNdongo")
st.sidebar.caption(f"👤 Connecté: **{st.session_state.username}**")
if st.sidebar.button("Déconnexion"):
    st.session_state.logged_in = False
    st.rerun()
st.sidebar.markdown("---")
if os.path.exists(LOGO_FILE): st.sidebar.image(LOGO_FILE, use_container_width=True) 
st.sidebar.markdown("---")

# GESTION AGENTS (SIDEBAR)
with st.sidebar.expander("⚙️ Gérer les Agents"):
    new_ag = st.text_input("Ajouter :")
    if st.button("➕"):
        if new_ag and new_ag not in liste_agents:
            liste_agents.append(new_ag)
            save_agents(liste_agents)
            st.rerun()
    del_ag = st.selectbox("Supprimer :", ["..."] + liste_agents)
    if st.button("❌"):
        if del_ag != "...":
            liste_agents.remove(del_ag)
            save_agents(liste_agents)
            st.rerun()

# MENU
options_menu = ["📊 Statistiques & Classement"]
if st.session_state.user_role == "Admin":
    options_menu.append("👥 Performance Formateurs")
    options_menu.append("🔑 Gestion des Accès")
options_menu.extend(["📉 Analyse Risque Yango", "📋 Inscription & Attente", "🎓 Évaluation Hebdomadaire", "👤 Dossiers Chauffeurs"])

# Force la navigation via session_state si un bouton a été cliqué
if 'nav_selection' not in st.session_state: st.session_state.nav_selection = options_menu[0]

menu = st.sidebar.radio("Menu Principal", options_menu, key="nav_radio", index=options_menu.index(st.session_state.nav_selection) if st.session_state.nav_selection in options_menu else 0)

# Synchronisation du menu si changement manuel
if menu != st.session_state.nav_selection:
    st.session_state.nav_selection = menu
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info("Application v4.3")

# ==============================================================================
# 1. STATISTIQUES & CLASSEMENT (INTERACTIF)
# ==============================================================================
if st.session_state.nav_selection == "📊 Statistiques & Classement":
    st.header("Analyse & Classement")
    
    if not df_chauffeurs.empty:
        nb_total = len(df_chauffeurs)
        nb_attente = len(df_chauffeurs[df_chauffeurs["Statut"] == "En attente"])
        nb_formés = len(df_chauffeurs[df_chauffeurs["Statut"] == "Formé"])
        
        m1, m2, m3 = st.columns(3)
        
        with m1:
            st.metric("👥 Total Flotte", nb_total)
            
        with m2:
            st.metric("⏳ En Attente", nb_attente)
            # --- LIEN INTERACTIF VERS ATTENTE ---
            if st.button("👉 Voir les candidats"):
                st.session_state.nav_selection = "📋 Inscription & Attente"
                st.rerun()
                
        with m3:
            st.metric("✅ Chauffeurs Formés", nb_formés)
            # --- LIEN INTERACTIF VERS DOSSIERS ---
            if st.button("👉 Voir les chauffeurs"):
                st.session_state.nav_selection = "👤 Dossiers Chauffeurs"
                st.rerun()
        
        st.markdown("---")
    
    if df_evals.empty:
        st.info("Aucune donnée d'évaluation.")
    else:
        # Code graphique (inchangé)
        col_d1, col_d2 = st.columns(2)
        start_date = col_d1.date_input("Du", datetime(2025, 1, 1))
        end_date = col_d2.date_input("Au", datetime.now())
        start_ts = pd.to_datetime(start_date); end_ts = pd.to_datetime(end_date)
        mask = (df_evals['Date_Eval'] >= start_ts) & (df_evals['Date_Eval'] <= end_ts)
        df_filtered = df_evals.loc[mask]
        
        if not df_filtered.empty:
            st.subheader("🏆 Top Performance")
            ranking = df_filtered.groupby("Nom")["Moyenne"].mean().reset_index().sort_values(by="Moyenne", ascending=False).reset_index(drop=True)
            ranking.index += 1
            for i, row in ranking.iterrows():
                medal = "🏅"
                if i == 1: medal = "🥇"
                elif i == 2: medal = "🥈" 
                elif i == 3: medal = "🥉"
                driver_info = df_chauffeurs[df_chauffeurs["Nom"] == row["Nom"]]
                cat_info = driver_info.iloc[0]["Categorie"] if not driver_info.empty else ""
                part_info = driver_info.iloc[0]["Partenaire"] if "Partenaire" in driver_info.columns and not driver_info.empty else ""
                c1, c2, c3 = st.columns([1, 4, 2])
                with c1: st.markdown(f"## {medal}")
                with c2: 
                    st.markdown(f"**{row['Nom']}**")
                    st.caption(f"Note Moyenne: {row['Moyenne']:.2f}/5 | {cat_info}")
                    if part_info: st.caption(f"🏢 {part_info}")
                with c3: st.button(f"📂 Voir Dossier", key=f"rank_{i}", on_click=go_to_dossier, args=(row['Nom'],))
                st.divider()
        else: st.warning("Pas de données sur cette période.")

# ==============================================================================
# GESTION DES ACCÈS
# ==============================================================================
elif st.session_state.nav_selection == "🔑 Gestion des Accès":
    st.header("Gestion des Utilisateurs & Droits")
    users_df = load_users()
    st.dataframe(users_df[["User", "Role"]], use_container_width=True)
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("➕ Ajouter un Utilisateur")
        with st.form("add_user"):
            new_u = st.text_input("Nom Utilisateur")
            new_p = st.text_input("Mot de Passe")
            new_r = st.selectbox("Rôle", ["Formateur", "Admin"])
            if st.form_submit_button("Créer le compte"):
                if new_u and new_p:
                    if new_u in users_df["User"].values: st.error("Existe déjà.")
                    else:
                        new_user = {"User": new_u, "Password": new_p, "Role": new_r}
                        users_df = pd.concat([users_df, pd.DataFrame([new_user])], ignore_index=True)
                        save_users(users_df)
                        st.success("Créé !")
                        st.rerun()
    with c2:
        st.subheader("❌ Supprimer")
        u_to_del = st.selectbox("Utilisateur", users_df["User"].tolist())
        if st.button("Supprimer définitivement"):
            if u_to_del == "admin" or u_to_del == st.session_state.username: st.error("Impossible.")
            else:
                users_df = users_df[users_df["User"] != u_to_del]
                save_users(users_df)
                st.success("Supprimé.")
                st.rerun()

# ==============================================================================
# PERFORMANCE FORMATEURS
# ==============================================================================
elif st.session_state.nav_selection == "👥 Performance Formateurs":
    st.header("Suivi des Agents & Formateurs")
    if df_chauffeurs.empty: st.warning("Aucun chauffeur.")
    else:
        stats_agents = []
        all_agents_in_db = list(set(df_chauffeurs["Agent_Formateur"].unique().tolist() + liste_agents))
        all_agents_in_db = [x for x in all_agents_in_db if str(x) != "" and str(x) != "nan"]
        for ag in all_agents_in_db:
            drivers_of_agent = df_chauffeurs[df_chauffeurs["Agent_Formateur"] == ag]
            nb_drivers = len(drivers_of_agent)
            noms_drivers = drivers_of_agent["Nom"].tolist()
            notes_agent = df_evals[df_evals["Nom"].isin(noms_drivers)]
            avg_note = notes_agent["Moyenne"].mean() if not notes_agent.empty else 0
            stats_agents.append({"Agent": ag, "Chauffeurs Formés": nb_drivers, "Note Moyenne Élèves": round(avg_note, 2)})
        df_stats = pd.DataFrame(stats_agents).sort_values(by="Chauffeurs Formés", ascending=False)
        st.dataframe(df_stats, use_container_width=True)
        c1, c2 = st.columns(2)
        with c1: 
            st.caption("Volume")
            st.bar_chart(df_stats.set_index("Agent")["Chauffeurs Formés"])
        with c2: 
            st.caption("Qualité")
            st.bar_chart(df_stats.set_index("Agent")["Note Moyenne Élèves"])

# ==============================================================================
# ANALYSE YANGO
# ==============================================================================
elif st.session_state.nav_selection == "📉 Analyse Risque Yango":
    st.header("Importation & Analyse Yango")
    c1, c2 = st.columns(2)
    with c1: partenaire_import = st.radio("Partenaire :", ["Sy Transport", "TNDF"], horizontal=True, key="rad_part_yango")
    with c2: 
        idx_def = liste_agents.index(st.session_state.username) if st.session_state.username in liste_agents else 0
        agent_import = st.selectbox("Agent Responsable :", liste_agents, index=idx_def, key="sel_ag_yango")
    uploaded_file = st.file_uploader("Importer CSV Yango", type=['csv'], key=f"uploader_{st.session_state.uploader_key}")
    if uploaded_file:
        try:
            df_yango = pd.read_csv(uploaded_file, sep=';')
            if 'Note' in df_yango.columns:
                df_yango['Note'] = df_yango['Note'].astype(str).str.replace(',', '.', regex=False)
                df_yango['Note'] = pd.to_numeric(df_yango['Note'], errors='coerce')
                if 'Priorité' in df_yango.columns: df_yango['Priorité'] = pd.to_numeric(df_yango['Priorité'], errors='coerce').fillna(0).astype(int)
                else: df_yango['Priorité'] = 0
                if 'Commandes terminées' in df_yango.columns: df_yango['Commandes terminées'] = pd.to_numeric(df_yango['Commandes terminées'], errors='coerce').fillna(0).astype(int)
                df_risque = df_yango[df_yango['Note'] < 4.5].copy()
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Importé", len(df_yango))
                c2.metric("Qualité Critique (< 4.5)", len(df_risque), delta_color="inverse")
                st.markdown("---")
                if not df_risque.empty:
                    st.dataframe(df_risque[['Nom complet', 'Numéro de téléphone', 'Note', 'Priorité', 'Commandes terminées', 'Statut']])
                    if st.button(f"📥 Importer (Agent: {agent_import})"):
                        count_added = 0
                        exist_t = df_chauffeurs['Telephone'].tolist(); exist_p = df_chauffeurs['Permis'].tolist()
                        for index, row in df_risque.iterrows():
                            nom_y = str(row['Nom complet']); tel_y = str(row['Numéro de téléphone']).strip(); permis_y = str(row['Permis de conduire']).strip(); note_y = row['Note']
                            if tel_y not in exist_t and permis_y not in exist_p:
                                new_id = len(df_chauffeurs) + 1 + count_added
                                obs = f"ALERTE YANGO: Note {note_y} (Qualité) | Priorité {row['Priorité']}"
                                new_entry = {
                                    "ID": new_id, "Nom": nom_y, "Telephone": tel_y, "Permis": permis_y, "Photo_Path": "", "Statut": "Formé", "Categorie": "Véhicule Personnel",
                                    "Partenaire": partenaire_import, "Agent_Formateur": agent_import, "Date_Inscription": datetime.now().strftime("%Y-%m-%d"),
                                    "Date_Validation": datetime.now().strftime("%Y-%m-%d"), "Experience_Type": "Autre", "Apps_VTC": "Yango", 
                                    "Langues": "", "Loisirs": "", "Sante": obs, "Documents_Path": "", "Sait_Lire_Ecrire": "Oui, couramment" 
                                }
                                df_chauffeurs = pd.concat([df_chauffeurs, pd.DataFrame([new_entry])], ignore_index=True)
                                if pd.notna(note_y):
                                    moy = float(note_y); tot = moy * 9
                                    new_ev = {"ID_Chauffeur": new_id, "Nom": nom_y, "Date_Eval": pd.to_datetime(datetime.now()), "Total": tot, "Moyenne": moy, "Commentaires": f"Import Yango ({note_y}/5)"}
                                    df_evals = pd.concat([df_evals, pd.DataFrame([new_ev])], ignore_index=True)
                                count_added += 1
                        save_data(df_chauffeurs, FILE_CHAUFFEURS); save_data(df_evals, FILE_EVALS)
                        st.session_state.uploader_key += 1
                        st.success(f"✅ {count_added} chauffeurs ajoutés !"); st.rerun()
                else: st.success("Aucun chauffeur en dessous de 4.5.")
        except Exception as e: st.error(f"Erreur : {e}")

# ==============================================================================
# 4. INSCRIPTION & ATTENTE
# ==============================================================================
elif st.session_state.nav_selection == "📋 Inscription & Attente":
    st.header("Gestion des Candidatures")
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("📝 Nouvelle Inscription")
        with st.form("add_candidate", clear_on_submit=True):
            cp, ca = st.columns(2)
            partenaire = cp.radio("Partenaire :", ["Sy Transport", "TNDF"], horizontal=True)
            idx_def = liste_agents.index(st.session_state.username) if st.session_state.username in liste_agents else 0
            agent = ca.selectbox("Agent Formateur :", liste_agents, index=idx_def)
            nom = st.text_input("Nom Complet"); tel = st.text_input("Téléphone"); permis = st.text_input("N° Permis"); photo = st.file_uploader("Photo", type=['jpg', 'png'])
            st.markdown("---")
            lire_ecrire = st.radio("Sait lire/écrire ?", ["Oui, couramment", "Moyen / Débrouillard", "Non / Analphabète"], horizontal=True)
            exp_type = st.radio("Expérience :", ["Taximan", "Chauffeur Particulier", "Débutant", "Autre"], horizontal=True)
            apps_str = ", ".join(st.multiselect("Apps connues :", ["Yango", "Heetch", "Kai", "Uber", "Indriver"]))
            langues = st.text_input("Langues"); sante = st.text_area("Santé / Obs"); docs_upload = st.file_uploader("Documents", accept_multiple_files=True)
            if st.form_submit_button("Enregistrer"):
                if not nom or not tel or not permis: st.warning("Champs manquants")
                elif tel in df_chauffeurs['Telephone'].tolist() or permis in df_chauffeurs['Permis'].tolist(): st.error("Doublon détecté")
                else:
                    p_path = ""
                    if photo:
                        p_path = os.path.join(IMG_FOLDER, f"{nom}_profil.png".replace(" ","_"))
                        with open(p_path, "wb") as f: f.write(photo.getbuffer())
                    d_path = ""
                    if docs_upload:
                        paths = []
                        for d in docs_upload:
                            sp = os.path.join(DOCS_FOLDER, f"{nom}_{d.name}".replace(" ","_"))
                            with open(sp, "wb") as f: f.write(d.getbuffer())
                            paths.append(sp)
                        d_path = ";".join(paths)
                    new_e = {
                        "ID": len(df_chauffeurs)+1, "Nom": nom, "Telephone": str(tel).strip(), "Permis": str(permis).strip(), "Photo_Path": p_path, 
                        "Statut": "En attente", "Categorie": "Non défini", "Partenaire": partenaire, "Agent_Formateur": agent,
                        "Date_Inscription": datetime.now().strftime("%Y-%m-%d"), "Date_Validation": "", "Experience_Type": exp_type, 
                        "Apps_VTC": apps_str, "Langues": langues, "Loisirs": "", "Sante": sante, "Documents_Path": d_path, "Sait_Lire_Ecrire": lire_ecrire 
                    }
                    df_chauffeurs = pd.concat([df_chauffeurs, pd.DataFrame([new_e])], ignore_index=True)
                    save_data(df_chauffeurs, FILE_CHAUFFEURS)
                    st.success(f"✅ Enregistré par {agent} !"); st.rerun()

    with col2:
        st.subheader("⏳ Liste d'Attente")
        attente = df_chauffeurs[df_chauffeurs["Statut"] == "En attente"]
        if not attente.empty:
            for i, row in attente.iterrows():
                with st.expander(f"{row['Nom']} ({row.get('Partenaire')})"):
                    st.caption(f"Inscrit par : {row.get('Agent_Formateur')}")
                    st.write(f"📞 {row['Telephone']}")
                    if "Non" in str(row['Sait_Lire_Ecrire']): st.error(f"⚠️ Lecture : {row['Sait_Lire_Ecrire']}")
                    else: st.success(f"📚 Lecture : {row['Sait_Lire_Ecrire']}")
                    if row['Sante']: st.info(f"Note: {row['Sante']}")
                    st.markdown("---")
                    cat = st.selectbox("Affectation :", ["Demande Véhicule", "Véhicule Personnel", "Chauffeur Propriétaire"], key=f"c_{row['ID']}_{i}")
                    if st.button("✅ Valider", key=f"b_{row['ID']}_{i}"):
                        df_chauffeurs.loc[df_chauffeurs["ID"] == row["ID"], "Statut"] = "Formé"
                        df_chauffeurs.loc[df_chauffeurs["ID"] == row["ID"], "Categorie"] = cat
                        df_chauffeurs.loc[df_chauffeurs["ID"] == row["ID"], "Date_Validation"] = datetime.now().strftime("%Y-%m-%d")
                        save_data(df_chauffeurs, FILE_CHAUFFEURS); st.success("Validé !"); st.rerun()
        else: st.info("Aucun candidat.")

# ==============================================================================
# 5. ÉVALUATION HEBDOMADAIRE
# ==============================================================================
elif st.session_state.nav_selection == "🎓 Évaluation Hebdomadaire":
    st.header("Saisie des Notes")
    formés = df_chauffeurs[df_chauffeurs["Statut"] == "Formé"]
    if not formés.empty:
        ch = st.selectbox("Chauffeur", formés["Nom"].tolist())
        dat = formés[formés["Nom"] == ch].iloc[0]
        st.info(f"Profil : {dat['Categorie']} | 🏢 {dat.get('Partenaire')} | Tél : {dat['Telephone']}")
        with st.form("eval_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            secu = c1.slider("Sécurité", 0, 5, 5); outils = c1.slider("Appli", 0, 5, 4); client = c1.slider("Relation", 0, 5, 5)
            pres = c2.slider("Présentation", 0, 5, 5); auto = c2.slider("Autonomie", 0, 5, 5); ponct = c2.slider("Ponctualité", 0, 5, 5)
            geo = c3.slider("Zone", 0, 5, 5); mat = c3.slider("Véhicule", 0, 5, 5); react = c3.slider("Imprévus", 0, 5, 5)
            com = st.text_area("Commentaire"); dt = st.date_input("Date", datetime.now())
            if st.form_submit_button("Enregistrer"):
                tot = secu+outils+client+pres+auto+ponct+geo+mat+react
                new_eval = {"ID_Chauffeur": dat["ID"], "Nom": ch, "Date_Eval": pd.to_datetime(dt), "Total": tot, "Moyenne": round(tot/9, 2), "Commentaires": com}
                df_evals = pd.concat([df_evals, pd.DataFrame([new_eval])], ignore_index=True)
                save_data(df_evals, FILE_EVALS); st.success(f"Note {round(tot/9, 2)}/5 enregistrée !"); st.rerun()
    else: st.warning("Aucun chauffeur formé.")

# ==============================================================================
# 6. DOSSIERS CHAUFFEURS
# ==============================================================================
elif st.session_state.nav_selection == "👤 Dossiers Chauffeurs":
    st.header("Gestion des Dossiers")
    with st.expander("📅 Recherche Avancée"):
        col_list1, col_list2 = st.columns(2)
        d_form_start = col_list1.date_input("Du :", datetime(2025, 1, 1))
        d_form_end = col_list2.date_input("Au :", datetime.now())
        filter_active = st.checkbox("Filtrer")
    
    all_drivers = df_chauffeurs.copy()
    if filter_active:
        all_drivers["Date_Validation"] = pd.to_datetime(all_drivers["Date_Validation"], errors='coerce')
        mask = (all_drivers['Date_Validation'] >= pd.to_datetime(d_form_start)) & (all_drivers['Date_Validation'] <= pd.to_datetime(d_form_end))
        all_drivers = all_drivers.loc[mask]
        st.info(f"{len(all_drivers)} chauffeurs trouvés.")
    
    noms_list = all_drivers["Nom"].tolist()
    if noms_list:
        st.markdown("---")
        idx = noms_list.index(st.session_state.selected_driver) if st.session_state.selected_driver in noms_list else 0
        sel = st.selectbox("Rechercher :", noms_list, index=idx)
        st.session_state.selected_driver = sel
        drv = df_chauffeurs[df_chauffeurs["Nom"] == sel].iloc[0]
        drv_id = drv["ID"]
        
        c_a, c_b = st.columns([1, 2])
        with c_a:
            if os.path.exists(str(drv.get("Photo_Path"))): st.image(str(drv.get("Photo_Path")), width=250)
            else: st.info("🚫 Pas de photo")
            st.markdown(f"**TYPE : {drv['Categorie'].upper()}**")
        with c_b:
            p_disp = drv.get("Partenaire", "Non précisé")
            if p_disp == "Sy Transport": st.caption("🔵 PARTENAIRE : SY TRANSPORT")
            elif p_disp == "TNDF": st.caption("🟠 PARTENAIRE : TNDF")
            else: st.caption(f"⚪ PARTENAIRE : {p_disp}")
            st.markdown(f"# {drv['Nom']}")
            st.info(f"👮 Formé par : **{drv.get('Agent_Formateur', 'Inconnu')}**")
            
            edit_mode = st.toggle("✏️ Modifier", key="toggle_edit")
            tab1, tab2, tab3 = st.tabs(["Infos", "Docs", "Notes"])
            
            with tab1:
                if edit_mode:
                    with st.form("edit_form"):
                        ce1, ce2 = st.columns(2)
                        np = ce1.selectbox("Partenaire", ["Sy Transport", "TNDF"], index=0)
                        na = ce2.selectbox("Agent", liste_agents)
                        nt = st.text_input("Tél", value=drv['Telephone']); nperm = st.text_input("Permis", value=drv['Permis'])
                        nl = st.selectbox("Lecture", ["Oui, couramment", "Moyen / Débrouillard", "Non / Analphabète"])
                        nlang = st.text_input("Langues", value=drv['Langues']); nsante = st.text_area("Santé", value=drv['Sante'])
                        if st.form_submit_button("💾 Sauvegarder"):
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Telephone"] = nt
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Permis"] = nperm
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Sait_Lire_Ecrire"] = nl
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Langues"] = nlang
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Sante"] = nsante
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Partenaire"] = np
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Agent_Formateur"] = na
                            save_data(df_chauffeurs, FILE_CHAUFFEURS); st.success("Mis à jour !"); st.rerun()
                    
                    st.markdown("---")
                    if st.session_state.user_role == "Admin":
                        st.error("Zone Danger")
                        if st.button("🗑️ SUPPRIMER", type="primary"):
                            df_chauffeurs = df_chauffeurs[df_chauffeurs["ID"] != drv_id]
                            save_data(df_chauffeurs, FILE_CHAUFFEURS)
                            st.session_state.selected_driver = None; st.success("Supprimé."); st.rerun()
                    else: st.warning("Seul l'Admin peut supprimer.")
                else:
                    st.write(f"**📞 Tél:** {drv['Telephone']} | **🚗 Permis:** {drv['Permis']}")
                    if "Non" in str(drv['Sait_Lire_Ecrire']): st.error(f"**📚 Lecture :** {drv['Sait_Lire_Ecrire']}")
                    else: st.success(f"**📚 Lecture :** {drv['Sait_Lire_Ecrire']}")
                    st.write(f"**📱 Apps:** {drv['Apps_VTC']} | **🗣️ Langues:** {drv['Langues']}")
                    if drv['Sante']: st.warning(f"**Note:** {drv['Sante']}")

            with tab2:
                if edit_mode:
                    new_docs = st.file_uploader("Ajouter docs", accept_multiple_files=True, key="up_doc_tab2")
                    if st.button("💾 Ajouter"):
                        if new_docs:
                            cp = str(drv["Documents_Path"]) if pd.notna(drv["Documents_Path"]) else ""
                            paths = []
                            for d in new_docs:
                                sp = os.path.join(DOCS_FOLDER, f"{drv['Nom']}_{d.name}".replace(" ","_"))
                                with open(sp, "wb") as f: f.write(d.getbuffer())
                                paths.append(sp)
                            fp = cp + ";" + ";".join(paths) if cp else ";".join(paths)
                            df_chauffeurs.loc[df_chauffeurs["ID"] == drv_id, "Documents_Path"] = fp
                            save_data(df_chauffeurs, FILE_CHAUFFEURS); st.success("Ajouté !"); st.rerun()
                if pd.notna(drv["Documents_Path"]) and len(str(drv["Documents_Path"])) > 1:
                    for d in str(drv["Documents_Path"]).split(";"):
                        if os.path.exists(d):
                            with open(d, "rb") as f: st.download_button(f"📥 {os.path.basename(d)}", f, file_name=os.path.basename(d))
                else: st.info("Aucun document.")

            with tab3:
                full_hist = df_evals[df_evals["Nom"] == sel].sort_values(by="Date_Eval", ascending=True)
                if not full_hist.empty:
                    st.metric("Moyenne", f"{full_hist['Moyenne'].mean():.2f} / 5")
                    st.line_chart(full_hist.set_index("Date_Eval")[["Moyenne"]])
                    st.dataframe(full_hist.sort_values(by="Date_Eval", ascending=False)[["Date_Eval", "Moyenne", "Commentaires"]], use_container_width=True)
                else: st.info("Pas encore noté.")
    else: st.warning("Aucun résultat.")