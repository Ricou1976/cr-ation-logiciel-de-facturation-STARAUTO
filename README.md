# STAR AUTO - Logiciel de Facturation

Application de gestion pour votre activité de nettoyage automobile.
Conçue pour auto-entrepreneur (TVA non applicable, art. 293 B du CGI).

## 🎯 Deux versions disponibles

### Version Web (recommandée pour débuter)
Ouvrez simplement **`index.html`** dans votre navigateur (Chrome, Firefox, Edge, Safari...).
Aucune installation requise !

### Version Python (application de bureau)
Nécessite Python 3.7+. Lancez avec :
```bash
python star_auto_facturation.py
```

## Fonctionnalités

- **Clients & Véhicules** : Fiche client avec coordonnées et véhicules
- **Devis** : Création avec les 6 formules de nettoyage prédéfinies
- **Factures** : Transformation d'un devis en facture en un clic
- **Stocks Produits** : Gestion avec alertes de stock faible
- **Paramètres** : Informations entreprise pré-remplies
- **Impression** : Génération de documents professionnels imprimables

## Formules de nettoyage incluses

| Formule | Citadine | Berline/SUV | Utilitaire | Camping-Car |
|---------|----------|-------------|------------|-------------|
| Clean Extérieur | 70€ | 90€ | 120€ | 130€ |
| Clean Intérieur | 60€ | 90€ | 120€ | 130€ |
| Clean Express | 85€ | 120€ | 135€ | 195€ |
| Clean Intégrale | 100€ | 135€ | 185€ | 240€ |
| Clean Prestige | 150€ | 215€ | 290€ | 380€ |
| Clean Rénovation | 430€ | 540€ | 675€ | 815€ |

## Informations entreprise pré-remplies

- **Nom** : STARAUTO
- **Adresse** : 19 LE HAMEAU DES SABLINES
- **Contact** : ERIC CHABOT
- **SIRET** : 920 259 199

## Comment utiliser la version Web

1. Téléchargez ou clonez ce repository
2. Double-cliquez sur **`index.html`** — il s'ouvre dans votre navigateur
3. Commencez à ajouter vos clients, créer des devis, etc.

Les données sont sauvegardées automatiquement dans le navigateur (localStorage).

## Comment utiliser la version Python

1. Installez Python 3.7+ depuis [python.org](https://www.python.org/downloads/)
2. Cochez « Add Python to PATH » pendant l'installation
3. Ouvrez un terminal dans le dossier du projet
4. Lancez : `python star_auto_facturation.py`

La base de données SQLite (`star_auto.db`) est créée automatiquement.

## Notes

- **TVA** : Non applicable (auto-entrepreneur, art. 293 B du CGI)
- **Numérotation** : Devis (AAAA-D0001) et factures (AAAA-F0001) automatiques
- **Sauvegarde** : Version Web → données dans le navigateur. Version Python → copier `star_auto.db`
