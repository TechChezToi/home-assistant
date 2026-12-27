# Ajouter les actualités au briefing du matin
**Version 2 — décembre 2026**. Cette extension fonctionne sans modèle IA et ne change ni l'automatisation 03 ni le bouton 04.

## 1. Choisir le flux
Dans Paramètres → Appareils et services → Ajouter une intégration, cherchez **Feedreader**. Saisissez l'adresse de votre flux RSS/Atom. L'exemple du tutoriel utilise le fil À la une publié par Le Monde : https://www.lemonde.fr/rss/une.xml. Le média réserve son flux à l'usage personnel : ne réutilisez pas ses articles ou titres pour une diffusion publique ou commerciale. Les trois titres montrés dans le film et le corpus de tests sont inventés. Le flux a répondu HTTP 200 et 16 éléments RSS avec des dates lors de la vérification du 27/12/2026 ; aucun titre réel n'est inclus dans ce kit.
- Documentation Feedreader : https://www.home-assistant.io/integrations/feedreader/
- Flux officiels et conditions Le Monde : https://www.lemonde.fr/le-monde-et-vous/article/2025/07/14/les-flux-rss-du-monde-fr_5498778_3237.html
- On peut choisir une autre source : remplacer **feed_url** à l'identique dans 07, et remplacer le nom lu (« Le Monde ») dans 08, 09 et 10. Vérifier conditions d'utilisation, publication datée et format du flux. Les entrées non datées sont ignorées ; il n'y a pas de garantie que tout flux soit compatible.

## 2. Créer le cache
Le fichier 07-cache-actualites.yaml est un fragment de configuration, pas un fichier de script. Ajouter son bloc à configuration.yaml ou dans votre paquet YAML. Si une clé template: existe déjà, fusionner la liste sous cette clé ; ne jamais écraser des templates existants. Faire une sauvegarde de la configuration puis utiliser Vérifier la configuration. Recharger les entités template ou redémarrer si nécessaire. Pour que le sensor soit disponible avant les événements, installer/activer Feedreader après le capteur si possible. Feedreader interroge le flux environ toutes les heures ; des articles déjà reçus avant la mise en place du capteur peuvent ne pas être récupérés immédiatement. Attendre la prochaine actualisation, vérifier sensor.briefing_actualites dans Outils → États et son attribut articles. Si HA lui a donné un autre identifiant, l'adapter dans les scripts 09/10. 
Le cache conserve jusqu'à dix entrées, déduplique par titre ou URL, trie par date décroissante et refuse une date manquante ou dans le futur. Seules les trois entrées des dernières 24 heures sont lues. L'état du capteur affiche l'heure de réception, pas la date de publication. Les capteurs template déclenchés peuvent restaurer leurs attributs après un redémarrage, d'après la documentation HA ; ce scénario de redémarrage n'a pas été testé ici.
https://www.home-assistant.io/integrations/template/

## 3. Ajouter le texte au briefing
Fichier 09 : script complet météo + agenda + actualités. Fichier 10 : variante avec IA facultative ET actualités. Utiliser un seul de ces fichiers en remplacement du script existant dans l'éditeur YAML, en remplaçant les entités fictives. Conserver l'identifiant script.briefing_du_matin (ou adapter les automatisations/boutons). Le fichier 08 présente l'extrait à intégrer avant tts.speak si vous avez déjà personnalisé votre script et souhaitez garder vos modifications. Il ajoute les titres après la reformulation éventuelle par IA : aucun titre RSS n'est envoyé au modèle et aucun outil de contrôle n'est déclenché par le contenu du flux. 
Les trois titres les plus récents ne sont pas forcément les trois nouvelles les plus importantes : l'ordre est chronologique, le choix du flux se fait au préalable. Si le flux ne contient aucune entrée datée de moins de 24 h, le briefing météo/agenda continue et indique que les titres récents sont indisponibles.

## 4. Tester
Utiliser le script manuellement sur un lecteur de test. Vérifier :
- trois entrées récentes lues de la plus récente à la plus ancienne ;
- un doublon ne répète pas un titre ;
- quatre entrées ne donnent que trois titres ;
- entrée ancienne, sans date, future ou appartenant à un autre flux non lue ;
- variante IA : le service IA ne reçoit pas les titres RSS.
Les **18 tests automatisés** (10 initiaux, 8 actualités) ont tous passé sur Home Assistant Core 2026.12.3, Python 3.14.11, pytest-homeassistant 2026.12.3, habluetooth 7.2.1 (version épinglée correspondant au manifeste Bluetooth de Core). Les tests simulent les événements RSS, les données météo/agenda, l'IA et la lecture TTS, aucun accès à la maison réelle.
```bash
uv python install 3.14.11
uv venv --python 3.14.11 .venv
uv pip install --python .venv/bin/python 'homeassistant==2026.12.3' 'pytest-homeassistant==2026.12.3' 'habluetooth==7.2.1'
.venv/bin/python -m pytest -q
```
Le fournisseur vocal et l'enceinte physique doivent être testés chez vous.

## Vidéo
Version 2 intégrée au tutoriel existant : l'introduction annonce les actualités, le chapitre 07 bis explique le flux et les tests, la conclusion présente les dix fichiers. Voix NM synthétique, cuisine fictive générée par IA, écrans de la démo officielle Home Assistant. Sous-titres français sélectionnables.
