# LNAH pour Home Assistant

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/custom_components/lnah/brand/dark_icon@2x.png">
    <img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/custom_components/lnah/brand/icon@2x.png" alt="LNAH" width="128">
  </picture>
</p>

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Dernière version](https://img.shields.io/github/v/release/Simardd77/lnah-ha.svg?style=for-the-badge&label=version)](https://github.com/Simardd77/lnah-ha/releases/latest)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-green.svg?style=for-the-badge)](https://github.com/Simardd77/lnah-ha/blob/HEAD/LICENSE)

[English](https://github.com/Simardd77/lnah-ha/blob/HEAD/README.en.md) · **Français**

Intégration Home Assistant qui suit une équipe de la Ligue nord-américaine de hockey (LNAH) : prochain match, résultats, classement, calendriers de l'équipe et de la ligue, meneurs de la ligue, étoiles de la semaine, effectif, suspensions et transactions, et neuf cartes de tableau de bord. Projet non officiel, sans lien avec la ligue.

## Contenu

- [Fonctionnalités](#fonctionnalités)
- [Prérequis](#prérequis)
- [Compatibilité](#compatibilité)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entités](#entités)
- [Cartes](#cartes)
- [Ajouter le calendrier à iCloud ou à Google Agenda](#ajouter-le-calendrier-à-icloud-ou-à-google-agenda)
- [Dépannage](#dépannage)
- [Source des données et limites](#source-des-données-et-limites)
- [Développement](#développement)
- [Soutien](#soutien)
- [Licence](#licence)

## Fonctionnalités

- **Prochain match** (un horodatage, utilisable dans des automatisations) avec l'adversaire, l'aréna, le lien de diffusion et le lien des billets
- **Dernier résultat** (par exemple `W 4-3`, `OTL 2-3`) et le rang, les points, la fiche, les buts et la séquence de l'équipe
- Le **classement**, et le **calendrier et les résultats** de votre équipe et de toute la ligue
- Un **calendrier** avec les matchs de votre équipe, pour la carte calendrier de Home Assistant et pour les automatisations, et un **flux** auquel s'abonner depuis iCloud, Google Agenda ou Outlook
- **Neuf cartes de tableau de bord**, chargées automatiquement, en français et en anglais, qui s'adaptent à toutes les largeurs
- Les **meneurs de la ligue** (patineurs et gardiens), les **étoiles de la semaine**, l'**effectif** de votre équipe avec ses statistiques, les **suspensions**, les **transactions** et les **joueurs protégés**
- Une entrée par équipe : suivez autant d'équipes que vous voulez

Il n'y a pas de suivi détaillé en direct : voir [Source des données et limites](#source-des-données-et-limites).

## Prérequis

- Home Assistant **2026.3.0** ou plus récent, la version à partir de laquelle Home Assistant lit le logo et l'icône fournis par une intégration
- Pour l'installer : le **Marketplace** de Home Assistant (2026.11 ou plus récent) ou [HACS](https://hacs.xyz) (versions antérieures)

L'intégration n'a aucune dépendance Python à installer.

## Compatibilité

C'est une **intégration**, pas un module complémentaire : elle s'exécute dans le processus de Home Assistant, avec tous les modes d'installation (Home Assistant OS, Container, Core, Supervised). Home Assistant doit pouvoir joindre `www.lnah.com`, et votre navigateur charge les logos des équipes et les photos des joueurs depuis `www.publicationsports.com`.

## Installation

Le bouton ci-dessous ouvre le dépôt dans le Marketplace avec Home Assistant 2026.11 ou plus récent, et dans HACS avec une version antérieure.

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Simardd77&category=integration&repository=lnah-ha)

### Avec le Marketplace (Home Assistant 2026.11 ou plus récent)

1. **Paramètres → Marketplace**
2. Cherchez « LNAH », ou utilisez le bouton ci-dessus. Si elle n'est pas dans le catalogue, choisissez **Ajouter à partir d'un lien** (en haut à droite) et entrez `Simardd77/lnah-ha`. Il faut alors connecter un compte GitHub, en lecture seule
3. Installez. L'assistant de configuration s'ouvre sans redémarrage. Une mise à jour demande un redémarrage

Les mises à jour apparaissent dans **Paramètres → Mises à jour**.

### Avec HACS (Home Assistant antérieur à 2026.11)

Utilisez le même bouton, installez, puis redémarrez Home Assistant. Une installation HACS passe d'elle-même au Marketplace quand vous passez à la version 2026.11.

### Installation manuelle

1. Copiez `custom_components/lnah` dans le dossier `custom_components` de la configuration de Home Assistant
2. Redémarrez Home Assistant

## Configuration

Tout se fait depuis l'interface.

1. **Paramètres → Appareils et services → Ajouter une intégration**
2. Cherchez « LNAH »
3. Choisissez votre équipe

Pour suivre une autre équipe, ajoutez l'intégration de nouveau : chaque équipe a sa propre entrée. Il n'y a pas d'options.

Les identifiants d'entité sont construits avec le nom de votre équipe et la langue de votre instance au moment de l'ajout, par exemple `sensor.eperviers_sorel_tracy_classement` sur une instance en français. Retrouvez les vôtres dans **Paramètres → Appareils et services → Entités**. Les exemples ci-dessous utilisent celui-là : remplacez-le par le vôtre.

## Entités

| Plateforme | Entités |
|---|---|
| Calendrier | Les matchs et les résultats de votre équipe (3 heures par match, avec l'aréna, et les liens de diffusion et de billets dans la description) |
| Capteur | Prochain match (horodatage, avec l'adversaire, l'aréna et les liens de diffusion et de billets en attributs), prochain adversaire, dernier match (p. ex. `W 4-3`, `OTL 2-3`), rang dans la ligue, points, matchs joués, victoires, défaites, buts pour, buts contre, séquence (avec toute la ligne du classement en attributs), classement, calendrier, calendrier de la ligue, meneurs de la ligue (patineurs et gardiens), étoiles de la semaine, suspensions, transactions, joueurs protégés, effectif (joueurs, gardiens, personnel et statistiques de l'équipe) |

Les noms des entités sont traduits en français et en anglais. Le classement et les deux calendriers portent leur liste dans leurs attributs et sont exclus de l'enregistreur, ce qui évite de grossir votre base de données.

## Cartes

L'intégration sert ses cartes et les charge dans tous les tableaux de bord : il n'y a aucune ressource à ajouter. Ajoutez une carte avec *Modifier le tableau de bord > Ajouter une carte* et cherchez « LNAH », ou collez le YAML ci-dessous.

Chaque carte prend une `entity` : n'importe quelle entité de votre équipe. La carte trouve elle-même le capteur dont elle a besoin sur le même appareil. Les cartes suivent la langue de Home Assistant (français ou anglais) et s'adaptent à leur largeur sans barre de défilement horizontale.

Les captures utilisent les vraies données 2026-2027 de la ligue au 23 décembre 2026.

### Carte de classement

`custom:lnah-standings-card` : le classement de la ligue, votre équipe en évidence. Sous 560 px la carte affiche les abréviations des équipes, sous 480 px elle retire les buts pour et contre, et sous 380 px elle retire aussi la différentielle, les défaites en tirs de barrage et la séquence.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/classement.png" width="440" alt="Carte de classement">

```yaml
type: custom:lnah-standings-card
entity: sensor.eperviers_sorel_tracy_classement
columns: [gp, w, l, otl, sol, pts, gf, ga, diff, strk]
```

Options : `columns` (`gp`, `w`, `l`, `otl`, `sol`, `pts`, `gf`, `ga`, `diff`, `pct`, `last10`, `strk`), `highlight` (un identifiant d'équipe, pour mettre une autre équipe en évidence), `show_name` (`true` ; `false` affiche les abréviations), `card_title`.

### Carte du calendrier de l'équipe

`custom:lnah-schedule-card` : les matchs à venir et les résultats de votre équipe, avec l'adversaire, l'aréna et l'heure ou le pointage. Le prochain match est en évidence.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/calendrier.png" width="440" alt="Carte du calendrier de l'équipe">

```yaml
type: custom:lnah-schedule-card
entity: sensor.eperviers_sorel_tracy_classement
limit: 8
```

Options : `mode` (`tabs`, `upcoming`, `past` ou `all`), `limit` (8), `card_title`, `show_title`. Le titre est « Calendrier - nom de l'équipe » par défaut : `card_title` le remplace et `show_title: false` le masque.

### Carte du calendrier de la ligue

`custom:lnah-league-schedule-card` : les matchs de toutes les équipes, groupés par jour. Les matchs de votre équipe sont en évidence. Sous 420 px, seuls les logos sont affichés.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/calendrier-ligue.png" width="440" alt="Carte du calendrier de la ligue">

```yaml
type: custom:lnah-league-schedule-card
entity: sensor.eperviers_sorel_tracy_classement
limit: 12
```

Options : `mode` (`tabs`, `upcoming`, `past` ou `all`), `limit` (12), `team` (une abréviation d'équipe comme `QUÉBEC`, pour n'afficher que ses matchs), `highlight` (un identifiant d'équipe), `show_names` (`false` : abréviations), `group_by_date` (`true`), `card_title`.

### Carte des meneurs

`custom:lnah-leaders-card` : les meilleurs patineurs et gardiens de la ligue, un onglet par catégorie. Les joueurs de votre équipe sont en évidence.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/meneurs.png" width="440" alt="Carte des meneurs">

```yaml
type: custom:lnah-leaders-card
entity: sensor.eperviers_sorel_tracy_standings
categories: [points, goals, assists, wins, save_percentage]
limit: 10
```

Options : `show_photo` (`true`), `categories` (`points`, `goals`, `assists`, `plus_minus`, `penalty_minutes`, `power_play_goals`, `wins`, `save_percentage`, `goals_against_average`, `shutouts`), `limit` (10), `min_games` (5 : les gardiens qui ont moins de matchs sont exclus des classements du pourcentage d'arrêts et de la moyenne de buts contre), `highlight` (un identifiant d'équipe), `card_title`.

### Carte des étoiles de la semaine

`custom:lnah-stars-card` : les trois étoiles de la semaine, avec des onglets pour les dernières semaines.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/etoiles.png" width="440" alt="Carte des étoiles de la semaine">

```yaml
type: custom:lnah-stars-card
entity: sensor.eperviers_sorel_tracy_standings
weeks: 3
```

Options : `weeks` (3, le nombre de semaines affichées en onglets), `show_photo` (`true`), `card_title`.

### Carte de l'effectif

`custom:lnah-roster-card` : les joueurs de votre équipe (attaquants, défenseurs), ses gardiens et son personnel, avec les statistiques de la saison. Touchez un titre de colonne pour trier. Sous 400 px, les colonnes plus/moins et minutes de pénalité sont masquées. Pour un joueur qui a changé d'équipe, les chiffres sont ceux de votre équipe seulement.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/effectif.png" width="440" alt="Carte de l'effectif">

```yaml
type: custom:lnah-roster-card
entity: sensor.eperviers_sorel_tracy_standings
```

Options : `show_staff` (`true`), `show_photo` (`true`), `card_title`, `show_title`. Le titre est « Effectif - nom de l'équipe » par défaut : `card_title` le remplace et `show_title: false` le masque.

### Carte des suspensions

`custom:lnah-suspensions-card` : les joueurs actuellement suspendus, avec le nombre de matchs et les matchs déjà purgés.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/suspensions.png" width="440" alt="Carte des suspensions">

```yaml
type: custom:lnah-suspensions-card
entity: sensor.eperviers_sorel_tracy_standings
```

Options : `show_photo` (`true`), `card_title`.

### Carte des transactions

`custom:lnah-transactions-card` : les dernières transactions, de la plus récente à la plus ancienne, comme la ligue les présente : chaque équipe avec ses joueurs et ses choix de repêchage. Les transactions qui touchent votre équipe sont en évidence.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/transactions.png" width="440" alt="Carte des transactions">

```yaml
type: custom:lnah-transactions-card
entity: sensor.eperviers_sorel_tracy_standings
limit: 6
```

Options : `limit` (6), `highlight` (un identifiant d'équipe), `card_title`.

### Carte des joueurs protégés

`custom:lnah-protected-card` : les joueurs protégés de chaque équipe (nom et position), avec un onglet par équipe. L'onglet de votre équipe s'ouvre en premier.

<img src="https://raw.githubusercontent.com/Simardd77/lnah-ha/HEAD/docs/images/fr/joueurs-proteges.png" width="440" alt="Carte des joueurs protégés">

```yaml
type: custom:lnah-protected-card
entity: sensor.eperviers_sorel_tracy_standings
limit: 20
```

Options : `limit` (20, le reste est résumé par « et N autres »), `team_id` (l'équipe dont l'onglet s'ouvre en premier), `show_photo` (`true`), `card_title`.

## Ajouter le calendrier à iCloud ou à Google Agenda

Home Assistant n'expose pas ses calendriers sous une forme qu'une application d'agenda sait lire. L'intégration publie donc elle-même un **flux iCalendar**, auquel iCloud, Google Agenda et Outlook peuvent s'abonner. Rien n'est à activer : un secret est créé avec chaque équipe, ce qui rend le flux disponible tout de suite.

### Récupérer l'adresse

**Paramètres → Appareils et services → LNAH → Configurer**. L'écran affiche l'adresse complète :

```
https://<votre Home Assistant>/api/lnah/ics/<id>/<secret>.ics
```

Copiez-la. Elle reste la même après une mise à jour, un redémarrage ou un changement de réglages.

### S'abonner depuis un iPhone ou un iPad

1. Réglages → **Apps** → Calendrier → Comptes *(iOS 17 et antérieur : Réglages → Calendrier → Comptes)*
2. Ajouter un compte → **Autre**
3. **Ajouter un calendrier avec abonnement**
4. Coller l'adresse

Pour que l'abonnement se retrouve sur tous vos appareils Apple au lieu de rester sur ce seul téléphone, ajoutez-le plutôt depuis l'application Calendrier sur macOS, en choisissant l'emplacement **iCloud**.

### S'abonner depuis Google Agenda ou Outlook

Dans Google Agenda : **Autres agendas** → **+** → **À partir de l'URL**. Dans Outlook : **Ajouter un calendrier** → **S'abonner à partir du web**. Google actualise un calendrier abonné à son rythme, souvent toutes les quelques heures seulement : un nouveau résultat peut donc apparaître en retard.

### Trois points à connaître

**L'adresse doit être joignable depuis l'appareil.** Avec une adresse locale, la synchronisation ne fonctionnera qu'à la maison. Pour qu'elle vous suive partout, Home Assistant doit avoir une URL externe dans Paramètres → Système → Réseau : Nabu Casa Cloud, ou un reverse proxy en HTTPS.

**Cette adresse tient lieu de mot de passe.** L'accès n'est pas authentifié, et il ne peut pas l'être : une application d'agenda ne sait pas présenter un jeton Home Assistant. Quiconque possède l'adresse peut consulter le calendrier, en lecture seule. Il contient des matchs et des résultats publics, donc l'enjeu reste modeste, mais traitez-la comme un secret. Si vous l'avez partagée par erreur, cochez **Renouveler le secret** sur ce même écran : les abonnements existants cessent aussitôt de fonctionner, et il faut vous réabonner avec la nouvelle adresse.

**Les heures sont locales.** Elles sont écrites dans le fuseau horaire de Home Assistant, sans fuseau ni « Z », donc Calendrier d'Apple les affiche telles quelles, sans ligne « GMT ». Un abonné situé dans un autre fuseau voit la même heure sur sa montre.

### Ce que contient le flux

Un événement par match de la saison, avec les mêmes titres que le calendrier de Home Assistant : `Équipe vs Adversaire` à domicile et `Équipe @ Adversaire` à l'extérieur, avec le résultat quand le match est terminé. Le lieu est l'aréna, et la description contient les liens de diffusion et de billets. Un match dure 3 heures, et un match annulé n'y figure pas. Les événements sont marqués comme libres : les matchs ne vous font pas paraître occupé.

## Dépannage

| Symptôme | Quoi faire |
|---|---|
| Une carte est vide, ou Home Assistant indique « Custom element doesn't exist » | Rechargez la page en forçant l'actualisation (Ctrl+Maj+R, ou Cmd+Maj+R). Le navigateur peut garder une ancienne copie des cartes après une mise à jour ou un redémarrage |
| « Entité LNAH introuvable » dans une carte | Indiquez `entity` avec n'importe quelle entité de votre équipe |
| Les capteurs sont indisponibles et le journal mentionne « Unexpected page layout » | La ligue a changé son site. Ouvrez un ticket avec le journal : le lecteur refuse de deviner plutôt que d'afficher de fausses données |
| Le résultat d'un match tarde | L'intégration lit le site aux 15 minutes, de 1 heure avant un match jusqu'à 4 heures après son début, et la ligue peut mettre plus de temps à inscrire le pointage |
| Des logos ou des photos manquent | Ils se chargent depuis `www.publicationsports.com` dans votre navigateur : vérifiez qu'un bloqueur de publicité ou un filtre DNS ne les bloque pas |
| Quelque chose semble faux dans les données | Activez **Activer la journalisation de débogage** sur la page de l'intégration (**Paramètres → Appareils et services → LNAH**), reproduisez le problème, puis téléchargez le journal au même endroit et joignez-le à votre ticket |

## Source des données et limites

La LNAH n'a pas d'API publique. L'intégration lit deux pages publiques du site de la ligue, `stats/horaire.html` (toute la saison : matchs, pointages, arénas) et `stats/classement.html` (le classement). Le site appartient à Publication Sports. Aucune de ces pages n'est documentée comme source de données, et un changement de mise en page peut casser l'intégration.

- Le site est lu une fois par jour. De 1 heure avant à 4 heures après le début d'un match quelconque, il est lu aux 15 minutes, et les pages du classement et des statistiques seulement quand un match s'est terminé depuis la dernière lecture. Les transactions et les joueurs protégés changent rarement : ils sont lus une fois par jour.
- Pages lues : `horaire.html` (calendrier), `classement.html` (classement), `classement_joueur.html` et `classement_gardien.html` (patineurs et gardiens), `index.html` (étoiles de la semaine), `dossier_equipe.html` (l'effectif de votre équipe), `suspension.html`, `transactions.html` et `joueurs_proteges.html`. Cela représente environ 40 Ko pour le calendrier, 29 Ko pour le classement, 113 Ko pour les patineurs et moins de 40 Ko pour chacune des autres pages, compressées.
- Les pages que le `robots.txt` du site exclut (feuilles de match, sommaires, profils de joueurs) ne sont jamais lues. Il n'y a donc **ni buts, ni pénalités, ni alignements d'un match**, et aucune page d'un seul joueur : les statistiques des joueurs viennent seulement des classements publics.
- Les photos des joueurs sont affichées par les cartes : votre navigateur les charge depuis `www.publicationsports.com`, l'intégration n'en garde que l'adresse. Quand la ligue n'a pas de photo pour un joueur, la carte affiche ses initiales. Les âges que certaines pages montrent ne sont pas conservés.
- Une page de statistiques qui ne peut pas être lue garde son contenu précédent et n'empêche pas le calendrier et le classement de se mettre à jour.
- Il n'y a pas de suivi détaillé en direct. Pendant un match, les cartes montrent le pointage que la page du calendrier publie, s'il y en a un. Cela n'a pas encore été vérifié avec un vrai match en cours.
- Le lecteur déclenche une erreur devant une page inattendue plutôt que de deviner. Les capteurs gardent alors leurs dernières valeurs.
- Les dates et les heures viennent de la page du calendrier, affichées dans le fuseau horaire de votre navigateur.
- Les noms et les villes des arénas sont écrits par la ligue tels quels.
- Les noms et les logos des équipes appartiennent à la ligue et à ses équipes.

## Développement

Les contributions sont bienvenues : l'organisation du projet, la convention des commits, la façon de publier une version et ce qui doit rester synchronisé sont dans [CONTRIBUTING.md](https://github.com/Simardd77/lnah-ha/blob/HEAD/CONTRIBUTING.md) (en anglais).

```
pip install -r requirements.txt
pytest tests/
```

## Soutien

Ouvrez un [ticket](https://github.com/Simardd77/lnah-ha/issues) pour :

- Une valeur fausse ou manquante dans les données
- Une carte qui s'affiche mal (joignez une capture d'écran et la largeur de votre écran)
- Une traduction manquante

Sinon, vérifiez que le sujet n'a pas déjà été traité.

- [Discussions](https://github.com/Simardd77/lnah-ha/discussions)

## Licence

MIT, voir [LICENSE](https://github.com/Simardd77/lnah-ha/blob/HEAD/LICENSE). Les logos et les noms de la ligue et des équipes appartiennent à la LNAH et à ses équipes.
