# Une maison qui te parle au petit déjeuner — tutoriel 01
### But
Au réveil, écouter la météo et l'agenda sur une enceinte. Rejouer le briefing depuis le tableau de bord. Pas besoin d'un LLM : commencer par une version déterministe qui ne devine jamais la météo ou un rendez-vous. Option IA ensuite si souhaitée ; une voix TTS et un modèle qui réécrit du texte sont deux choses distinctes.

## Prérequis
Home Assistant récent, une entité weather prenant en charge les prévisions quotidiennes, un calendrier déjà connecté (ou un calendrier local), un lecteur media_player capable de jouer la synthèse vocale et une entité tts compatible avec le français. Toutes les valeurs exemples sont fictives. Les identifiants génériques sont à remplacer, ne pas les copier tels quels. L'intégration TTS est un fournisseur existant (locale ou cloud selon choix) ; vérifier son coût, sa langue et son fonctionnement. Aucune clé API dans la configuration à montrer. Pour créer un calendrier sans utiliser de compte personnel : Paramètres > Appareils et services > Ajouter une intégration > Calendrier local, puis créer des événements fictifs dans le tableau de bord Calendrier.

1. Identifier les quatre entités (Outils de développement > États ou Paramètres > Appareils et services > Entités). Relever les identifiants.
2. Tester **d'abord** la lecture TTS (01-test-voix.yaml) dans Outils de développement > Actions. Sélectionner la voix comme cible et l'enceinte en donnée. Ne continuer que si le son est audible sur le bon lecteur. Certains lecteurs exigent une URL HA accessible.
3. Créer le script (02-script-briefing.yaml) dans Paramètres > Automatisations et scènes > Scripts. Adapter les quatre variables. Enregistrer, exécuter manuellement, vérifier les traces et le message. Le script interroge la météo du jour et les événements de la journée locale, limite à trois événements détaillés et distingue une source indisponible d'un calendrier vide. Le risque d'une mauvaise interprétation par le modèle est évité pour les faits.
4. Créer l'automatisation (03-automatisation.yaml) à 7 h 30. L'identifiant script.briefing_du_matin doit correspondre à celui créé. Activer seulement après test. Une vraie détection de réveil est une variante future ; une heure fixe ne détecte pas un réveil.
5. Ajouter le bouton (04-bouton-dashboard.yaml), même script, pour rejouer à la demande. Un clic volontaire peut relancer une lecture après le premier briefing.
6. Option facultative (05-option-ia.yaml) : personnaliser la phrase d'accueil par une entité AI Task explicitement configurée. Dans ce premier épisode aucune donnée privée n'est envoyée au fournisseur ; le texte de la météo et les rendez-vous restent déterministes. Si fournisseur indisponible, retour à « Bonjour ! ». Le TTS cloud reçoit cependant le texte final ; pour un agenda confidentiel, choisir une voix locale ou un calendrier non sensible. Une IA peut malgré les consignes générer un texte imprévu : n'utiliser l'option que si acceptable.
7. Test d'absence de rendez-vous, météo indisponible, calendrier indisponible, test sonore et test déclenchement dans une installation isolée avant publication. Le kit utilise des entités fictives et ne se connecte à aucune installation réelle.

## Sources
- https://www.home-assistant.io/actions/tts.speak/
- https://www.home-assistant.io/actions/weather.get_forecasts/
- https://www.home-assistant.io/actions/calendar.get_events/
- https://www.home-assistant.io/actions/ai_task.generate_data/
- https://www.home-assistant.io/integrations/local_calendar/
- https://www.home-assistant.io/docs/automation/yaml/
- https://www.home-assistant.io/docs/scripts/
- https://www.home-assistant.io/docs/automation/testing/

## Variante complète IA
Le fichier 06-script-briefing-ia.yaml est une deuxième version intégrale, pas une modification à appliquer aveuglément à la première. Elle fournit au modèle les faits préalablement calculés, avec le moins de données possible (météo, titres et heures des trois premiers événements). Par défaut autoriser_partage_ia est false. N'activer true qu'après choix conscient du fournisseur et de l'agenda : ces données sont transmises au modèle. Tester avec le calendrier local fictif. Une sortie absente, trop longue ou une erreur du fournisseur reprend le message déterministe ; ce garde-fou ne prouve pas l'absence d'hallucination. Pour les données sensibles ou les alertes critiques, garder la version sans LLM. Ce script n'a pas d'outil de contrôle de la maison.
