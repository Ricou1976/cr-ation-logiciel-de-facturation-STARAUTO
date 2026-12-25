#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STAR AUTO - Base de données et modèles
"""

import sqlite3
from datetime import datetime, date

DB_NAME = "star_auto.db"

FORMULES_PRETADIFINIES = [
    {
        "code": "EXT",
        "nom": "Clean Extérieur",
        "description": "Prélavage au canon à mousse, lavage carrosserie et jantes aux gants, rinçage et essuyage, brillant pneu",
        "tarifs": {"citadine": 70.00, "berline": 90.00, "utilitaire": 120.00, "camping_car": 130.00}
    },
    {
        "code": "INT",
        "nom": "Clean Intérieur",
        "description": "Aspiration habitacle, nettoyage tableau de bord et plastiques, nettoyage vitres int/ext",
        "tarifs": {"citadine": 60.00, "berline": 90.00, "utilitaire": 120.00, "camping_car": 130.00}
    },
    {
        "code": "EXP",
        "nom": "Clean Express",
        "description": "Prélavage mousse, lavage carrosserie et jantes, rinçage/essuyage, aspiration habitacle, tableau de bord, vitres, brillant pneu",
        "tarifs": {"citadine": 85.00, "berline": 120.00, "utilitaire": 135.00, "camping_car": 195.00}
    },
    {
        "code": "INTEGRALE",
        "nom": "Clean Intégrale",
        "description": "Clean Express + parfumage habitacle",
        "tarifs": {"citadine": 100.00, "berline": 135.00, "utilitaire": 185.00, "camping_car": 240.00}
    },
    {
        "code": "PRESTIGE",
        "nom": "Clean Prestige",
        "description": "Prélavage, lavage, décontamination carrosserie, cire Wax, aspiration, tableau de bord, vitres, parfumage, brillant pneu",
        "tarifs": {"citadine": 150.00, "berline": 215.00, "utilitaire": 290.00, "camping_car": 380.00}
    },
    {
        "code": "RENOVATION",
        "nom": "Clean Rénovation",
        "description": "Formule Prestige + pressing intérieur complet, rénovation tableau de bord, moquettes, nettoyage moteur et joints de portes",
        "tarifs": {"citadine": 430.00, "berline": 540.00, "utilitaire": 675.00, "camping_car": 815.00}
    },
]

TYPES_VEHICULES = ["Citadine", "Berline/Break/Monospace/4X4/SUV", "Utilitaire", "Camping-Car"]
TYPE_MAP = {
    "Citadine": "citadine",
    "Berline/Break/Monospace/4X4/SUV": "berline",
    "Utilitaire": "utilitaire",
    "Camping-Car": "camping_car"
}


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT DEFAULT '',
            adresse TEXT DEFAULT '',
            code_postal TEXT DEFAULT '',
            ville TEXT DEFAULT '',
            telephone TEXT DEFAULT '',
            email TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            immatriculation TEXT DEFAULT '',
            marque TEXT DEFAULT '',
            modele TEXT DEFAULT '',
            type_vehicule TEXT DEFAULT '',
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS formules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            nom TEXT NOT NULL,
            description TEXT DEFAULT '',
            tarif_citadine REAL DEFAULT 0,
            tarif_berline REAL DEFAULT 0,
            tarif_utilitaire REAL DEFAULT 0,
            tarif_camping_car REAL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS devis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT UNIQUE,
            client_id INTEGER,
            vehicule_id INTEGER,
            date_devis TEXT,
            date_validite TEXT,
            statut TEXT DEFAULT 'en_attente',
            notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (client_id) REFERENCES clients(id),
            FOREIGN KEY (vehicule_id) REFERENCES vehicules(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS devis_lignes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            devis_id INTEGER,
            formule_id INTEGER,
            designation TEXT,
            quantite INTEGER DEFAULT 1,
            prix_unitaire REAL DEFAULT 0,
            total REAL DEFAULT 0,
            FOREIGN KEY (devis_id) REFERENCES devis(id),
            FOREIGN KEY (formule_id) REFERENCES formules(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS factures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT UNIQUE,
            devis_id INTEGER,
            client_id INTEGER,
            date_facture TEXT,
            date_echeance TEXT,
            statut TEXT DEFAULT 'emise',
            notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (devis_id) REFERENCES devis(id),
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS facture_lignes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            facture_id INTEGER,
            designation TEXT,
            quantite INTEGER DEFAULT 1,
            prix_unitaire REAL DEFAULT 0,
            total REAL DEFAULT 0,
            FOREIGN KEY (facture_id) REFERENCES factures(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference TEXT UNIQUE,
            designation TEXT NOT NULL,
            fournisseur TEXT DEFAULT '',
            tarif_achat REAL DEFAULT 0,
            quantite_stock INTEGER DEFAULT 0,
            seuil_alerte INTEGER DEFAULT 5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parametres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cle TEXT UNIQUE,
            valeur TEXT DEFAULT ''
        )
    """)

    # Formules prédéfinies
    cursor.execute("SELECT COUNT(*) FROM formules")
    if cursor.fetchone()[0] == 0:
        for f in FORMULES_PRETADIFINIES:
            cursor.execute(
                """INSERT INTO formules (code, nom, description, tarif_citadine, tarif_berline, tarif_utilitaire, tarif_camping_car)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (f["code"], f["nom"], f["description"],
                 f["tarifs"]["citadine"], f["tarifs"]["berline"],
                 f["tarifs"]["utilitaire"], f["tarifs"]["camping_car"])
            )

    # Paramètres par défaut
    params_defaut = [
        ("entreprise_nom", "STARAUTO"),
        ("entreprise_slogan", "Nettoyage tous types de véhicules"),
        ("entreprise_adresse", "19 LE HAMEAU DES SABLINES"),
        ("entreprise_contact", "ERIC CHABOT"),
        ("entreprise_telephone", ""),
        ("entreprise_email", ""),
        ("entreprise_siret", "920 259 199"),
        ("compteur_facture", "1"),
        ("compteur_devis", "1"),
        ("annee_en_cours", str(date.today().year)),
    ]
    for cle, valeur in params_defaut:
        cursor.execute("INSERT OR IGNORE INTO parametres (cle, valeur) VALUES (?, ?)", (cle, valeur))

    conn.commit()
    conn.close()


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def generer_numero_devis():
    conn = get_db()
    annee = conn.execute("SELECT valeur FROM parametres WHERE cle='annee_en_cours'").fetchone()["valeur"]
    compteur = int(conn.execute("SELECT valeur FROM parametres WHERE cle='compteur_devis'").fetchone()["valeur"])
    numero = f"{annee}-D{compteur:04d}"
    conn.execute("UPDATE parametres SET valeur=? WHERE cle='compteur_devis'", (str(compteur + 1),))
    conn.commit()
    conn.close()
    return numero


def generer_numero_facture():
    conn = get_db()
    annee = conn.execute("SELECT valeur FROM parametres WHERE cle='annee_en_cours'").fetchone()["valeur"]
    compteur = int(conn.execute("SELECT valeur FROM parametres WHERE cle='compteur_facture'").fetchone()["valeur"])
    numero = f"{annee}-F{compteur:04d}"
    conn.execute("UPDATE parametres SET valeur=? WHERE cle='compteur_facture'", (str(compteur + 1),))
    conn.commit()
    conn.close()
    return numero


def get_parametre(cle, defaut=""):
    conn = get_db()
    row = conn.execute("SELECT valeur FROM parametres WHERE cle=?", (cle,)).fetchone()
    conn.close()
    return row["valeur"] if row else defaut


def set_parametre(cle, valeur):
    conn = get_db()
    conn.execute("INSERT OR REPLACE INTO parametres (cle, valeur) VALUES (?, ?)", (cle, valeur))
    conn.commit()
    conn.close()
