# LP Solver Pro

Application desktop moderne en Python pour résoudre des programmes linéaires.

## Fonctionnalités

- **Méthode du Simplexe** — résolution pas à pas avec affichage de chaque tableau
- **Résolution Graphique** — région réalisable, sommets, point optimal (problèmes à 2 variables)
- **Export PDF** — formulation + graphique + tous les tableaux intermédiaires
- **Historique** — suivi des résolutions effectuées
- **Interface sombre** — thème moderne CustomTkinter

## Installation

```bash
pip install -r requirements.txt
python main.py
```

## Format de saisie

**Fonction objectif :**
```
3x1 + 5x2
```

**Contraintes (une par ligne) :**
```
2x1 + x2 <= 18
2x1 + 3x2 <= 42
3x1 + x2 <= 24
```

> Les conditions `xi >= 0` sont implicites.  
> Seules les contraintes `<=` avec membre droit `>= 0` sont supportées (simplexe simple).

## Structure du projet

```
├── main.py
├── parser/        # Parseur d'expressions linéaires (regex)
├── simplex/       # Algorithme du simplexe (variables d'écart)
├── graph/         # Tracé matplotlib (région réalisable)
├── utils/         # Validation + export PDF
└── ui/            # Interface CustomTkinter (thème sombre)
```

## Technologies

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) — interface moderne
- [Matplotlib](https://matplotlib.org/) — graphiques embarqués
- [NumPy](https://numpy.org/) — calculs matriciels
- [ReportLab](https://www.reportlab.com/) — export PDF
