#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STAR AUTO - Interface graphique complète
Devis, Factures, Clients, Véhicules, Stocks, Paramètres
"""

from tkinter import *
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime, timedelta
import database as db
from database import TYPES_VEHICULES, TYPE_MAP

COULEURS = {
    "fond": "#1a1a2e",
    "header": "#0f3460",
    "accent": "#e94560",
    "secondaire": "#16213e",
    "succes": "#2ecc71",
    "alerte": "#e74c3c",
}


class StarAutoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("STAR AUTO - Logiciel de Facturation")
        self.root.geometry("1400x800")
        self.root.configure(bg=COULEURS["fond"])

        db.init_db()
        self._style()
        self._interface()

    def _style(self):
        s = ttk.Style()
        s.theme_use('clam')
        s.configure('TNotebook', background=COULEURS["secondaire"], borderwidth=0)
        s.configure('TNotebook.Tab', background=COULEURS["header"], foreground='white',
                    padding=[15, 8], font=('Arial', 10, 'bold'))
        s.map('TNotebook.Tab', background=[('selected', COULEURS["accent"])])
        s.configure('TLabel', background=COULEURS["secondaire"], foreground='white', font=('Arial', 10))
        s.configure('TButton', font=('Arial', 9, 'bold'), padding=5)
        s.configure('TEntry', font=('Arial', 10))
        s.configure('TFrame', background=COULEURS["secondaire"])
        s.configure('TLabelframe', background=COULEURS["secondaire"])
        s.configure('TLabelframe.Label', background=COULEURS["secondaire"], foreground='white',
                    font=('Arial', 10, 'bold'))

    def _interface(self):
        # Header
        header = Frame(self.root, bg=COULEURS["header"], height=70)
        header.pack(fill=X)
        header.pack_propagate(False)
        Label(header, text="STAR AUTO", fg=COULEURS["accent"], bg=COULEURS["header"],
              font=('Arial', 28, 'bold')).pack(side=LEFT, padx=20, pady=15)
        Label(header, text="Nettoyage auto  |  Devis • Factures • Stocks",
              fg="white", bg=COULEURS["header"], font=('Arial', 11)).pack(side=LEFT, padx=10, pady=15)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self._onglet_clients()
        self._onglet_devis()
        self._onglet_factures()
        self._onglet_stocks()
        self._onglet_parametres()

    # ========================================================
    # CLIENTS & VÉHICULES
    # ========================================================

    def _onglet_clients(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Clients & Véhicules")

        paned = ttk.PanedWindow(tab, orient=HORIZONTAL)
        paned.pack(fill=BOTH, expand=True, padx=5, pady=5)

        left = ttk.Frame(paned)
        paned.add(left, weight=1)
        btns = ttk.Frame(left)
        btns.pack(fill=X, pady=5)
        ttk.Button(btns, text="＋ Nouveau", command=self._client_nouveau).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="✎ Modifier", command=self._client_modifier).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="🗑 Supprimer", command=self._client_supprimer).pack(side=LEFT, padx=2)

        self.tv_clients = ttk.Treeview(left, columns=("nom", "tel", "ville"), show="headings")
        for col, txt, w in [("nom", "Nom", 200), ("tel", "Téléphone", 120), ("ville", "Ville", 150)]:
            self.tv_clients.heading(col, text=txt)
            self.tv_clients.column(col, width=w)
        self.tv_clients.pack(fill=BOTH, expand=True, padx=5, pady=5)
        self.tv_clients.bind("<<TreeviewSelect>>", self._client_select)

        right = ttk.Frame(paned)
        paned.add(right, weight=1)
        vbtns = ttk.Frame(right)
        vbtns.pack(fill=X, pady=5)
        ttk.Label(vbtns, text="Véhicules", font=('Arial', 11, 'bold')).pack(side=LEFT)
        ttk.Button(vbtns, text="＋ Véhicule", command=self._vehicule_nouveau).pack(side=RIGHT, padx=2)

        self.tv_vehicules = ttk.Treeview(right, columns=("immat", "marque", "modele", "type"), show="headings")
        for col, txt, w in [("immat", "Immat.", 120), ("marque", "Marque", 100),
                             ("modele", "Modèle", 150), ("type", "Type", 200)]:
            self.tv_vehicules.heading(col, text=txt)
            self.tv_vehicules.column(col, width=w)
        self.tv_vehicules.pack(fill=BOTH, expand=True, padx=5, pady=5)

        self._clients_charger()

    def _clients_charger(self):
        for i in self.tv_clients.get_children():
            self.tv_clients.delete(i)
        conn = db.get_db()
        for r in conn.execute("SELECT * FROM clients ORDER BY nom"):
            nom = f"{r['prenom']} {r['nom']}".strip()
            self.tv_clients.insert("", END, iid=r["id"], values=(nom, r["telephone"], r["ville"]))
        conn.close()

    def _client_select(self, event=None):
        for i in self.tv_vehicules.get_children():
            self.tv_vehicules.delete(i)
        sel = self.tv_clients.selection()
        if not sel:
            return
        conn = db.get_db()
        for r in conn.execute("SELECT * FROM vehicules WHERE client_id=?", (int(sel[0]),)):
            self.tv_vehicules.insert("", END, iid=r["id"],
                values=(r["immatriculation"], r["marque"], r["modele"], r["type_vehicule"]))
        conn.close()

    def _client_nouveau(self):
        self._client_dialog(None)

    def _client_modifier(self):
        sel = self.tv_clients.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un client")
            return
        self._client_dialog(int(sel[0]))

    def _client_supprimer(self):
        sel = self.tv_clients.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un client")
            return
        if messagebox.askyesno("Confirmation", "Supprimer ce client et ses véhicules ?"):
            cid = int(sel[0])
            conn = db.get_db()
            conn.execute("DELETE FROM vehicules WHERE client_id=?", (cid,))
            conn.execute("DELETE FROM clients WHERE id=?", (cid,))
            conn.commit()
            conn.close()
            self._clients_charger()

    def _client_dialog(self, cid):
        dlg = Toplevel(self.root)
        dlg.title("Client")
        dlg.geometry("400x380")
        dlg.configure(bg=COULEURS["secondaire"])
        dlg.transient(self.root)
        dlg.grab_set()

        frame = ttk.Frame(dlg, padding=20)
        frame.pack(fill=BOTH, expand=True)

        champs = [("nom", "Nom *"), ("prenom", "Prénom"), ("adresse", "Adresse"),
                  ("code_postal", "Code postal"), ("ville", "Ville"),
                  ("telephone", "Téléphone"), ("email", "Email")]
        entries = {}
        data = {}
        if cid:
            conn = db.get_db()
            row = conn.execute("SELECT * FROM clients WHERE id=?", (cid,)).fetchone()
            data = dict(row) if row else {}
            conn.close()

        for i, (champ, label) in enumerate(champs):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=W, pady=4)
            e = ttk.Entry(frame, width=30)
            e.grid(row=i, column=1, pady=4, padx=5)
            if data.get(champ):
                e.insert(0, data[champ])
            entries[champ] = e

        def save():
            if not entries["nom"].get().strip():
                messagebox.showwarning("Erreur", "Nom obligatoire")
                return
            vals = [entries[c].get() for c, _ in champs]
            conn = db.get_db()
            if cid:
                conn.execute("UPDATE clients SET nom=?,prenom=?,adresse=?,code_postal=?,ville=?,telephone=?,email=? WHERE id=?",
                    (*vals, cid))
            else:
                conn.execute("INSERT INTO clients (nom,prenom,adresse,code_postal,ville,telephone,email) VALUES (?,?,?,?,?,?,?)", vals)
            conn.commit()
            conn.close()
            self._clients_charger()
            dlg.destroy()

        ttk.Button(frame, text="Enregistrer", command=save).grid(row=len(champs), column=0, columnspan=2, pady=15)

    def _vehicule_nouveau(self):
        sel = self.tv_clients.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un client d'abord")
            return
        self._vehicule_dialog(int(sel[0]))

    def _vehicule_dialog(self, cid):
        dlg = Toplevel(self.root)
        dlg.title("Nouveau Véhicule")
        dlg.geometry("350x260")
        dlg.configure(bg=COULEURS["secondaire"])
        dlg.transient(self.root)
        dlg.grab_set()

        frame = ttk.Frame(dlg, padding=20)
        frame.pack(fill=BOTH, expand=True)

        ttk.Label(frame, text="Immatriculation").grid(row=0, column=0, sticky=W, pady=5)
        e_immat = ttk.Entry(frame, width=25)
        e_immat.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(frame, text="Marque").grid(row=1, column=0, sticky=W, pady=5)
        e_marque = ttk.Entry(frame, width=25)
        e_marque.grid(row=1, column=1, pady=5, padx=5)

        ttk.Label(frame, text="Modèle").grid(row=2, column=0, sticky=W, pady=5)
        e_modele = ttk.Entry(frame, width=25)
        e_modele.grid(row=2, column=1, pady=5, padx=5)

        ttk.Label(frame, text="Type").grid(row=3, column=0, sticky=W, pady=5)
        combo = ttk.Combobox(frame, values=TYPES_VEHICULES, width=22, state="readonly")
        combo.grid(row=3, column=1, pady=5, padx=5)
        combo.set("Citadine")

        def save():
            conn = db.get_db()
            conn.execute("INSERT INTO vehicules (client_id,immatriculation,marque,modele,type_vehicule) VALUES (?,?,?,?,?)",
                (cid, e_immat.get(), e_marque.get(), e_modele.get(), combo.get()))
            conn.commit()
            conn.close()
            self._client_select()
            dlg.destroy()

        ttk.Button(frame, text="Enregistrer", command=save).grid(row=4, column=0, columnspan=2, pady=15)

    # ========================================================
    # DEVIS
    # ========================================================

    def _onglet_devis(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Devis")

        btns = ttk.Frame(tab)
        btns.pack(fill=X, pady=5, padx=5)
        ttk.Button(btns, text="＋ Nouveau Devis", command=self._devis_nouveau).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="✎ Modifier", command=self._devis_modifier).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="✅ → Facture", command=self._devis_vers_facture).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="🖨 Imprimer", command=self._devis_imprimer).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="🗑 Supprimer", command=self._devis_supprimer).pack(side=LEFT, padx=2)

        self.tv_devis = ttk.Treeview(tab, columns=("numero", "client", "date", "total", "statut"), show="headings")
        for col, txt, w in [("numero", "N° Devis", 120), ("client", "Client", 200),
                             ("date", "Date", 100), ("total", "Total HT", 100), ("statut", "Statut", 100)]:
            self.tv_devis.heading(col, text=txt)
            self.tv_devis.column(col, width=w)
        self.tv_devis.pack(fill=BOTH, expand=True, padx=5, pady=5)

        self._devis_charger()

    def _devis_charger(self):
        for i in self.tv_devis.get_children():
            self.tv_devis.delete(i)
        conn = db.get_db()
        query = """
            SELECT d.*, c.nom, c.prenom,
                   (SELECT COALESCE(SUM(total),0) FROM devis_lignes WHERE devis_id=d.id) as total
            FROM devis d LEFT JOIN clients c ON d.client_id=c.id
            ORDER BY d.date_devis DESC
        """
        for r in conn.execute(query):
            client = f"{r['prenom']} {r['nom']}".strip() or "—"
            self.tv_devis.insert("", END, iid=r["id"],
                values=(r["numero"], client, r["date_devis"], f"{r['total']:.2f} €", r["statut"]))
        conn.close()

    def _devis_nouveau(self):
        self._devis_dialog(None)

    def _devis_modifier(self):
        sel = self.tv_devis.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un devis")
            return
        self._devis_dialog(int(sel[0]))

    def _devis_supprimer(self):
        sel = self.tv_devis.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un devis")
            return
        if messagebox.askyesno("Confirmation", "Supprimer ce devis ?"):
            did = int(sel[0])
            conn = db.get_db()
            conn.execute("DELETE FROM devis_lignes WHERE devis_id=?", (did,))
            conn.execute("DELETE FROM devis WHERE id=?", (did,))
            conn.commit()
            conn.close()
            self._devis_charger()

    def _devis_dialog(self, did):
        dlg = Toplevel(self.root)
        dlg.title("Devis")
        dlg.geometry("900x650")
        dlg.configure(bg=COULEURS["secondaire"])
        dlg.transient(self.root)
        dlg.grab_set()

        # Charger données existantes
        devis_data = {}
        lignes_existantes = []
        if did:
            conn = db.get_db()
            row = conn.execute("SELECT * FROM devis WHERE id=?", (did,)).fetchone()
            devis_data = dict(row) if row else {}
            lignes_existantes = [dict(r) for r in conn.execute(
                "SELECT * FROM devis_lignes WHERE devis_id=?", (did,)).fetchall()]
            conn.close()

        main = ttk.Frame(dlg, padding=10)
        main.pack(fill=BOTH, expand=True)

        # --- Client & Véhicule ---
        info_frame = ttk.LabelFrame(main, text="Client && Véhicule", padding=10)
        info_frame.pack(fill=X, pady=5)

        ttk.Label(info_frame, text="Client :").grid(row=0, column=0, sticky=W, pady=3)
        combo_client = ttk.Combobox(info_frame, width=45, state="readonly")
        combo_client.grid(row=0, column=1, pady=3, padx=5)

        ttk.Label(info_frame, text="Véhicule :").grid(row=1, column=0, sticky=W, pady=3)
        combo_veh = ttk.Combobox(info_frame, width=45, state="readonly")
        combo_veh.grid(row=1, column=1, pady=3, padx=5)

        # Charger clients
        conn = db.get_db()
        clients = [(r["id"], f"{r['prenom']} {r['nom']}".strip()) for r in conn.execute("SELECT * FROM clients ORDER BY nom")]
        conn.close()
        self._clients_map = dict(clients)
        combo_client["values"] = [n for _, n in clients]

        if devis_data.get("client_id"):
            for cid, nom in clients:
                if cid == devis_data["client_id"]:
                    combo_client.set(nom)
                    self._devis_charger_vehicules(combo_client, combo_veh, cid, devis_data.get("vehicule_id"))
                    break

        combo_client.bind("<<ComboboxSelected>>", lambda e: self._devis_charger_vehicules(combo_client, combo_veh, None, None))

        # --- Lignes ---
        lines_frame = ttk.LabelFrame(main, text="Prestations", padding=10)
        lines_frame.pack(fill=BOTH, expand=True, pady=5)

        # Formulaire ajout
        add_frame = ttk.Frame(lines_frame)
        add_frame.pack(fill=X, pady=5)

        ttk.Label(add_frame, text="Formule :").pack(side=LEFT, padx=5)
        combo_formule = ttk.Combobox(add_frame, width=25, state="readonly")
        combo_formule.pack(side=LEFT, padx=5)

        ttk.Label(add_frame, text="Type véh. :").pack(side=LEFT, padx=5)
        combo_type = ttk.Combobox(add_frame, values=TYPES_VEHICULES, width=20, state="readonly")
        combo_type.pack(side=LEFT, padx=5)
        combo_type.set("Citadine")

        ttk.Label(add_frame, text="Qté :").pack(side=LEFT, padx=5)
        entry_qte = ttk.Entry(add_frame, width=5)
        entry_qte.pack(side=LEFT, padx=5)
        entry_qte.insert(0, "1")

        # Charger formules
        conn = db.get_db()
        formules = [(r["id"], r["nom"]) for r in conn.execute("SELECT * FROM formules ORDER BY nom")]
        conn.close()
        self._formules_map = dict(formules)
        combo_formule["values"] = [n for _, n in formules]

        self._lignes_temp = []
        tv_lignes = ttk.Treeview(lines_frame, columns=("designation", "type", "qte", "pu", "total"), show="headings", height=8)
        for col, txt, w in [("designation", "Désignation", 300), ("type", "Type", 150),
                             ("qte", "Qté", 50), ("pu", "P.U.", 80), ("total", "Total", 80)]:
            tv_lignes.heading(col, text=txt)
            tv_lignes.column(col, width=w)
        tv_lignes.pack(fill=BOTH, expand=True, pady=5)

        def ajouter_ligne():
            fnom = combo_formule.get()
            if not fnom:
                messagebox.showwarning("Attention", "Sélectionnez une formule")
                return
            fid = self._formules_map[fnom]
            type_veh = combo_type.get()
            try:
                qte = int(entry_qte.get() or 1)
            except:
                qte = 1

            conn = db.get_db()
            frow = conn.execute("SELECT * FROM formules WHERE id=?", (fid,)).fetchone()
            conn.close()

            cle_type = TYPE_MAP.get(type_veh, "citadine")
            pu = frow[f"tarif_{cle_type}"] or 0
            designation = f"{frow['nom']} - {type_veh}"
            total = qte * pu

            tv_lignes.insert("", END, values=(designation, type_veh, qte, f"{pu:.2f} €", f"{total:.2f} €"))
            self._lignes_temp.append({
                "formule_id": fid, "designation": designation,
                "quantite": qte, "prix_unitaire": pu
            })

        ttk.Button(add_frame, text="＋ Ajouter", command=ajouter_ligne).pack(side=LEFT, padx=5)

        # Charger lignes existantes
        for l in lignes_existantes:
            tv_lignes.insert("", END, values=(
                l["designation"], "", l["quantite"],
                f"{l['prix_unitaire']:.2f} €", f"{l['total']:.2f} €"))
            self._lignes_temp.append({
                "formule_id": l["formule_id"], "designation": l["designation"],
                "quantite": l["quantite"], "prix_unitaire": l["prix_unitaire"]
            })

        # Notes
        notes_frame = ttk.Frame(main)
        notes_frame.pack(fill=X, pady=5)
        ttk.Label(notes_frame, text="Notes :").pack(side=LEFT)
        entry_notes = ttk.Entry(notes_frame, width=70)
        entry_notes.pack(side=LEFT, padx=5, fill=X, expand=True)
        if devis_data.get("notes"):
            entry_notes.insert(0, devis_data["notes"])

        # Boutons
        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=X, pady=10)

        def save():
            cnom = combo_client.get()
            if not cnom:
                messagebox.showwarning("Attention", "Sélectionnez un client")
                return
            if not self._lignes_temp:
                messagebox.showwarning("Attention", "Ajoutez au moins une prestation")
                return
            cid = self._clients_map[cnom]
            vid = None
            vnom = combo_veh.get()
            if vnom and hasattr(combo_veh, 'veh_map'):
                vid = combo_veh.veh_map.get(vnom)

            conn = db.get_db()
            if did:
                conn.execute("UPDATE devis SET client_id=?, vehicule_id=?, notes=? WHERE id=?",
                    (cid, vid, entry_notes.get(), did))
                conn.execute("DELETE FROM devis_lignes WHERE devis_id=?", (did,))
                target = did
            else:
                numero = db.generer_numero_devis()
                cur = conn.execute(
                    "INSERT INTO devis (numero, client_id, vehicule_id, date_devis, date_validite, notes) VALUES (?,?,?,?,?,?)",
                    (numero, cid, vid, str(date.today()), str(date.today() + timedelta(days=30)), entry_notes.get()))
                target = cur.lastrowid

            for l in self._lignes_temp:
                total = l["quantite"] * l["prix_unitaire"]
                conn.execute(
                    "INSERT INTO devis_lignes (devis_id, formule_id, designation, quantite, prix_unitaire, total) VALUES (?,?,?,?,?,?)",
                    (target, l["formule_id"], l["designation"], l["quantite"], l["prix_unitaire"], total))
            conn.commit()
            conn.close()
            self._devis_charger()
            dlg.destroy()
            messagebox.showinfo("Succès", "Devis enregistré !")

        ttk.Button(btn_frame, text="Annuler", command=dlg.destroy).pack(side=RIGHT, padx=5)
        ttk.Button(btn_frame, text="Enregistrer", command=save).pack(side=RIGHT, padx=5)

    def _devis_charger_vehicules(self, combo_client, combo_veh, cid_forcé, vid_forcé):
        cnom = combo_client.get()
        if not cnom and not cid_forcé:
            combo_veh["values"] = []
            return
        cid = cid_forcé or self._clients_map.get(cnom)
        if not cid:
            return
        conn = db.get_db()
        vehicules = [(r["id"], f"{r['marque']} {r['modele']} ({r['immatriculation']})".strip())
                     for r in conn.execute("SELECT * FROM vehicules WHERE client_id=?", (cid,))]
        conn.close()
        combo_veh.veh_map = dict(vehicules)
        combo_veh["values"] = [n for _, n in vehicules]
        if vid_forcé:
            for vid, nom in vehicules:
                if vid == vid_forcé:
                    combo_veh.set(nom)
                    break

    def _devis_vers_facture(self):
        sel = self.tv_devis.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un devis")
            return
        did = int(sel[0])

        conn = db.get_db()
        devis = conn.execute("SELECT * FROM devis WHERE id=?", (did,)).fetchone()
        if not devis:
            conn.close()
            return
        # Vérifier si déjà facturé
        existing = conn.execute("SELECT id FROM factures WHERE devis_id=?", (did,)).fetchone()
        if existing:
            conn.close()
            messagebox.showwarning("Attention", "Ce devis a déjà été facturé")
            return
        lignes = conn.execute("SELECT * FROM devis_lignes WHERE devis_id=?", (did,)).fetchall()
        conn.close()

        if messagebox.askyesno("Confirmation", f"Transformer le devis {devis['numero']} en facture ?"):
            numero_facture = db.generer_numero_facture()
            conn = db.get_db()
            cur = conn.execute(
                "INSERT INTO factures (numero, devis_id, client_id, date_facture, date_echeance, notes) VALUES (?,?,?,?,?,?)",
                (numero_facture, did, devis["client_id"], str(date.today()),
                 str(date.today() + timedelta(days=30)), devis["notes"] or ""))
            fid = cur.lastrowid
            for l in lignes:
                conn.execute(
                    "INSERT INTO facture_lignes (facture_id, designation, quantite, prix_unitaire, total) VALUES (?,?,?,?,?)",
                    (fid, l["designation"], l["quantite"], l["prix_unitaire"], l["total"]))
            # Marquer le devis comme facturé
            conn.execute("UPDATE devis SET statut='facture' WHERE id=?", (did,))
            conn.commit()
            conn.close()
            self._devis_charger()
            self._factures_charger()
            messagebox.showinfo("Succès", f"Facture {numero_facture} créée !")

    def _devis_imprimer(self):
        sel = self.tv_devis.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un devis")
            return
        did = int(sel[0])
        self._imprimer_document("devis", did)

    # ========================================================
    # FACTURES
    # ========================================================

    def _onglet_factures(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Factures")

        btns = ttk.Frame(tab)
        btns.pack(fill=X, pady=5, padx=5)
        ttk.Button(btns, text="＋ Nouvelle Facture", command=self._facture_nouvelle).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="✎ Modifier", command=self._facture_modifier).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="🖨 Imprimer", command=self._facture_imprimer).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="🗑 Supprimer", command=self._facture_supprimer).pack(side=LEFT, padx=2)

        self.tv_factures = ttk.Treeview(tab, columns=("numero", "client", "date", "total", "statut"), show="headings")
        for col, txt, w in [("numero", "N° Facture", 120), ("client", "Client", 200),
                             ("date", "Date", 100), ("total", "Total HT", 100), ("statut", "Statut", 100)]:
            self.tv_factures.heading(col, text=txt)
            self.tv_factures.column(col, width=w)
        self.tv_factures.pack(fill=BOTH, expand=True, padx=5, pady=5)

        self._factures_charger()

    def _factures_charger(self):
        for i in self.tv_factures.get_children():
            self.tv_factures.delete(i)
        conn = db.get_db()
        query = """
            SELECT f.*, c.nom, c.prenom,
                   (SELECT COALESCE(SUM(total),0) FROM facture_lignes WHERE facture_id=f.id) as total
            FROM factures f LEFT JOIN clients c ON f.client_id=c.id
            ORDER BY f.date_facture DESC
        """
        for r in conn.execute(query):
            client = f"{r['prenom']} {r['nom']}".strip() or "—"
            self.tv_factures.insert("", END, iid=r["id"],
                values=(r["numero"], client, r["date_facture"], f"{r['total']:.2f} €", r["statut"]))
        conn.close()

    def _facture_nouvelle(self):
        self._facture_dialog(None)

    def _facture_modifier(self):
        sel = self.tv_factures.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez une facture")
            return
        self._facture_dialog(int(sel[0]))

    def _facture_supprimer(self):
        sel = self.tv_factures.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez une facture")
            return
        if messagebox.askyesno("Confirmation", "Supprimer cette facture ?"):
            fid = int(sel[0])
            conn = db.get_db()
            conn.execute("DELETE FROM facture_lignes WHERE facture_id=?", (fid,))
            conn.execute("DELETE FROM factures WHERE id=?", (fid,))
            conn.commit()
            conn.close()
            self._factures_charger()

    def _facture_imprimer(self):
        sel = self.tv_factures.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez une facture")
            return
        self._imprimer_document("facture", int(sel[0]))

    def _facture_dialog(self, fid):
        # Similaire au dialog devis mais pour facture
        # Pour simplifier, on redirige vers la création depuis devis
        messagebox.showinfo("Info", "Créez une facture depuis un devis (onglet Devis → ✅ → Facture)\nou créez une nouvelle facture manuellement.")
        self._facture_dialog_manuel()

    def _facture_dialog_manuel(self):
        dlg = Toplevel(self.root)
        dlg.title("Nouvelle Facture")
        dlg.geometry("900x650")
        dlg.configure(bg=COULEURS["secondaire"])
        dlg.transient(self.root)
        dlg.grab_set()

        main = ttk.Frame(dlg, padding=10)
        main.pack(fill=BOTH, expand=True)

        # Client
        info_frame = ttk.LabelFrame(main, text="Client", padding=10)
        info_frame.pack(fill=X, pady=5)
        ttk.Label(info_frame, text="Client :").grid(row=0, column=0, sticky=W, pady=3)
        combo_client = ttk.Combobox(info_frame, width=45, state="readonly")
        combo_client.grid(row=0, column=1, pady=3, padx=5)

        conn = db.get_db()
        clients = [(r["id"], f"{r['prenom']} {r['nom']}".strip()) for r in conn.execute("SELECT * FROM clients ORDER BY nom")]
        conn.close()
        clients_map = dict(clients)
        combo_client["values"] = [n for _, n in clients]

        # Lignes ( libre )
        lines_frame = ttk.LabelFrame(main, text="Prestations", padding=10)
        lines_frame.pack(fill=BOTH, expand=True, pady=5)

        add_frame = ttk.Frame(lines_frame)
        add_frame.pack(fill=X, pady=5)
        ttk.Label(add_frame, text="Désignation :").pack(side=LEFT, padx=5)
        entry_desc = ttk.Entry(add_frame, width=40)
        entry_desc.pack(side=LEFT, padx=5)
        ttk.Label(add_frame, text="Qté :").pack(side=LEFT, padx=5)
        entry_qte = ttk.Entry(add_frame, width=5)
        entry_qte.pack(side=LEFT, padx=5)
        entry_qte.insert(0, "1")
        ttk.Label(add_frame, text="P.U. :").pack(side=LEFT, padx=5)
        entry_pu = ttk.Entry(add_frame, width=10)
        entry_pu.pack(side=LEFT, padx=5)

        lignes_temp = []
        tv_lignes = ttk.Treeview(lines_frame, columns=("designation", "qte", "pu", "total"), show="headings", height=10)
        for col, txt, w in [("designation", "Désignation", 350), ("qte", "Qté", 60),
                             ("pu", "P.U.", 100), ("total", "Total", 100)]:
            tv_lignes.heading(col, text=txt)
            tv_lignes.column(col, width=w)
        tv_lignes.pack(fill=BOTH, expand=True, pady=5)

        def ajouter():
            desc = entry_desc.get().strip()
            if not desc:
                messagebox.showwarning("Attention", "Désignation requise")
                return
            try:
                qte = int(entry_qte.get() or 1)
                pu = float(entry_pu.get() or 0)
            except:
                messagebox.showwarning("Attention", "Quantité et prix doivent être numériques")
                return
            total = qte * pu
            tv_lignes.insert("", END, values=(desc, qte, f"{pu:.2f} €", f"{total:.2f} €"))
            lignes_temp.append({"designation": desc, "quantite": qte, "prix_unitaire": pu})
            entry_desc.delete(0, END)
            entry_qte.delete(0, END)
            entry_qte.insert(0, "1")
            entry_pu.delete(0, END)

        ttk.Button(add_frame, text="＋ Ajouter", command=ajouter).pack(side=LEFT, padx=5)

        # Notes
        ttk.Label(main, text="Notes :").pack(anchor=W, pady=5)
        entry_notes = ttk.Entry(main, width=80)
        entry_notes.pack(fill=X, pady=5)

        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=X, pady=10)

        def save():
            cnom = combo_client.get()
            if not cnom:
                messagebox.showwarning("Attention", "Sélectionnez un client")
                return
            if not lignes_temp:
                messagebox.showwarning("Attention", "Ajoutez au moins une ligne")
                return
            cid = clients_map[cnom]
            conn = db.get_db()
            numero = db.generer_numero_facture()
            cur = conn.execute(
                "INSERT INTO factures (numero, client_id, date_facture, date_echeance, notes) VALUES (?,?,?,?,?)",
                (numero, cid, str(date.today()), str(date.today() + timedelta(days=30)), entry_notes.get()))
            fid = cur.lastrowid
            for l in lignes_temp:
                total = l["quantite"] * l["prix_unitaire"]
                conn.execute(
                    "INSERT INTO facture_lignes (facture_id, designation, quantite, prix_unitaire, total) VALUES (?,?,?,?,?)",
                    (fid, l["designation"], l["quantite"], l["prix_unitaire"], total))
            conn.commit()
            conn.close()
            self._factures_charger()
            dlg.destroy()
            messagebox.showinfo("Succès", f"Facture {numero} créée !")

        ttk.Button(btn_frame, text="Annuler", command=dlg.destroy).pack(side=RIGHT, padx=5)
        ttk.Button(btn_frame, text="Enregistrer", command=save).pack(side=RIGHT, padx=5)

    # ========================================================
    # STOCKS
    # ========================================================

    def _onglet_stocks(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Stocks Produits")

        btns = ttk.Frame(tab)
        btns.pack(fill=X, pady=5, padx=5)
        ttk.Button(btns, text="＋ Nouveau Produit", command=self._produit_nouveau).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="✎ Modifier", command=self._produit_modifier).pack(side=LEFT, padx=2)
        ttk.Button(btns, text="🗑 Supprimer", command=self._produit_supprimer).pack(side=LEFT, padx=2)

        self.tv_produits = ttk.Treeview(tab,
            columns=("ref", "designation", "fournisseur", "tarif", "stock", "valeur", "alerte"),
            show="headings")
        for col, txt, w in [("ref", "Réf.", 80), ("designation", "Désignation", 250),
                             ("fournisseur", "Fournisseur", 150), ("tarif", "Tarif Achat", 100),
                             ("stock", "Stock", 70), ("valeur", "Valeur Stock", 100),
                             ("alerte", "Alerte", 60)]:
            self.tv_produits.heading(col, text=txt)
            self.tv_produits.column(col, width=w)
        self.tv_produits.pack(fill=BOTH, expand=True, padx=5, pady=5)
        self.tv_produits.tag_configure("faible", background="#ffcccc")

        self._produits_charger()

    def _produits_charger(self):
        for i in self.tv_produits.get_children():
            self.tv_produits.delete(i)
        conn = db.get_db()
        for r in conn.execute("SELECT * FROM produits ORDER BY designation"):
            valeur = r["quantite_stock"] * r["tarif_achat"]
            alerte = "⚠" if r["quantite_stock"] <= r["seuil_alerte"] else ""
            tag = ("faible",) if r["quantite_stock"] <= r["seuil_alerte"] else ()
            self.tv_produits.insert("", END, iid=r["id"], tags=tag,
                values=(r["reference"], r["designation"], r["fournisseur"],
                        f"{r['tarif_achat']:.2f} €", r["quantite_stock"],
                        f"{valeur:.2f} €", alerte))
        conn.close()

    def _produit_nouveau(self):
        self._produit_dialog(None)

    def _produit_modifier(self):
        sel = self.tv_produits.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un produit")
            return
        self._produit_dialog(int(sel[0]))

    def _produit_supprimer(self):
        sel = self.tv_produits.selection()
        if not sel:
            messagebox.showwarning("Attention", "Sélectionnez un produit")
            return
        if messagebox.askyesno("Confirmation", "Supprimer ce produit ?"):
            pid = int(sel[0])
            conn = db.get_db()
            conn.execute("DELETE FROM produits WHERE id=?", (pid,))
            conn.commit()
            conn.close()
            self._produits_charger()

    def _produit_dialog(self, pid):
        dlg = Toplevel(self.root)
        dlg.title("Produit")
        dlg.geometry("400x350")
        dlg.configure(bg=COULEURS["secondaire"])
        dlg.transient(self.root)
        dlg.grab_set()

        frame = ttk.Frame(dlg, padding=20)
        frame.pack(fill=BOTH, expand=True)

        champs = [
            ("reference", "Référence"), ("designation", "Désignation *"),
            ("fournisseur", "Fournisseur"), ("tarif_achat", "Tarif Achat (€)"),
            ("quantite_stock", "Quantité en stock"), ("seuil_alerte", "Seuil d'alerte")
        ]
        entries = {}
        data = {}
        if pid:
            conn = db.get_db()
            row = conn.execute("SELECT * FROM produits WHERE id=?", (pid,)).fetchone()
            data = dict(row) if row else {}
            conn.close()

        for i, (champ, label) in enumerate(champs):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=W, pady=5)
            e = ttk.Entry(frame, width=30)
            e.grid(row=i, column=1, pady=5, padx=5)
            if champ in data and data[champ] is not None:
                e.insert(0, str(data[champ]))
            elif champ == "seuil_alerte":
                e.insert(0, "5")
            elif champ == "quantite_stock":
                e.insert(0, "0")
            entries[champ] = e

        def save():
            if not entries["designation"].get().strip():
                messagebox.showwarning("Erreur", "Désignation obligatoire")
                return
            try:
                tarif = float(entries["tarif_achat"].get() or 0)
                qte = int(entries["quantite_stock"].get() or 0)
                seuil = int(entries["seuil_alerte"].get() or 5)
            except:
                messagebox.showwarning("Erreur", "Tarif, quantité et seuil doivent être numériques")
                return

            conn = db.get_db()
            vals = (
                entries["reference"].get(), entries["designation"].get(),
                entries["fournisseur"].get(), tarif, qte, seuil
            )
            if pid:
                conn.execute(
                    "UPDATE produits SET reference=?, designation=?, fournisseur=?, tarif_achat=?, quantite_stock=?, seuil_alerte=? WHERE id=?",
                    (*vals, pid))
            else:
                conn.execute(
                    "INSERT INTO produits (reference, designation, fournisseur, tarif_achat, quantite_stock, seuil_alerte) VALUES (?,?,?,?,?,?)",
                    vals)
            conn.commit()
            conn.close()
            self._produits_charger()
            dlg.destroy()

        ttk.Button(frame, text="Enregistrer", command=save).grid(
            row=len(champs), column=0, columnspan=2, pady=15)

    # ========================================================
    # PARAMÈTRES
    # ========================================================

    def _onglet_parametres(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Paramètres")

        frame = ttk.Frame(tab, padding=20)
        frame.pack(fill=BOTH, expand=True)

        ttk.Label(frame, text="Informations Entreprise (STAR AUTO)",
                  font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=10)

        params = [
            ("entreprise_nom", "Nom de l'entreprise"),
            ("entreprise_slogan", "Slogan"),
            ("entreprise_adresse", "Adresse"),
            ("entreprise_contact", "Contact / Gérant"),
            ("entreprise_telephone", "Téléphone"),
            ("entreprise_email", "Email"),
            ("entreprise_siret", "SIRET"),
        ]
        self.entries_params = {}
        for i, (cle, label) in enumerate(params, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=W, pady=5, padx=5)
            e = ttk.Entry(frame, width=40)
            e.grid(row=i, column=1, pady=5, padx=5)
            e.insert(0, db.get_parametre(cle, ""))
            self.entries_params[cle] = e

        ttk.Button(frame, text="Enregistrer", command=self._params_sauvegarder).grid(
            row=len(params) + 1, column=0, columnspan=2, pady=20)

    def _params_sauvegarder(self):
        for cle, entry in self.entries_params.items():
            db.set_parametre(cle, entry.get())
        messagebox.showinfo("Succès", "Paramètres enregistrés !")

    # ========================================================
    # IMPRESSION (HTML)
    # ========================================================

    def _imprimer_document(self, type_doc, doc_id):
        conn = db.get_db()
        if type_doc == "devis":
            doc = conn.execute("SELECT * FROM devis WHERE id=?", (doc_id,)).fetchone()
            lignes = conn.execute("SELECT * FROM devis_lignes WHERE devis_id=?", (doc_id,)).fetchall()
            titre = "DEVIS"
        else:
            doc = conn.execute("SELECT * FROM factures WHERE id=?", (doc_id,)).fetchone()
            lignes = conn.execute("SELECT * FROM facture_lignes WHERE facture_id=?", (doc_id,)).fetchall()
            titre = "FACTURE"

        if not doc:
            conn.close()
            return

        client = conn.execute("SELECT * FROM clients WHERE id=?", (doc["client_id"],)).fetchone()
        vehicule = None
        if type_doc == "devis" and doc["vehicule_id"]:
            vehicule = conn.execute("SELECT * FROM vehicules WHERE id=?", (doc["vehicule_id"],)).fetchone()
        conn.close()

        # Infos entreprise
        ent_nom = db.get_parametre("entreprise_nom", "STARAUTO")
        ent_slogan = db.get_parametre("entreprise_slogan", "")
        ent_adresse = db.get_parametre("entreprise_adresse", "")
        ent_contact = db.get_parametre("entreprise_contact", "")
        ent_tel = db.get_parametre("entreprise_telephone", "")
        ent_email = db.get_parametre("entreprise_email", "")
        ent_siret = db.get_parametre("entreprise_siret", "")

        total = sum(l["total"] for l in lignes)

        # Générer HTML
        html = self._generer_html_document(titre, doc, client, vehicule, lignes, total,
                                            ent_nom, ent_slogan, ent_adresse, ent_contact, ent_tel, ent_email, ent_siret)

        # Sauvegarder et ouvrir
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(html)
            path = f.name

        messagebox.showinfo("Document généré",
            f"Le document HTML a été généré :\n{path}\n\nVous pouvez l'ouvrir dans un navigateur et l'imprimer en PDF.")

        # Ouvrir dans le navigateur
        import webbrowser
        webbrowser.open(f"file://{path}")

    def _generer_html_document(self, titre, doc, client, vehicule, lignes, total,
                                ent_nom, ent_slogan, ent_adresse, ent_contact, ent_tel, ent_email, ent_siret):
        client_nom = (client['prenom'] + ' ' + client['nom']).strip() if client else ""
        client_adr = ""
        if client:
            parts = []
            if client["adresse"]:
                parts.append(client["adresse"])
            cp_ville = (client['code_postal'] + ' ' + client['ville']).strip()
            if cp_ville:
                parts.append(cp_ville)
            client_adr = "<br>".join(parts)

        date_doc = doc["date_devis"] if "date_devis" in doc.keys() else doc["date_facture"]
        num_doc = doc["numero"]

        vehicule_html = ""
        if vehicule:
            vehicule_html = (
                '<div style="margin:10px 0;">'
                '<strong>Véhicule :</strong> '
                + vehicule['marque'] + ' ' + vehicule['modele']
                + ' (' + vehicule['immatriculation'] + ')'
                + '</div>'
            )

        lignes_html = ""
        for l in lignes:
            row = (
                '<tr>'
                + '<td style="padding:8px;border-bottom:1px solid #ddd;">' + str(l['designation']) + '</td>'
                + '<td style="padding:8px;border-bottom:1px solid #ddd;text-align:center;">' + str(l['quantite']) + '</td>'
                + '<td style="padding:8px;border-bottom:1px solid #ddd;text-align:right;">{:.2f} €</td>'.format(l['prix_unitaire'])
                + '<td style="padding:8px;border-bottom:1px solid #ddd;text-align:right;">{:.2f} €</td>'.format(l['total'])
                + '</tr>'
            )
            lignes_html += row

        notes = doc["notes"] or ""
        notes_html = '<div style="margin-top:30px;"><strong>Notes :</strong><br>' + notes + '</div>' if notes else ''
        client_tel = client['telephone'] if client else ''
        gen_date = datetime.now().strftime('%d/%m/%Y à %H:%M')

        css = """
        body { font-family: Arial, sans-serif; margin: 40px; color: #333; }
        .header { border-bottom: 3px solid #e94560; padding-bottom: 20px; margin-bottom: 30px; }
        .logo { font-size: 32px; font-weight: bold; color: #e94560; }
        .slogan { color: #666; font-size: 14px; }
        .info-block { margin: 20px 0; }
        .info-label { font-weight: bold; color: #0f3460; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th { background: #0f3460; color: white; padding: 12px; text-align: left; }
        .total { font-size: 24px; font-weight: bold; color: #e94560; text-align: right; margin-top: 20px; }
        .footer { margin-top: 50px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }
        @media print { body { margin: 20px; } }
        """

        html_parts = [
            '<!DOCTYPE html>',
            '<html>',
            '<head>',
            '<meta charset="UTF-8">',
            '<title>' + titre + ' ' + num_doc + ' - ' + ent_nom + '</title>',
            '<style>' + css + '</style>',
            '</head>',
            '<body>',
            '<div class="header">',
            '<div class="logo">' + ent_nom + '</div>',
            '<div class="slogan">' + ent_slogan + '</div>',
            '<div style="margin-top:10px; font-size:12px; color:#666;">',
            ent_adresse + '<br>',
            'Contact: ' + ent_contact + '<br>' if ent_contact else '',
            'Tél: ' + ent_tel + ' | ' + ent_email + '<br>',
            'SIRET: ' + ent_siret,
            '</div>',
            '</div>',
            '',
            '<h1 style="color:#0f3460;">' + titre + ' N° ' + num_doc + '</h1>',
            '<div class="info-block">',
            '<span class="info-label">Date :</span> ' + date_doc,
            '</div>',
            '',
            '<div style="display:flex; justify-content:space-between; margin:30px 0;">',
            '<div class="info-block" style="flex:1;">',
            '<div class="info-label">Émis par :</div>',
            '<strong>' + ent_nom + '</strong><br>',
            ent_adresse + '<br>',
            ('Contact: ' + ent_contact + '<br>') if ent_contact else '',
            ent_tel,
            '</div>',
            '<div class="info-block" style="flex:1;">',
            '<div class="info-label">Facturé à / Client :</div>',
            '<strong>' + client_nom + '</strong><br>',
            client_adr + '<br>',
            client_tel,
            '</div>',
            '</div>',
            vehicule_html,
            '',
            '<table>',
            '<thead>',
            '<tr>',
            '<th>Désignation</th>',
            '<th style="text-align:center;">Qté</th>',
            '<th style="text-align:right;">P.U. HT</th>',
            '<th style="text-align:right;">Total HT</th>',
            '</tr>',
            '</thead>',
            '<tbody>',
            lignes_html,
            '</tbody>',
            '</table>',
            '',
            '<div class="total">Total HT : {:.2f} €</div>'.format(total),
            '<div style="text-align:right; color:#666;">TVA non applicable - Article 293 B du CGI (Auto-entrepreneur)</div>',
            '<div class="total">Total TTC : {:.2f} €</div>'.format(total),
            '',
            notes_html,
            '',
            '<div class="footer">',
            '<p><strong>' + ent_nom + '</strong> - ' + ent_slogan + '</p>',
            '<p>Auto-entrepreneur - TVA non applicable art. 293 B du CGI</p>',
            '<p>Document généré le ' + gen_date + '</p>',
            '</div>',
            '</body>',
            '</html>'
        ]

        return "\n".join(html_parts)


# ============================================================
# POINT D'ENTRÉE
# ============================================================

if __name__ == "__main__":
    root = Tk()
    app = StarAutoApp(root)
    root.mainloop()
