#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STAR AUTO - Logiciel de Facturation
Point d'entrée principal

Auto-entrepreneur - Pas de TVA
Gestion : Clients, Véhicules, Devis, Factures, Stocks Produits
"""

from tkinter import Tk
from ui_complete import StarAutoApp


if __name__ == "__main__":
    root = Tk()
    app = StarAutoApp(root)
    root.mainloop()
