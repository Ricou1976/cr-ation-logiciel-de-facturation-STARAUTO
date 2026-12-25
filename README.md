# STAR AUTO - Logiciel de Facturation

Application de bureau pour la gestion de votre activité de nettoyage automobile.
Conçue pour auto-entrepreneur (TVA non applicable).

## Fonctionnalités

- **Clients & Véhicules** : Fiche client avec adresse, contact et véhicules (immatriculation, marque, modèle, type)
- **Devis** : Création de devis avec les 6 formules de nettoyage prédéfinies, transformation en facture
- **Factures** : numérotation automatique, création directe ou depuis un devis
- **Stocks Produits** : Gestion des produits (référence, désignation, fournisseur, tarif achat, quantité, seuil d'alerte)
- **Paramètres** : Informations entreprise (nom, adresse, SIRET, contact)
- **Impression** : Génération de documents HTML imprimables (devis et factures)

## Formules de nettoyage incluses

| Formule | Citadine | Berline/SUV | Utilitaire | Camping-Car |
|---------|----------|-------------|------------|-------------|
| Clean Extérieur | 70€ | 90€ | 120€ | 130€ |
| Clean Intérieur | 60€ | 90€ | 120€ | 130€ |
| Clean Express | 85€ | 120€ | 135€ | 195€ |
| Clean Intégrale | 100€ | 135€ | 185€ | 240€ |
| Clean Prestige | 150€ | 215€ | 290€ | 380€ |
| Clean Rénovation | 430€ | 540€ | 675€ | 815€ |

## Installation

### Prérequis
- Python 3.7 ou supérieur
- Tkinter (inclus avec Python sur Windows/Mac/Linux)

### Lancement

```bash
python star_auto_facturation.py
```

Ou sous Windows, double-cliquez sur `star_auto_facturation.py`.

La base de données SQLite (`star_auto.db`) est créée automatiquement au premier lancement.

## Structure du projet

```
star_auto_facturation.py   # Point d'entrée
ui_complete.py             # Interface graphique complète
database.py                # Base de données et utilitaires
models.py                  # Classes de données
star_auto.db               # Base de données (créée automatiquement)
```

## Notes

- **TVA** : Non applicable (auto-entrepreneur, art. 293 B du CGI). Les documents mentionnent automatiquement cette mention.
- **Numérotation** : Les devis (AAAA-D0001) et factures (AAAA-F0001) sont numérotés automatiquement par année.
- **Données** : Toutes les données sont stockées localement dans `star_auto.db` (SQLite).
- **Sauvegarde** : Think to periodically copy the `star_auto.db` file to back up your data.

## Personnalisation

Les informations de l'entreprise (adresse, téléphone, SIRET) peuvent être configurées dans l'onglet **Paramètres**.
