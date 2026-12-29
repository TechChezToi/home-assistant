# Tech Chez Toi — Tableau de bord mural pour Home Assistant

Une base réutilisable en français, à partir d'une logique réellement employée dans une maison équipée de Home Assistant : une synthèse lisible en paysage, les alertes qui n'occupent de place que quand elles sont utiles, les pièces regroupées par étage et les détails sur demande. Le rendu graphique original est volontairement générique : aucune adresse, identité, image de maison ou configuration privée n'est fournie. 

## Matériel et prérequis

- Exemple vérifié : **HONOR Pad X8a 11″ Wi-Fi (NDL-W09)**, Android, écran 11″, connexion Wi-Fi, charge USB-C. Une tablette Android compatible peut convenir. Kiosk Satellite demande Android 7.0 ou ultérieur selon sa documentation actuelle ; vérifier aussi les versions Android prises en charge au moment de votre installation.
- Home Assistant fonctionnel, accessible depuis la tablette sur un réseau de confiance ; HTTPS correctement configuré recommandé. Pas de redirection de port vers le kiosque.
- Compte administrateur Home Assistant pour créer le tableau de bord et enregistrer une ressource ; compte non administrateur distinct pour le kiosque ; le mode kiosque ne constitue pas un contrôle d'accès aux entités. N'autorisez pas de commandes sensibles sur un terminal partagé. 
- Support ventilé, câble accessible, luminosité et veille adaptées. Ne laissez pas une tablette chauffer ou une batterie gonfler ; suivre les recommandations du fabricant.

## 1. Installer Kiosk Satellite

1. Depuis Android, ouvrir [le site officiel](https://kiosksatellite.com/), télécharger l'APK (ou utiliser ses [releases officielles](https://github.com/jxlarrea/kiosk-satellite/releases)). Ne prenez pas d'APK reconditionné. Autorisez temporairement l'installation depuis cette source et désactivez cette permission ensuite.
2. Dans Home Assistant, **Paramètres > Personnes > Utilisateurs** (intitulés variables selon version), créer un compte non administrateur pour la tablette. Se connecter avec ce compte. Dans son profil, section **Sécurité**, créer un jeton de longue durée dédié. Le conserver privé, le révoquer si la tablette est remplacée ou perdue. Ne jamais coller le jeton dans le YAML ci-dessous, une capture ou un dépôt.
3. Lancer Kiosk Satellite et suivre l'assistant. Saisir l'adresse de votre propre instance Home Assistant accessible depuis la tablette (et le jeton). Sélectionner **Maison Démo** comme tableau de bord Home Assistant (WebView), et non un tableau natif propre à Kiosk Satellite, une fois le tableau créé (voir étape 2 ci-dessous). Si vous créez le tableau seulement après l'assistant, le changer dans les réglages de l'application.
4. Régler orientation paysage, thème sombre, luminosité, écran de veille et démarrage automatique si les réglages Android le permettent. Corriger au besoin les restrictions de fonctionnement en arrière-plan pour cette seule application, sans désactiver les protections générales d'Android. Tester le geste de sortie et le code PIN avant de verrouiller le mode kiosque.
5. Optionnel : activer **ESPHome** dans Kiosk Satellite (réglages/intégration), suivre son guide et ajouter le périphérique détecté depuis **Paramètres > Appareils et services** dans Home Assistant. Selon la version, l'intégration expose écran, batterie, luminosité et capteurs ; vérifier les entités dans votre installation. Aucun service supplémentaire n'est requis pour les cartes de ce tutoriel. Voice Satellite est facultatif et exige une pipeline Assist adaptée pour vos usages. Ne donner caméra/micro que pour les fonctions choisies. Préférer un capteur de présence externe si vous ne voulez pas de caméra active.
6. Administration à distance non indispensable. Si vous devez l'activer, suivez le guide de sécurisation du développeur, utilisez son accès local et restreint uniquement, puis désactivez-la si vous n'en avez plus besoin. Ne jamais publier son adresse, identifiants, captures ni ports en ligne.

Kiosk Satellite est gratuit pour l’usage personnel non commercial selon la documentation consultée : le projet indique une licence CC BY-NC-ND 4.0, l’utilisation commerciale de l’application et la redistribution de versions modifiées ne sont pas autorisées. Aucun APK, code ou visuel propriétaire de l’application n’est redistribué ici. L'installation Android est documentée, mais aucun appareil physique n’a été installé ni testé.

## 2. Créer un nouveau tableau de bord (sans toucher à vos autres écrans)

### Variante A : 100 % native

1. Paramètres > Tableaux de bord > Ajouter un tableau > tableau vierge. Titre **Maison Démo Natif**, URL/chemin **maison-demo-natif**. Créer avec un compte administrateur.
2. Sur ce tableau nouvellement créé, mode édition, menu « ... », **Éditeur de configuration brute**. Copier `dashboard-natif.yaml` après adaptation de vos entités. Enregistrer et vérifier le rendu. Cette variante utilise Sections, tuiles, météo, agenda et sous-vues par étage. Les trois colonnes sont un maximum, les sections sont redistribuées selon votre largeur. Les tuiles d'alerte s'affichent lorsque le capteur configuré est `on`. Sur le mobile, les sections s'empilent : c'est normal.
3. Si vous changez le chemin du tableau, corriger tous les `navigation_path`/`back_path`. Sur version récente, choisir Dimensions / grille et thème dans l'éditeur de tableau. Aucun module complémentaire requis.

### Variante B : graphique plein écran

1. Copier `tech-chez-toi-dashboard.js` dans `/config/www/tech-chez-toi/` (avec l'éditeur de fichiers de votre installation, ou accès administratif autorisé). Si `www` n'existe pas, le créer ; Home Assistant peut nécessiter un redémarrage planifié pour le servir la première fois. Les fichiers de `/local/` sont publics au sein du serveur : **ne jamais y placer de secret**.
2. Avec un administrateur, activer le mode avancé dans son profil si nécessaire. Paramètres > Tableaux de bord > menu Ressources (ou onglet selon version). Ajouter une ressource : `/local/tech-chez-toi/tech-chez-toi-dashboard.js?v=1.0.0`, type **Module JavaScript**. Lors de vos mises à jour, augmenter la valeur de `v` pour forcer le rechargement. Retirer la ressource si vous abandonnez la variante, uniquement après avoir retiré ses cartes.
3. Créer un second tableau vierge, **Maison Démo**, chemin `maison-demo`, puis mode édition > éditeur de configuration brute. Copier `dashboard-tablette.yaml`, remplacer les identifiants ci-dessous, enregistrer. L'écran utilise une seule carte `custom:tct-dashboard`, en vue `panel`. La carte fonctionne sans HACS/Marketplace, sans CDN et sans collecte externe ; elle est originale, chargée par le frontend de votre Home Assistant. Ses clics ouvrent les détails d'entités via l'événement `hass-more-info` ; aucun appel de service n'est exécuté par son code.
4. La navigation interne entre étages ne change pas l'URL et ne recharge pas le tableau. La synthèse comporte autant de pièces que vous configurez ; à partir de nombreuses pièces ou d'un petit écran, défilement nécessaire. Réserver les pièces supplémentaires aux vues dédiées ou réduire le nombre de données affichées. L'heure est affichée dans le fuseau du navigateur et rafraîchie aux mises à jour de la carte. La météo est une synthèse de l'état courant, non une prévision horaire ; la variante native propose des prévisions. L'agenda affiche le message fourni par l'entité calendar, c'est-à-dire l'événement courant/prochain tel que fourni par votre intégration ; pour un agenda complet, utiliser la carte native Calendar.

## 3. Adapter les identifiants fictifs

Dans Outils (ou Outils de développement selon version) > États, rechercher chaque entité. Dans les deux fichiers YAML, remplacer :

| Exemple | À remplacer par |
|---|---|
| `weather.maison_demo` | Entity météo de votre intégration |
| `sensor.temperature_moyenne_demo` | Capteur de température ou helper moyenne (°C) |
| `sensor.puissance_demo` | Puissance électrique instantanée (W) |
| `sensor.batterie_voiture_demo` | Niveau de batterie (%) |
| `calendar.maison_demo` | Calendrier familial choisi |
| `media_player.salon_demo` | Lecteur multimédia (facultatif dans la carte graphique) |
| `light.salon_demo` | Lumière de la pièce |
| `sensor.temperature_salon_demo` | Température de la pièce |
| `binary_sensor.mouvement_salon_demo` | Mouvement de la pièce : `on` quand mouvement |
| `binary_sensor.fenetre_salon_demo` | Contact selon convention `on` = ouvert |
| `binary_sensor.frigo_demo` | Contact frigo ou helper d'alerte temporisé : `on` = alerte |

Répéter pour Cuisine, Chambre, Bureau. La carte graphique accepte `motion` et `opening` facultatifs. Ne pas renseigner d'entité dont le sens inverse on/off n'a pas été vérifié. Si vous voulez avertir uniquement après cinq minutes d'ouverture, configurez l'alerte en amont via une automatisation/helper: la carte n'applique aucune durée. Cette séparation rend le comportement clair. Pour modifier le design, les styles sont dans le JS, préférez la variante native si vous voulez éviter d'entretenir du code.

## 4. Reproduction et vérification
Le kit contient les deux YAML et la carte JS. Pour une instance de laboratoire séparée, fixture-exemple.yaml crée des lumières (modèles pilotés par entrées logiques), capteurs de puissance et température, contacts et mouvement fictifs. L’agenda peut être créé via l’intégration Calendrier local sous le nom Maison Demo ; ajouter un événement fictif, par exemple Courses et dîner. Le lecteur multimédia est facultatif : retirer la clé music si aucune entité n’est disponible. Ne jamais copier ce package dans une instance réelle ni l’utiliser pour contrôler les appareils réels.

- Vérifier les états allumé/éteint, ouverture, mouvement et températures ; vérifier la puissance instantanée W.
- Vérifier zéro alerte (ligne absente), une alerte, plusieurs alertes, puis un capteur unavailable : la carte graphique doit signaler l'indisponibilité ; elle ne surveille que les alertes explicitement configurées. La variante native d'origine ne montre que l'alerte frigo à l'état on ; ne pas l'utiliser comme système de supervision de sécurité.
- Ouvrir un étage, toucher l'icône et confirmer le dialogue correspondant au bon appareil ; retour Accueil sans rechargement complet.
- Tester la vraie distance de lecture sur la tablette ; les viewport desktop 1200×720, 1024×600 et téléphone 390×844 ont été vérifiés dans la nouvelle version. Avec beaucoup de pièces ou alertes un défilement peut être nécessaire.
- Tester sur votre appareil Android : lancement, veille, réveil, reconnexion Wi-Fi, code et méthode de sortie. Ne remplacez l'ancien tableau qu'une fois ces tests passés.

## 5. Désinstaller / revenir en arrière

Dans Kiosk Satellite, choisir votre ancien tableau de bord. Désactiver le paramètre de lancement automatique si vous ne le souhaitez plus, quitter le mode kiosque via son geste/PIN. Révoquer son jeton si le compte n'est plus utilisé. Ne supprimer votre nouveau tableau et sa ressource JS que lorsque vous n'en avez plus besoin et avez conservé une copie du YAML. Le tableau d'origine n'a pas été modifié.

## Sources officielles

- HONOR Pad X8a, [présentation française](https://www.honor.com/fr/tablets/honor-pad-x8a/) et [support modèle NDL-W09](https://www.honor.com/global/support/tablets/honor-pad-x8a/).
- [Kiosk Satellite : installation](https://kiosksatellite.com/) · [Dépôt officiel](https://github.com/jxlarrea/kiosk-satellite) · [releases](https://github.com/jxlarrea/kiosk-satellite/releases).
- Home Assistant : [tableaux de bord](https://www.home-assistant.io/dashboards/), [Sections](https://www.home-assistant.io/dashboards/sections/), [vues](https://www.home-assistant.io/dashboards/views/), [tuiles](https://www.home-assistant.io/dashboards/tile/), [actions](https://www.home-assistant.io/dashboards/actions/), [cartes personnalisées](https://developers.home-assistant.io/docs/frontend/custom-ui/custom-card/), [jetons d'accès](https://www.home-assistant.io/docs/authentication/).

**Portée des tests** : les fichiers sont des exemples à personnaliser, pas un export du domicile de référence. Aucun changement de production ni installation sur une tablette physique n'a été effectué. Vérifier également l'intégration et le rendu sur votre version HA avant usage quotidien.

### Vérification de la nouvelle version
Home Assistant Core 2026.12.3 / frontend 20261125.7 sur une instance isolée et des entités fictives. Les deux tableaux ont été effectivement chargés dans l'interface native. Les tests incluent navigation locale de la carte personnalisée, véritable dialogue de lumière Home Assistant, modification de la lumière fictive, alertes multiples, capteur indisponible, retour à la normale, météo native avec prévisions fictives, calendrier local contenant un événement fictif, sous-vue native, alerte conditionnelle, et mise en page tablette/mobile.

La construction dans l'éditeur de tableau natif a également été réalisée sur cette instance (nouveau tableau, ajout d'une tuile, édition YAML brute et lecture du résultat). La ressource JavaScript est chargée dans le frontend ; le formulaire de création a été illustré, sans dupliquer sa ressource. Aucun jeton ni mot de passe n'a été filmé ou créé sur un compte réel. L'installation Kiosk Satellite et les réglages Android restent à effectuer et tester sur votre tablette.

La voix est synthétique Tiny-Voca French NM, et la représentation de la tablette murale est un visuel d'illustration provenant de la version précédente, avec la vraie interface du laboratoire incrustée. Aucune valeur n'est présentée comme une mesure de la maison de référence. Aucun changement de production, publication ni investissement.

Le tutoriel est destiné à adapter votre propre configuration et à tester localement, pas à publier une image ou des identifiants privés de votre foyer.
