# Calculatrice Crypto Modulaire & ECC

Une application Python avec interface graphique (Tkinter), destinée à faciliter les calculs utilisés en cryptographie, notamment en arithmétique modulaire, en cryptographie RSA et sur les courbes elliptiques (ECC).

## Fonctionnalités actuelles

### 1. Calculatrice RSA

- Génération des clés publique et privée.
- Calcul de \(n = p \times q\).
- Calcul de \(\varphi(n)\).
- Calcul de l'inverse modulaire pour obtenir la clé privée.
- Chiffrement RSA d'un message.
- Déchiffrement RSA.
- Vérification du résultat après déchiffrement.
- Application détaillée de l'algorithme d'Euclide.
- Exponentiation rapide avec la méthode **Square-and-Multiply**.
- Affichage des étapes intermédiaires avec des explications détaillées.

### 2. Calculatrice modulaire

- Addition modulo n.
- Soustraction modulo n.
- Multiplication modulo n.
- Division modulo n.
- Puissance modulaire.
- Calcul de l'inverse modulaire.
- Calcul du PGCD.
- Calcul de l'opposé modulo n.

### 3. Calcul de l'ordre d'un point ECC

- Vérification de l'appartenance d'un point à une courbe elliptique.
- Calcul successif des multiples d'un point.
- Détermination de l'ordre du point.
- Gestion du point à l'infini.

### 4. Opérations sur les courbes elliptiques (ECC)

- Addition de deux points : P + Q.
- Doublement d'un point : 2P.
- Multiplication scalaire : kP.
- Utilisation de la méthode **Double and Add**.
- Affichage des étapes intermédiaires du calcul.
- Représentation binaire du multiplicateur k.

Exemples de calculs :

- 2P = P + P
- 4P = 2P + 2P
- 12P = 8P + 4P
- 40P = 32P + 8P
- 100P et autres multiples de P.

## Technologies utilisées

- **Python**
- **Tkinter** : interface graphique.
- **Arithmétique modulaire**
- **RSA** : chiffrement et déchiffrement.
- **Algorithme d'Euclide**
- **Square-and-Multiply**
- **Elliptic Curve Cryptography (ECC)**
- **Algorithme Double and Add**

## Installation et exécution

1. Cloner le dépôt :

```bash
git clone https://github.com/00xmarc0/Calculatrice-Crypto-Modulaire-ECC.git
```

2. Accéder au dossier :

```bash
cd Calculatrice-Crypto-Modulaire-ECC
```

3. Lancer l'application :

```bash
python calculatrice_crypto_modulaire_ecc.py
```

Aucune bibliothèque externe n'est nécessaire : le projet utilise les modules intégrés de Python, notamment Tkinter.

## Évolutions futures

Ce projet est conçu pour évoluer progressivement. De nouvelles calculatrices et fonctionnalités pourront être ajoutées au code dans les prochaines versions, par exemple :

- Calculs et signatures numériques ECDSA.
- Échange de clés Diffie-Hellman et ECDHE.
- Fonctions de hachage cryptographique (SHA-256, SHA-512).
- Vérification et génération de signatures numériques.
- Autres algorithmes et outils de cryptographie.

## Objectif

L'objectif est de regrouper plusieurs outils de calcul cryptographique dans une seule application simple et pratique, afin de faciliter l'apprentissage et la compréhension des concepts de cryptographie.

Ce projet est également destiné à évoluer avec l'ajout de nouvelles fonctionnalités et de nouvelles calculatrices cryptographiques au fil du temps.

## Auteur

**MARCO**

GitHub : [@00xmarc0](https://github.com/00xmarc0)

---

*Projet évolutif — de nouvelles fonctionnalités cryptographiques seront ajoutées au fil du temps.*

**Note :** Cette application est destinée à l'apprentissage et à l'expérimentation. Les implémentations RSA et ECC sont pédagogiques et ne doivent pas être utilisées pour sécuriser des données réelles.
