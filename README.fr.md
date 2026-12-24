# LNAH pour Home Assistant

[English version](README.md)

Classement, calendrier et résultats de la Ligue nord-américaine de hockey (LNAH), avec des cartes de tableau de bord. Projet non officiel, sans lien avec la ligue.

## D'où viennent les données

La ligue n'a pas d'API publique. L'intégration lit deux pages publiques de lnah.com, `stats/horaire.html` (toute la saison : matchs, pointages, arénas) et `stats/classement.html` (classement). Elle ne lit pas les pages exclues par le `robots.txt` du site (feuilles de match, sommaires, profils de joueurs). Il n'y a donc ni buts, ni pénalités, ni alignements, ni statistiques de joueurs.

* Le site est lu une fois par jour. De 1 heure avant à 4 heures après un match, il est lu aux 15 minutes, et la page du classement seulement quand un match vient de se terminer.
* Un changement de mise en page du site peut casser l'intégration. La lecture déclenche une erreur au lieu d'afficher de fausses données, et les capteurs gardent leurs dernières valeurs.
* Le direct détaillé n'est pas pris en charge. Pendant un match, les cartes montrent le pointage publié par la page du calendrier. Ce comportement n'a pas encore été vérifié avec un vrai match en cours.

## Installation

Copiez `custom_components/lnah` dans le dossier `custom_components` de Home Assistant, redémarrez, puis ajoutez l'intégration **LNAH** et choisissez une équipe. Ajoutez-la de nouveau pour suivre une autre équipe.

## Entités (par équipe)

Prochain match, prochain adversaire, dernier match, rang dans la ligue, points, matchs joués, victoires, défaites, buts pour, buts contre, séquence, et trois capteurs qui portent les listes des cartes (classement, calendrier de l'équipe, calendrier de la ligue).

## Cartes

Les cartes se chargent automatiquement. Indiquez `entity` avec n'importe quelle entité de votre équipe.

```yaml
type: custom:lnah-standings-card
entity: sensor.bataillon_st_hyacinthe_classement
```

| Carte | Type | Options |
|---|---|---|
| Classement | `custom:lnah-standings-card` | `columns`, `show_name`, `highlight` (identifiant d'équipe) |
| Calendrier et résultats de l'équipe | `custom:lnah-schedule-card` | `mode` (`tabs`, `upcoming`, `past`, `all`), `limit` |
| Calendrier et résultats de la ligue | `custom:lnah-league-schedule-card` | `mode`, `limit`, `show_names`, `team` (abréviation) |

Toutes les cartes acceptent `card_title`. Les textes suivent la langue de Home Assistant (français et anglais).

## Développement

`python -m pytest tests` (pytest seulement). Les lectures de pages sont dans `custom_components/lnah/helpers.py` et testées sur des copies réduites des pages dans `tests/fixtures`.

## Licence

MIT. Les noms et logos appartiennent à la ligue et à ses équipes.
