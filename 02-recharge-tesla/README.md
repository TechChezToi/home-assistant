# Épisode 02 — Recharger sa Tesla au meilleur moment avec Home Assistant

La voiture est branchée au retour. Home Assistant choisit un départ qui exploite d'abord le créneau le moins cher, puis prolonge sur les heures creuses normales si le temps nécessaire l'exige. Le bouton « Recharge forcée » permet une dérogation ponctuelle. L'exemple est une adaptation générique d'un usage réel, pas une copie de l'installation d'une personne.

**Périmètre :** une plage d'heures creuses nocturne contiguë qui traverse minuit, dont un éventuel bloc super-creux après minuit. Exemple Charge'Heures : 23 h–7 h, notamment 2 h–6 h en super heures creuses. Vérifiez vos heures contractuelles sur votre facture (elles ne sont pas universelles). Les contrats avec deux plages disjointes ou tarifs dynamiques nécessitent un autre algorithme. N'ajoutez pas une nouvelle automatisation par-dessus une automatisation de recharge existante.

## 1. Régler la voiture dans l'application Tesla

- Sur le lieu de recharge, ouvrez la voiture dans l'application Tesla. Définissez la limite de recharge adaptée aux recommandations affichées pour votre batterie et au besoin du trajet. L'automatisation lit cette limite et ne la modifie jamais. 75 et 80 % ci-dessous sont des exemples, pas des recommandations universelles.
- Régler le courant de charge **selon la borne, le véhicule et l'installation autorisés** ; ne pas augmenter pour tenter d'atteindre une cible. Pour une installation électrique nouvelle, faire vérifier par un professionnel qualifié.
- Dans **Planifier > lieu Domicile (ou position actuelle, véhicule stationné) > Recharge**, programmez une heure de fin à 07:00, répétée tous les jours. Les libellés peuvent varier avec le firmware et l'app. C'est l'approche utilisée dans l'exemple d'origine. En précisant uniquement la fin, Tesla choisit son propre démarrage et peut commencer plus tôt ou immédiatement si la durée est insuffisante. Une protection plus restrictive consiste à tester aussi une heure de début à 23:00 ; la voiture peut alors vouloir démarrer à 23 h et HA la met en attente jusqu'au créneau choisi. **Le programme natif et la commande HA doivent être testés ensemble** : un démarrage manuel peut déroger au planning, les restrictions de la borne peuvent l'emporter et aucun arrêt logiciel n'est garanti si une commande échoue. Pour une protection stricte, vérifier une limitation horaire indépendante de la borne qui s'applique réellement à la charge. Elle peut aussi bloquer la dérogation.
- Si une borne possède sa propre programmation, vérifier que les fenêtres sont compatibles, sans modifier la protection électrique. Pas de pilotage d'une prise secteur standard par un plug connecté.
- Testez d'abord avec vous devant la voiture, à domicile, et vérifiez sur l'écran ou l'app Tesla que la charge démarre et s'arrête aux commandes. Suspendre l'automatisation HA si la télémétrie est stale ou si le véhicule est en déplacement. Le simple état `home` et le capteur câble ne prouvent pas la fraîcheur des données.

## 2. Connecter Home Assistant

Utilisez **Tesla Fleet** pour les commandes, avec accès véhicule, localisation et commandes. Depuis Paramètres > Appareils et services > Ajouter une intégration > Tesla Fleet, suivre les prérequis officiels : application développeur Tesla, redirection OAuth, Client ID/Secret, région, clé publique sur votre domaine HTTPS et ajout de clé virtuelle dans l'app Tesla si requis. Aucun secret, VIN, URL personnelle ou token dans les exemples. La documentation HA explique les clés et coûts API ; vérifier les conditions Tesla en vigueur, ne pas augmenter la fréquence de polling pour ce tutoriel. TeslaMate peut fournir de la télémétrie (optionnel), ne remplace pas Tesla Fleet pour envoyer les commandes.

Relever vos entités exactes dans Outils > États / Paramètres > Entités :
| Identifiant fictif | Source |
|---|---|
| sensor.tesla_exemple_batterie | Niveau de batterie en % |
| number.tesla_exemple_limite | Limite de recharge Tesla |
| binary_sensor.tesla_exemple_cable | Câble branché : on/off |
| device_tracker.tesla_exemple | Position Tesla : vérifier l'état de la zone domicile (home ou libellé de zone), pas l'adresse |
| switch.tesla_exemple_charge | Charge Tesla : on/off |

Les identifiants et états varient ; tester localement. Un switch indisponible ne peut pas recevoir une commande et la synchronisation peut être retardée, notamment quand le véhicule dort. Vérifier les traces et l'app ; ne jamais considérer une commande HA comme preuve de charge effective. L'automatisation ne réveille pas systématiquement la voiture.

## 3. Créer trois assistants (helpers)

Dans Paramètres > Appareils et services > Entrées (Assistants/Helpers) > Créer une entrée :
1. **Interrupteur** `input_boolean.tesla_recharge_forcee` ; désactivé.
2. **Interrupteur** `input_boolean.tesla_session_auto` ; désactivé. C'est un état technique, ne pas le basculer manuellement.
3. **Nombre** `input_number.tesla_vitesse_points_heure` ; min 0,1 ; max 30 ; pas 0,1. Exemple : 5 points de batterie par heure, mesurés dans un scénario à 16 A. Mesurer votre vitesse habituelle par différence de pourcentage sur une durée connue de recharge stable. Elle dépend du courant, des phases, de la puissance et des conditions. Ajuster l'estimation si elle change ; ne pas augmenter le courant pour rattraper une durée. Le calcul ne suppose pas de capacité de batterie précise.

## 4. Créer l'automatisation

Paramètres > Automatisations et scènes > Créer > Nouvelle automatisation > menu ⋮ > Modifier en YAML. Coller **01-automatisation-recharge.yaml**. Remplacer tous les identifiants fictifs et l'état `home` si votre tracker utilise un autre nom de zone réel. Adapter les horaires en haut et les trois déclencheurs horaires. Définir `priorite_super: false` si vous n'avez qu'un tarif heures creuses normal. Ne pas utiliser cette version pour les plages fractionnées. Ne l'activer qu'après simulation/test local. Pour arrêter instantanément l'automatisation, la désactiver dans HA et arrêter la recharge dans l'app Tesla si nécessaire.

Le calcul : **temps = (cible − niveau actuel) / vitesse**. Départ = maximum(23 h, minimum(2 h, 7 h − durée)). Les horaires sont des exemples. Le plafond de fin borne les commandes en mode automatique. Exemple à 5 points/h : 65 → 75 % = 2 h, départ 2 h ; 50 → 80 % = 6 h, départ 1 h ; 25 → 80 % = 11 h, départ 23 h, impossible de tout atteindre dans les HC, donc la recharge automatique s'arrête à 7 h. Le calcul utilise les secondes écoulées pour les changements d'heure, mais vérifiez vos règles tarifaires réelles et adaptez.

Une session automatique engagée n'est pas interrompue simplement parce que la nouvelle estimation de durée évolue. Si une charge native se lance trop tôt et que HA dispose de données, elle est interrompue. La limite, le début et la fin réels restent ceux du véhicule ; il peut y avoir des délais/échecs. Si les données de batterie sont indisponibles, pas de nouveau démarrage automatique ; hors HC, une charge connue est arrêtée si domicile, câble et commande sont confirmés. Un état indisponible ou incohérent ne sera jamais transformé en 0 % par défaut.

## 5. Tableau de bord et charge forcée

Ajouter une carte manuelle dans le tableau de bord, coller **02-carte-dashboard.yaml** et adapter les mêmes entités. Le bouton force déclenche une charge à domicile, câble branché, sous réserve d'états et de commandes disponibles. Il ne modifie ni limite ni courant. Attention : une charge hors HC coûte potentiellement plus cher. Désactiver le bouton pour retrouver le pilotage tarifaire immédiatement. Le mode forcé est aussi effacé lorsque le câble n'est plus confirmé, le domicile n'est plus confirmé, la cible est atteinte ou HA redémarre. Si les commandes Tesla ne répondent pas, vérifier et agir directement dans l'application Tesla. Ne pas laisser de dérogation active par inadvertance. Si la borne bloque la charge, ne pas contourner ses protections.

## 6. Tests

31 scénarios réussis sur le vrai moteur d'automatisation de Home Assistant Core 2026.12.3, Python 3.14.11 ; télémétrie, entités et commandes simulées, aucune requête Tesla réelle. Tests de déclencheurs horaires et des états simulés inclus. **03-config-demo.yaml** est une description d'entités d'aide de laboratoire, pas à recopier dans configuration.yaml pour l'installation courante. Utiliser l'interface d'assistants décrite ci-dessus. Reproduction isolée :
```bash
uv python install 3.14.11
uv venv --python 3.14.11 .venv
uv pip install --python .venv/bin/python 'homeassistant==2026.12.3' 'pytest-homeassistant==2026.12.3' 'habluetooth==7.2.1'
.venv/bin/python -m pytest -q
```
Aucune garantie de charge physique, de réponse de l'API ou d'économie. Vérifiez chaque installation, traces de HA et relevé de votre fournisseur.

### Sources
- [Programmation Tesla Model Y](https://www.tesla.com/ownersmanual/modely/fr_fr/GUID-76995CEC-6402-4BFF-99FA-CEFA36E64A19.html)
- [Instructions de recharge Tesla](https://www.tesla.com/ownersmanual/modely/fr_fr/GUID-BEE08D47-0CE0-4BDD-83F2-9854FB3D578F.html)
- [Application Tesla et Wall Connector](https://www.tesla.com/fr_fr/support/charging/wall-connector/tesla-app)
- [Intégration Tesla Fleet](https://www.home-assistant.io/integrations/tesla_fleet/)
- [TotalEnergies Charge'Heures](https://www.totalenergies.fr/particuliers/electricite/offres-d-electricite/offre-charge-heures)
- [Home Assistant : automatisations](https://www.home-assistant.io/docs/automation/yaml/)
- [Home Assistant : carte Entités](https://www.home-assistant.io/dashboards/entities/)
