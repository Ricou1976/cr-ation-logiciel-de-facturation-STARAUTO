#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STAR AUTO - Modèles de données
"""

from datetime import date


class Client:
    def __init__(self, id=None, nom="", prenom="", adresse="", code_postal="",
                 ville="", telephone="", email=""):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.adresse = adresse
        self.code_postal = code_postal
        self.ville = ville
        self.telephone = telephone
        self.email = email

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()

    @property
    def adresse_complete(self):
        parts = []
        if self.adresse:
            parts.append(self.adresse)
        cp_ville = f"{self.code_postal} {self.ville}".strip()
        if cp_ville:
            parts.append(cp_ville)
        return "\n".join(parts)


class Vehicule:
    def __init__(self, id=None, client_id=None, immatriculation="", marque="",
                 modele="", type_vehicule=""):
        self.id = id
        self.client_id = client_id
        self.immatriculation = immatriculation
        self.marque = marque
        self.modele = modele
        self.type_vehicule = type_vehicule

    @property
    def nom_complet(self):
        parts = []
        if self.marque:
            parts.append(self.marque)
        if self.modele:
            parts.append(self.modele)
        base = " ".join(parts)
        if self.immatriculation:
            return f"{base} ({self.immatriculation})" if base else self.immatriculation
        return base


class Formule:
    def __init__(self, id=None, code="", nom="", description="", tarifs=None):
        self.id = id
        self.code = code
        self.nom = nom
        self.description = description
        self.tarifs = tarifs or {}

    def tarif_pour_type(self, type_cle):
        return self.tarifs.get(type_cle, 0.0)


class LigneDocument:
    def __init__(self, designation="", quantite=1, prix_unitaire=0.0, formule_id=None):
        self.designation = designation
        self.quantite = quantite
        self.prix_unitaire = prix_unitaire
        self.formule_id = formule_id

    @property
    def total(self):
        return self.quantite * self.prix_unitaire


class Devis:
    def __init__(self, id=None, numero="", client_id=None, vehicule_id=None,
                 date_devis=None, date_validite=None, statut="en_attente", notes=""):
        self.id = id
        self.numero = numero
        self.client_id = client_id
        self.vehicule_id = vehicule_id
        self.date_devis = date_devis or date.today()
        self.date_validite = date_validite
        self.statut = statut
        self.notes = notes
        self.lignes = []

    @property
    def total_ht(self):
        return sum(l.total for l in self.lignes)

    @property
    def total_ttc(self):
        return self.total_ht  # Auto-entrepreneur : pas de TVA


class Facture:
    def __init__(self, id=None, numero="", devis_id=None, client_id=None,
                 date_facture=None, date_echeance=None, statut="emise", notes=""):
        self.id = id
        self.numero = numero
        self.devis_id = devis_id
        self.client_id = client_id
        self.date_facture = date_facture or date.today()
        self.date_echeance = date_echeance
        self.statut = statut
        self.notes = notes
        self.lignes = []

    @property
    def total_ht(self):
        return sum(l.total for l in self.lignes)

    @property
    def total_ttc(self):
        return self.total_ht


class Produit:
    def __init__(self, id=None, reference="", designation="", fournisseur="",
                 tarif_achat=0.0, quantite_stock=0, seuil_alerte=5):
        self.id = id
        self.reference = reference
        self.designation = designation
        self.fournisseur = fournisseur
        self.tarif_achat = tarif_achat
        self.quantite_stock = quantite_stock
        self.seuil_alerte = seuil_alerte

    @property
    def stock_faible(self):
        return self.quantite_stock <= self.seuil_alerte

    @property
    def valeur_stock(self):
        return self.quantite_stock * self.tarif_achat
